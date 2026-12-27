"""Offline regression tests. All Git mutations are confined to fresh temporary fixtures."""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import textwrap
import unittest
from pathlib import Path
from unittest.mock import patch

import check_repo as check
import policy

ROOT = Path(__file__).resolve().parents[1]
ZERO = "0" * 40


class PolicyTests(unittest.TestCase):
    def test_subject_and_attribution(self):
        policy.message("research(g01): add an alternative explanation")
        policy.message("Recheck the protocol (#2)", merge=True)
        for bad in ["", "Merge shortcut", "fix:   ", "docs: text\n\nCo-authored-by: Codex <bot@example.org>"]:
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                policy.message(bad)
        with self.assertRaises(ValueError):
            policy.message("Merge work\nGenerated with ChatGPT", merge=True)

    def test_restricted_paths_and_modes(self):
        for name in ["runs/data.md", "lab/data/raw/x", ".env.dev", "private/a",
                     "RadishGenesisNotes/README.md", "radishgenesisnotes/notes.md",
                     "RadishGenesisLab/results.csv", "radishgenesislab/check.py", "m.safetensors", "m.PT", "tmp/a"]:
            with self.subTest(name=name), self.assertRaises(ValueError):
                policy.check_path(name, "100644", 8)
        policy.check_path(".env.example", "100644", 2)
        for mode in ["120000", "160000"]:
            with self.assertRaises(ValueError):
                policy.check_path("a", mode, 2)
        for name in (".githooks/pre-push", ".radish-layout/check.sh"):
            with self.subTest(name=name), self.assertRaises(ValueError):
                policy.check_path(name, "100644", 2)

    def test_text_and_size(self):
        for raw in [b"\xef\xbb\xbfhi\n", b"x\r\n", b"no LF", b"x \n", b"\0\n", b"\xff\n",
                    b"<<<<<<< conflict\n", b"x\n" * 301, b"x" * 901 + b"\n", (b"a" * 451 + b"\n") * 20]:
            with self.subTest(size=len(raw)), self.assertRaises(ValueError):
                policy.text("AGENTS.md", raw)
        with self.assertRaises(ValueError):
            policy.check_path("AGENTS.md", "100644", 20481)

    def test_metadata(self):
        for header in ["", "maintenance: fixed", "maintenance: living\nstatus: partial",
                       "maintenance: living\nmaintenance: frozen", "maintenance: living\nauthority: accepted"]:
            with self.assertRaises(ValueError):
                policy.frontmatter("note", f"---\n{header}\n---\n")
        policy.frontmatter("note", "---\nmaintenance: living\nstatus: blocked\nstatusNote: missing data\n---\n")

    def test_repository_contract(self):
        files = check.working_tree()
        policy.repository(files)
        for path, wrong in [("CLAUDE.md", "See AGENTS.md\n"),
                            ("docs/README.md", "[bad](missing-file.md)\n"),
                            (policy.ARCH_MAP, "<html></html>\n"),
                            (policy.ARCH_MAP, files[policy.ARCH_MAP].replace("../status/current.md", "../status/none.md")),
                            (policy.ARCH_MAP, files[policy.ARCH_MAP].replace('"status": "待界定"', '"status": "未知"')),
                            (policy.ARCH_MAP, files[policy.ARCH_MAP].replace('"up": ["first-universe"]', '"up": ["missing"]')),
                            (policy.RULESET, files[policy.RULESET].replace("Candidate Quality", "Repo Hygiene")),
                            (policy.RULESET, files[policy.RULESET].replace("refs/heads/master", "refs/heads/dev")),
                            (policy.WORKFLOW, files[policy.WORKFLOW].replace("$RADISH_LAYOUT_BASE", "")),
                            (policy.WORKFLOW, files[policy.WORKFLOW].replace(".radish-layout/check.sh --range 0", "")),
                            (policy.WORKFLOW, files[policy.WORKFLOW].replace("always()", "success()"))]:
            with self.subTest(path=path), self.assertRaises(ValueError):
                policy.repository({**files, path: wrong})

    def test_real_workflow_aggregate(self):
        # Run precisely the inline Python in the workflow, without invoking Actions.
        source = (ROOT / policy.WORKFLOW).read_text(encoding="utf-8")
        code = textwrap.dedent(source.split("python3 - <<'PY'\n", 1)[1].split("\n          PY\n", 1)[0])
        success = {"repository": {"result": "success"}}
        cases = [({}, False), ({"other": {"result": "success"}}, False), (success, True),
                 ({**success, "other": {"result": "success"}}, True)]
        for result in ("failure", "skipped", "cancelled", "", None):
            cases.extend([({"repository": {"result": result}}, False),
                          ({**success, "other": {"result": result}}, False)])
        for checks, expected in cases:
            run = subprocess.run([sys.executable, "-I", "-c", code], env={**os.environ, "CHECKS": json.dumps(checks)},
                                 capture_output=True)
            self.assertEqual(run.returncode == 0, expected, checks)


class GitTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory(prefix="genesis-test-")
        self.addCleanup(folder.cleanup)
        previous = Path.cwd()
        self.addCleanup(os.chdir, previous)
        os.chdir(folder.name)
        env = patch.dict(os.environ, {k: v for k, v in os.environ.items()
                                     if not k.startswith(("GIT_", "RADISH_GENESIS_"))}, clear=True)
        env.start()
        self.addCleanup(env.stop)
        for kind in ("AUTHOR", "COMMITTER"):
            os.environ[f"GIT_{kind}_NAME"] = "Fixture"
            os.environ[f"GIT_{kind}_EMAIL"] = "fixture@example.invalid"
        check.git("init", "-q", "-b", "dev", "--object-format=sha1")
        check.git("config", "core.autocrlf", "false")
        check.git("config", "core.hooksPath", ".githooks")

    def fixture(self, title="test: fixture", parent=None):
        tree = check.git("write-tree").decode().strip()
        parents = ["-p", parent] if parent else []
        return check.git("commit-tree", tree, *parents, "-m", title).decode().strip()

    def test_unborn_and_index_isolation(self):
        path = Path("notes.md")
        path.write_bytes(b"clean\n")
        check.git("add", "notes.md")
        path.write_bytes(b"dirty \n")
        self.assertEqual(check.snapshot()["notes.md"], "clean\n")
        with self.assertRaises(ValueError):
            check.working_tree()
        check.git("add", "notes.md")
        path.write_bytes(b"clean\n")
        with self.assertRaises(ValueError):
            check.snapshot()

    def test_local_repositories_are_optional_and_private(self):
        # Exercise the public rules only in the temporary fixture.
        shutil.copy2(ROOT / ".gitignore", ".gitignore")
        baseline = check.working_tree()
        for directory in ("private", "RadishGenesisNotes", "RadishGenesisLab"):
            with self.subTest(directory=directory):
                sample = Path(directory, "sample.md")
                sample.parent.mkdir()
                sample.write_bytes(b"synthetic\n")
                self.assertTrue(check.git("check-ignore", "--no-index", "--", str(sample)))
                check.git("add", "--force", "--", str(sample))
                with self.assertRaisesRegex(ValueError, "private or generated"):
                    check.snapshot()
                check.git("update-index", "--force-remove", "--", str(sample))
                check.git("init", "-q", "-b", "dev", directory)
                self.assertEqual(check.working_tree(), baseline)
                self.assertFalse(check.git("ls-files", "--", directory))

    def test_intermediate_restricted_file(self):
        start = self.fixture()
        Path("model.pt").write_bytes(b"synthetic\n")
        check.git("add", "--force", "model.pt")
        middle = self.fixture(parent=start)
        check.git("update-index", "--force-remove", "model.pt")
        last = self.fixture(parent=middle)
        self.assertEqual(check.snapshot(last), {})
        with self.assertRaisesRegex(ValueError, "excluded material"):
            check.history(start, last)
        with self.assertRaisesRegex(ValueError, "subject"):
            check.history(start, self.fixture("Merge fake", start))

    def test_push_topology(self):
        root = self.fixture()
        check.git("update-ref", check.DEV, root)
        child = self.fixture("test: more", root)
        dev = f"{check.DEV} {root} {check.DEV} {ZERO}"
        stable = f"{check.DEV} {root} {check.MASTER} {ZERO}"

        def send(*rows):
            check.push("origin", check.ORIGIN, rows)

        with self.assertRaises(ValueError):
            send(dev, stable)
        with patch.dict(os.environ, RADISH_GENESIS_BOOTSTRAP="1"):
            for rows in [(stable,), (dev, stable.replace(root, child)), (dev, stable.replace(check.MASTER, check.MAIN)),
                         (dev, stable.replace(ZERO, child))]:
                with self.assertRaises(ValueError):
                    send(*rows)
            with self.assertRaisesRegex(ValueError, "root baseline"):
                send(dev, stable)
            check.git("update-ref", "refs/remotes/origin/master", root)
            with self.assertRaises(ValueError):
                send(dev, stable)
        with self.assertRaises(ValueError):
            send(f"(delete) {ZERO} {check.DEV} {root}")
        with self.assertRaises(subprocess.CalledProcessError):
            send(f"{check.DEV} {root} {check.DEV} {child}")
        with patch.object(policy, "repository"):
            send(f"{check.DEV} {child} {check.DEV} {root}")

    def stage_hook_fixture(self):
        # Use a throwaway tree with synthetic documents. Never contact a remote.
        for name in policy.REQUIRED:
            path = Path(name)
            path.parent.mkdir(parents=True, exist_ok=True)
            if name.startswith(("scripts/", ".githooks/", ".radish-assets/", ".radish-size/", ".radish-layout/")) or name in (
                policy.RULESET, policy.WORKFLOW, "CLAUDE.md"
            ):
                shutil.copy2(ROOT / name, path)
                if name.endswith("/policy.tsv"):
                    lines = path.read_text(encoding="utf-8").splitlines()
                    normalized = [f"baseline\t{ZERO}" if line.startswith("baseline\t") else line for line in lines]
                    path.write_bytes(("\n".join(normalized) + "\n").encode())
            elif name == policy.ARCH_MAP:
                minimal = json.dumps({
                    "reviewed": "2026-12-25",
                    "phases": [{"id": "S0", "title": "Fixture", "status": "已落地"}],
                    "states": {"已落地": "Fixture state"},
                    "focus": ["root"],
                    "nodes": [{"id": "root", "parent": None, "title": "Root", "stage": "S0", "status": "已落地",
                               "note": "Fixture", "refs": {"当前进度": "../status/current.md"}}]
                }, ensure_ascii=False)
                path.write_bytes(f'<script id="map-data" type="application/json">{minimal}</script>\n'.encode())
            elif name.startswith("docs/") and path.name != "README.md":
                path.write_bytes(b"---\nmaintenance: living\n---\n# Fixture\n")
            else:
                path.write_bytes(b"Fixture\n")
        check.git("add", "--force", "--all", ".")

    def record_baselines(self, root):
        for name in (".radish-assets/policy.tsv", ".radish-size/policy.tsv", ".radish-layout/policy.tsv"):
            path = Path(name)
            path.write_bytes(path.read_bytes().replace(ZERO.encode(), root.encode()))
            check.git("add", name)
        return self.fixture("chore(governance): record policy baselines", root)

    def test_layout_gates(self):
        self.stage_hook_fixture()
        base = self.record_baselines(self.fixture())
        check.git("update-ref", check.DEV, base)
        sample = Path("tools/t0/example.md")
        sample.parent.mkdir(parents=True)
        sample.write_bytes(b"synthetic\n")
        check.git("add", str(sample))
        for command in ("scripts/check-repo.sh", ".githooks/pre-commit"):
            with self.subTest(command=command):
                run = subprocess.run([command], text=True, capture_output=True)
                self.assertNotEqual(run.returncode, 0)
                self.assertIn("[stage-or-probe-code-dir]", run.stderr)

        # A clean tip must not conceal a layout violation on the second ref.
        middle = self.fixture(parent=base)
        check.git("update-index", "--force-remove", "--", str(sample))
        tip = self.fixture(parent=middle)
        self.assertEqual(check.snapshot(base), check.snapshot(tip))
        refs = f"{check.DEV} {base} {check.DEV} {ZERO}\nrefs/heads/topic {tip} refs/heads/topic {base}\n"
        run = subprocess.run([".githooks/pre-push", "origin", check.ORIGIN], input=refs,
                             text=True, capture_output=True)
        self.assertNotEqual(run.returncode, 0)
        self.assertIn("[stage-or-probe-code-dir]", run.stderr)

    def test_offline_hook_sequence(self):
        self.stage_hook_fixture()
        subprocess.run([".githooks/pre-commit"], check=True, capture_output=True)
        Path("msg").write_bytes(b"chore: bootstrap test\n")
        subprocess.run([".githooks/commit-msg", "msg"], check=True, capture_output=True)
        root = self.fixture()
        check.git("update-ref", check.DEV, root)
        data = "".join(f"{check.DEV} {root} {target} {ZERO}\n" for target in (check.MASTER, check.DEV))
        hook = [".githooks/pre-push", "origin", check.ORIGIN]
        with patch.dict(os.environ, RADISH_GENESIS_BOOTSTRAP="1"):
            run = subprocess.run(hook, input=data, text=True, capture_output=True)
            self.assertNotEqual(run.returncode, 0)
            self.assertIn("root baseline", run.stderr)
        child = self.record_baselines(root)
        tip = self.fixture("docs: finalize launch", child)
        check.git("update-ref", check.DEV, tip)
        data = data.replace(root, tip)
        run = subprocess.run(hook, input=data, text=True, capture_output=True)
        self.assertNotEqual(run.returncode, 0)
        with patch.dict(os.environ, RADISH_GENESIS_BOOTSTRAP="1"):
            run = subprocess.run(hook, input=data, text=True, capture_output=True)
            self.assertEqual(run.returncode, 0, run.stderr)
            check.git("update-ref", "refs/remotes/origin/master", tip)
            run = subprocess.run(hook, input=data, text=True, capture_output=True)
            self.assertNotEqual(run.returncode, 0)
        check.git("update-ref", "refs/remotes/origin/master", root)
        run = subprocess.run(hook, input=f"{check.DEV} {child} {check.DEV} {root}\n", text=True, capture_output=True)
        self.assertEqual(run.returncode, 0, run.stderr)
        for flags in (["--history", child], ["--range", root, child]):
            run = subprocess.run(["scripts/check-repo.sh", *flags], capture_output=True)
            self.assertEqual(run.returncode, 0, run.stderr)


if __name__ == "__main__":
    os.chdir(ROOT)
    unittest.main(verbosity=2)
