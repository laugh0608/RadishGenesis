"""Use the requested Git snapshot for checks, including an unborn index."""
import argparse
import os
import re
import subprocess
import sys
from functools import lru_cache
from pathlib import Path

import policy
from policy import require

DEV = "refs/heads/dev"
MASTER = "refs/heads/master"
MAIN = "refs/heads/main"
ORIGIN = "https://github.com/laugh0608/RadishGenesis.git"


def git(*args, data=None):
    return subprocess.run(["git", *args], input=data, stdout=subprocess.PIPE, check=True).stdout


def oid(value):
    require(re.fullmatch(r"[0-9a-f]{40}|[0-9a-f]{64}", value), "expected a full object ID")
    return value


@lru_cache(maxsize=512)
def blob(name, mode, digest):
    size = int(git("cat-file", "-s", digest))
    policy.check_path(name, mode, size)
    return policy.text(name, git("cat-file", "blob", digest))


def entries(raw):
    for row in raw.split(b"\0"):
        if not row:
            continue
        meta, name = row.split(b"\t", 1)
        mode, second, third = meta.decode().split()
        if second == "blob":
            digest = third
        else:
            require(third == "0", "resolve unmerged entries or remove submodules")
            digest = second
        yield name.decode(), mode, oid(digest)


def snapshot(revision=None):
    raw = git("ls-tree", "-rz", revision) if revision else git("ls-files", "--stage", "-z")
    return {name: blob(name, mode, key) for name, mode, key in entries(raw)}


def working_tree():
    files = {}
    for item in git("ls-files", "-z", "--cached", "--others", "--exclude-standard").split(b"\0"):
        if not item:
            continue
        name = item.decode()
        path = Path(name)
        if not path.exists() and not path.is_symlink():
            continue
        require(path.is_file() and not any(part.is_symlink() for part in [path, *path.parents]),
                f"{name}: expected an ordinary file")
        mode = "100755" if os.access(path, os.X_OK) else "100644"
        policy.check_path(name, mode, path.stat().st_size)
        files[name] = policy.text(name, path.read_bytes())
    return files


def history(base, head):
    # Inspect intermediate objects too, including a file removed before the tip.
    interval = f"{oid(base)}..{oid(head)}" if base else oid(head)
    count = 0
    for commit in git("rev-list", "--reverse", interval).decode().splitlines():
        parents, body = git("show", "-s", "--format=%P%x00%B", commit).decode().split("\0", 1)
        try:
            policy.message(body, merge=len(parents.split()) > 1)
            snapshot(commit)
        except ValueError as exc:
            raise ValueError(f"{commit[:12]}: {exc}") from exc
        count += 1
    print(f"History checked: {count} commits")


def check_bootstrap(head):
    # The root cannot contain its own ID. A later commit records both baselines.
    require(git("rev-parse", "--is-shallow-repository").strip() == b"false", "bootstrap requires full history")
    roots = git("rev-list", "--max-parents=0", head).decode().splitlines()
    require(len(roots) == 1, "bootstrap requires a single root")
    files = snapshot(head)
    for name in (".radish-assets/policy.tsv", ".radish-size/policy.tsv"):
        policy_text = files.get(name, "")
        entries = [line for line in policy_text.splitlines() if line.startswith("baseline\t")]
        require(entries == [f"baseline\t{roots[0]}"], f"{name}: expected the root baseline")
        require(Path(name).read_bytes() == policy_text.encode(), f"{name}: local policy differs from push candidate")


def push(remote, url, lines):
    updates = []
    for line in lines:
        source, new, ref, old = line.split()
        updates.append((source, oid(new), ref, oid(old)))
    bootstrap = (os.getenv("RADISH_GENESIS_BOOTSTRAP") == "1" and remote == "origin" and url == ORIGIN
                 and len(updates) == 2 and {u[2] for u in updates} == {DEV, MASTER}
                 and all(u[0] == DEV and not u[3].strip("0") for u in updates)
                 and len({u[1] for u in updates}) == 1
                 and git("rev-parse", "--verify", DEV).decode().strip() == updates[0][1]
                 and not git("for-each-ref", "--format=%(refname)", "refs/remotes/origin/"))
    if bootstrap:
        check_bootstrap(updates[0][1])
    intervals = set()
    for _, new, ref, old in updates:
        creation = not old.strip("0")
        deletion = not new.strip("0")
        if ref in (MASTER, MAIN):
            require(bootstrap and ref == MASTER, f"{ref}: use a pull request")
        if ref == DEV:
            require(not deletion, "cannot delete dev")
            if not creation:
                git("merge-base", "--is-ancestor", old, new)
            upstream = git("for-each-ref", "--format=%(objectname)", "refs/remotes/origin/master").splitlines()
            if upstream:
                git("merge-base", "--is-ancestor", oid(upstream[0].decode()), new)
        if not deletion:
            intervals.add((None if creation else old, new))
    for base, head in intervals:
        history(base, head)
        policy.repository(snapshot(head))


def main():
    parser = argparse.ArgumentParser()
    choice = parser.add_mutually_exclusive_group()
    choice.add_argument("--staged", action="store_true")
    choice.add_argument("--history", metavar="HEAD_SHA")
    choice.add_argument("--range", nargs=2, metavar=("BASE_SHA", "HEAD_SHA"))
    choice.add_argument("--pre-push", nargs=2, metavar=("REMOTE", "URL"))
    choice.add_argument("--message", type=Path)
    args = parser.parse_args()
    if args.message:
        body = git("stripspace", "--strip-comments", data=args.message.read_bytes()).decode()
        merge_head = Path(git("rev-parse", "--git-path", "MERGE_HEAD").decode().strip())
        policy.message(body, merge=merge_head.is_file())
    elif args.pre_push:
        push(*args.pre_push, sys.stdin)
    elif args.history:
        history(None, args.history)
        policy.repository(snapshot(args.history))
    elif args.range:
        history(*args.range)
        policy.repository(snapshot(args.range[1]))
    elif args.staged:
        policy.repository(snapshot())
    else:
        require(not git("ls-files", "--unmerged"), "unresolved index entries")
        policy.repository(working_tree())
    print("RadishGenesis repository checks passed")


if __name__ == "__main__":
    try:
        main()
    except (OSError, KeyError, TypeError, ValueError, subprocess.CalledProcessError) as error:
        sys.exit(f"Repository check failed: {error}")
