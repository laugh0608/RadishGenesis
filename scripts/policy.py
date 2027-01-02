"""Project-specific invariants for a text-only research repository."""
import json
import posixpath
import re
from datetime import date
from pathlib import PurePosixPath
from urllib.parse import unquote

RULESET = ".github/rulesets/master-protection.json"
WORKFLOW = ".github/workflows/pr-check.yml"
ARCH_MAP = "docs/architecture/architecture-map.html"
EXECUTABLES = {".githooks/" + name for name in ("commit-msg", "pre-commit", "pre-push")}
EXECUTABLES.update({"scripts/check-repo.sh", ".radish-assets/check.sh", ".radish-size/check.sh", ".radish-layout/check.sh"})
REQUIRED = set("""
.editorconfig .gitattributes .gitignore README.md AGENTS.md CLAUDE.md LICENSE
CODE_OF_CONDUCT.md SECURITY.md CONTRIBUTING.md .github/PULL_REQUEST_TEMPLATE.md
.github/ISSUE_TEMPLATE/config.yml .github/ISSUE_TEMPLATE/bug-report.yml
.github/ISSUE_TEMPLATE/research-proposal.yml .github/rulesets/README.md
.radish-assets/policy.tsv .radish-size/policy.tsv .radish-layout/policy.tsv
docs/README.md docs/STANDARDS.md docs/topics.md docs/status/current.md
docs/governance/agent-collaboration.md docs/governance/repository-governance.md
docs/research/method.md docs/experiments/template.md docs/architecture/boundaries.md
scripts/check_repo.py scripts/test_governance.py scripts/policy.py
""".split()) | EXECUTABLES | {RULESET, WORKFLOW, ARCH_MAP}

PRIVATE_DIRS = set("""
.idea .vscode .claude .codex .venv __pycache__ .pytest_cache .cache
private radishgenesisnotes radishgenesislab secrets tmp .tmp runs checkpoints weights trajectories wandb
build dist target node_modules artifacts output
""".split())
BLOCKED = set("""
.local .key .pem .p12 .pfx .log .pyc .pyo .pyd .pt .pth .ckpt .onnx .safetensors
.pkl .pickle .npy .npz .h5 .hdf5 .parquet .gguf .bin .zip .tgz .tar .gz .7z
""".split())
TITLE = re.compile(r"(?:feat|fix|docs|research|test|ci|build|chore|refactor|perf|revert|style)"
                   r"(?:\([a-z0-9][a-z0-9._/-]*\))?!?: \S.*")
CREDIT = re.compile(r"(?im)^\s*(?:co-authored-by\s*:|generated (?:with|by)\b).*"
                    r"\b(?:claude|anthropic|openai|codex|chatgpt|gemini|google ai|copilot|cursor|"
                    r"devin|antigravity|windsurf|cline|aider|ai)\b")
LINK = re.compile(r"\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")
MAP_DATA = re.compile(r'<script id="map-data" type="application/json">(.*?)</script>', re.S)
NODE_ID = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def message(body, merge=False):
    title = body.partition("\n")[0]
    require(TITLE.fullmatch(title) or (merge and title.strip()),
            "expected a Conventional Commits subject, e.g. research(g01): add control")
    require(not CREDIT.search(body), "remove AI attribution from the commit message")


def budget(path):
    # Lines, bytes, longest line, average nonempty line (20 or more).
    if path.as_posix() == ARCH_MAP:
        return 1200, 163840, 2400, 800
    if path.name in {"AGENTS.md", "CLAUDE.md"}:
        return 300, 20480, 900, 450
    if path.name in {"README.md", "current.md"}:
        return 250, 18432, 1200, 480
    if path.suffix == ".md":
        if {"records", "archive", "deprecated"} & set(path.parts):
            return 1200, 98304, 2400, 600
        return 650, 49152, 1800, 520
    if path.name.startswith("test_") or "tests" in path.parts:
        return 1800, 81920, 400, 180
    return 1200, 57344, 360, 160


def check_path(name, mode, size):
    path = PurePosixPath(name.lower())
    require(mode in ("100644", "100755"), f"{name}: only regular files are allowed")
    if name in EXECUTABLES:
        require(mode == "100755", f"{name}: must be executable")
    require(len(name.encode()) <= 200 and not re.search(r"[\x00-\x1f\\]", name), f"{name!r}: invalid path")
    require(not PRIVATE_DIRS.intersection(path.parts) and "/data/raw/" not in "/" + str(path) + "/",
            f"{name}: private or generated directory")
    require(path.name not in {".env", ".ds_store", "thumbs.db"} and
            (not path.name.startswith(".env.") or path.name == ".env.example") and
            path.suffix not in BLOCKED, f"{name}: excluded material")
    require(size <= budget(PurePosixPath(name))[1], f"{name}: too many bytes")


def text(name, raw):
    path = PurePosixPath(name)
    require(raw.endswith(b"\n") and not raw.startswith(b"\xef\xbb\xbf") and
            not re.search(rb"[\x00-\x08\x0b-\x1f\x7f]", raw), f"{name}: expected UTF-8 text with LF and final newline")
    body = raw.decode("utf-8")
    lines = raw[:-1].split(b"\n")
    require(not any(line.endswith((b" ", b"\t")) for line in lines), f"{name}: trailing whitespace")
    require(not re.search(r"^(?:<<<<<<< |=======$|>>>>>>> )", body, re.M), f"{name}: unresolved conflict")
    require(not re.search(r"/(?:Users|home)/[^/\s]+/|[A-Za-z]:\\Users\\|-----BEGIN (?:[A-Z]+ )*PRIVATE KEY-----", body),
            f"{name}: check private material")
    limit, _, longest, average = budget(path)
    count = sum(bool(line.strip()) for line in lines)
    require(len(lines) <= limit and max(map(len, lines)) <= longest, f"{name}: line limit exceeded")
    require(count < 20 or sum(map(len, lines)) <= count * average, f"{name}: lines too dense")
    if path.suffix == ".json":
        json.loads(body)
    if name.startswith("docs/") and path.suffix == ".md" and path.name != "README.md":
        frontmatter(name, body)
    return body


def frontmatter(name, body):
    header, sep, _ = body[4:].partition("\n---\n")
    require(body.startswith("---\n") and sep, f"{name}: missing frontmatter")
    fields = {}
    for line in header.splitlines():
        key, colon, value = line.partition(": ")
        require(colon and value.strip() and key not in fields, f"{name}: malformed or duplicate field")
        fields[key] = value.strip()
    require(
        fields.keys() <= {"maintenance", "status", "statusNote", "authority", "projectLifecycle", "lifecycleNote"},
        f"{name}: unknown field",
    )
    require(fields.get("maintenance") in {"frozen", "living", "normative"}, f"{name}: invalid maintenance")
    require(fields.get("authority") in {None, "reference"}, f"{name}: invalid authority")
    state = fields.get("status")
    require(state in {None, "open", "partial", "done", "blocked", "closed"}, f"{name}: invalid status")
    require(state not in {"partial", "blocked"} or "statusNote" in fields, f"{name}: missing statusNote")
    lifecycle = fields.get("projectLifecycle")
    require(lifecycle in {None, "active", "maintenance", "paused", "frozen"}, f"{name}: invalid projectLifecycle")
    require(lifecycle not in {"paused", "frozen"} or "lifecycleNote" in fields, f"{name}: missing lifecycleNote")
    require("lifecycleNote" not in fields or "projectLifecycle" in fields, f"{name}: lifecycleNote requires projectLifecycle")


def ruleset(data):
    require(data["target"] == "branch" and data["enforcement"] == "active", "ruleset scope changed")
    require(data["conditions"] == {"ref_name": {"include": ["refs/heads/master"], "exclude": []}},
            "protect exactly master")
    require(data["bypass_actors"] == [{"actor_type": "RepositoryRole", "actor_id": 5, "bypass_mode": "pull_request"}],
            "unexpected bypass policy")
    rules = {item["type"]: item for item in data["rules"]}
    require(len(data["rules"]) == 4 and set(rules) == {"deletion", "non_fast_forward", "pull_request", "required_status_checks"},
            "unexpected branch rule")
    pr = rules["pull_request"]["parameters"]
    require(pr["required_review_thread_resolution"] is True and pr["required_approving_review_count"] == 0
            and pr["dismiss_stale_reviews_on_push"] is True and pr["require_last_push_approval"] is False
            and pr["require_code_owner_review"] is False and sorted(pr["allowed_merge_methods"]) == ["merge", "rebase"],
            "PR policy mismatch")
    checks = rules["required_status_checks"]["parameters"]
    require(checks["strict_required_status_checks_policy"] is True and checks["do_not_enforce_on_create"] is False
            and checks["required_status_checks"] == [{"context": "Candidate Quality"}], "required check mismatch")


def architecture_map(body, files):
    blocks = MAP_DATA.findall(body)
    require(len(blocks) == 1, f"{ARCH_MAP}: expected one map-data JSON block")
    data = json.loads(blocks[0])
    require(isinstance(data, dict) and isinstance(data.get("reviewed"), str), f"{ARCH_MAP}: missing reviewed date")
    date.fromisoformat(data["reviewed"])
    states = data.get("states")
    require(isinstance(states, dict) and states, f"{ARCH_MAP}: missing states")
    for name, desc in states.items():
        require(isinstance(name, str) and name.strip() and isinstance(desc, str) and desc.strip(),
                f"{ARCH_MAP}: invalid state definition {name!r}")
    phases = data.get("phases")
    require(isinstance(phases, list) and phases, f"{ARCH_MAP}: missing phases")
    phase_ids = set()
    for item in phases:
        pid = item.get("id") if isinstance(item, dict) else None
        require(isinstance(pid, str) and pid.strip() and pid not in phase_ids, f"{ARCH_MAP}: invalid phase {pid!r}")
        require(isinstance(item.get("title"), str) and item["title"].strip(), f"{ARCH_MAP}: empty phase title")
        require(item.get("status") in states, f"{ARCH_MAP}: unknown phase status {item.get('status')!r}")
        phase_ids.add(pid)
    nodes = data.get("nodes")
    require(isinstance(nodes, list) and nodes, f"{ARCH_MAP}: missing nodes")
    parents = {}
    base_dir = posixpath.dirname(ARCH_MAP)
    for node in nodes:
        require(isinstance(node, dict), f"{ARCH_MAP}: invalid node entry")
        nid = node.get("id")
        require(isinstance(nid, str) and NODE_ID.fullmatch(nid) and nid not in parents,
                f"{ARCH_MAP}: invalid or duplicate node ID {nid!r}")
        for field in ("title", "stage", "note"):
            require(isinstance(node.get(field), str) and node[field].strip(), f"{ARCH_MAP}: {nid} empty {field}")
        require(node.get("status") in states, f"{ARCH_MAP}: {nid} unknown status")
        for token in node["stage"].split(" / "):
            require(token in phase_ids, f"{ARCH_MAP}: {nid} unknown stage {token!r}")
        parent = node.get("parent")
        require(parent is None or (isinstance(parent, str) and parent), f"{ARCH_MAP}: {nid} invalid parent")
        parents[nid] = parent
        refs = node.get("refs")
        require(isinstance(refs, dict) and refs, f"{ARCH_MAP}: {nid} missing refs")
        for label, link in refs.items():
            require(isinstance(label, str) and label.strip() and isinstance(link, str) and link.strip(),
                    f"{ARCH_MAP}: {nid} invalid ref entry")
            target = unquote(link.split("#", 1)[0])
            require(target and not target.startswith(("https://", "http://", "mailto:", "/")),
                    f"{ARCH_MAP}: {nid} expected relative repo ref {link!r}")
            resolved = posixpath.normpath(posixpath.join(base_dir, target))
            require(resolved in files, f"{ARCH_MAP}: {nid} missing local ref {link!r}")
    roots = [nid for nid, parent in parents.items() if parent is None]
    require(roots == ["root"], f"{ARCH_MAP}: expected single root node with id 'root'")
    for node in nodes:
        nid = node["id"]
        seen = set()
        cur = nid
        while cur is not None:
            require(cur not in seen and cur in parents, f"{ARCH_MAP}: broken parent chain at {cur!r}")
            seen.add(cur)
            cur = parents[cur]
        upstream = node.get("up", [])
        require(isinstance(upstream, list) and len(upstream) == len(set(upstream))
                and all(isinstance(ref, str) and ref != nid and ref in parents for ref in upstream),
                f"{ARCH_MAP}: {nid} invalid upstream references")
    focus = data.get("focus", [])
    require(isinstance(focus, list) and all(isinstance(ref, str) and ref in parents for ref in focus),
            f"{ARCH_MAP}: invalid focus references")


def repository(files):
    missing = REQUIRED - files.keys()
    require(not missing, "missing files: " + ", ".join(sorted(missing)))
    require(files["CLAUDE.md"] == "# Claude Code Entry\n\nSee @AGENTS.md\n", "incorrect CLAUDE.md pointer")
    ruleset(json.loads(files[RULESET]))
    architecture_map(files[ARCH_MAP], files)
    workflow = files[WORKFLOW]
    for line in ("  pull_request:", "    branches: [dev, master]", "  workflow_dispatch:", "  contents: read",
                 "    name: Candidate Quality", "    needs: [repository]", "    if: always()",
                 "          persist-credentials: false", "          fetch-depth: 0",
                 '        run: bash .radish-assets/check.sh --range "$RADISH_ASSET_BASE" "$RADISH_ASSET_HEAD"',
                 '        run: bash .radish-size/check.sh --range "$RADISH_SIZE_BASE" "$RADISH_SIZE_HEAD"',
                 '        run: bash .radish-layout/check.sh --range "$RADISH_LAYOUT_BASE" "$RADISH_LAYOUT_HEAD"',
                 '        run: ./scripts/check-repo.sh',
                 '        run: ./scripts/check-repo.sh --range "$BASE_SHA" "$HEAD_SHA"',
                 '          bash .radish-assets/check.sh --range 0 "$GITHUB_SHA"',
                 '          bash .radish-size/check.sh --range 0 "$GITHUB_SHA"',
                 '          bash .radish-layout/check.sh --range 0 "$GITHUB_SHA"',
                 '          ./scripts/check-repo.sh --history "$GITHUB_SHA"',
                 '        run: python3 -B scripts/test_governance.py',
                 '          CHECKS: ${{ toJSON(needs) }}'):
        require(line in workflow.splitlines(), f"workflow contract missing: {line.strip()}")
    require(not re.search(r"^  (?:push|pull_request_target):", workflow, re.M), "unexpected CI trigger")
    for name, body in files.items():
        if not name.endswith(".md"):
            continue
        for link in LINK.findall(body):
            target = unquote(link.split("#", 1)[0])
            if not target or target.startswith(("https://", "http://", "mailto:")):
                continue
            resolved = posixpath.normpath(posixpath.join(posixpath.dirname(name), target))
            require(resolved in files, f"{name}: missing local target {link}")
