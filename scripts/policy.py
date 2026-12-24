"""Project-specific invariants for a text-only research repository."""
import json
import posixpath
import re
from pathlib import PurePosixPath
from urllib.parse import unquote

RULESET = ".github/rulesets/master-protection.json"
WORKFLOW = ".github/workflows/pr-check.yml"
EXECUTABLES = {".githooks/" + name for name in ("commit-msg", "pre-commit", "pre-push")}
EXECUTABLES.update({"scripts/check-repo.sh", ".radish-assets/check.sh", ".radish-size/check.sh"})
REQUIRED = set("""
.editorconfig .gitattributes .gitignore README.md AGENTS.md CLAUDE.md LICENSE
CODE_OF_CONDUCT.md SECURITY.md CONTRIBUTING.md .github/PULL_REQUEST_TEMPLATE.md
.github/ISSUE_TEMPLATE/config.yml .github/ISSUE_TEMPLATE/bug-report.yml
.github/ISSUE_TEMPLATE/research-proposal.yml .github/rulesets/README.md
.radish-assets/policy.tsv .radish-size/policy.tsv
docs/README.md docs/STANDARDS.md docs/status/current.md docs/governance/repository-governance.md
docs/research/method.md docs/experiments/template.md docs/architecture/boundaries.md
scripts/check_repo.py scripts/test_governance.py scripts/policy.py
""".split()) | EXECUTABLES | {RULESET, WORKFLOW}

PRIVATE_DIRS = set("""
.idea .vscode .claude .codex .venv __pycache__ .pytest_cache .cache
private secrets tmp .tmp runs checkpoints weights trajectories wandb
build dist target node_modules artifacts output
""".split())
BLOCKED = set("""
.local .key .pem .p12 .pfx .log .pyc .pyo .pyd .pt .pth .ckpt .onnx .safetensors
.pkl .pickle .npy .npz .h5 .hdf5 .parquet .gguf .bin .zip .tgz .tar .gz .7z
""".split())
TITLE = re.compile(r"(?:feat|fix|docs|research|test|ci|build|chore|refactor|perf|revert|style)"
                   r"(?:\([a-z0-9][a-z0-9._/-]*\))?!?: \S.*")
CREDIT = re.compile(r"(?im)^\s*(?:co-authored-by\s*:|generated (?:with|by)\b).*"
                    r"\b(?:claude|anthropic|openai|codex|chatgpt|gemini|copilot|cursor|"
                    r"devin|antigravity|windsurf|cline|aider|ai)\b")
LINK = re.compile(r"\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")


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
    require(fields.keys() <= {"maintenance", "status", "statusNote", "authority"}, f"{name}: unknown field")
    require(fields.get("maintenance") in {"frozen", "living", "normative"}, f"{name}: invalid maintenance")
    require(fields.get("authority") in {None, "reference"}, f"{name}: invalid authority")
    state = fields.get("status")
    require(state in {None, "open", "partial", "done", "blocked", "closed"}, f"{name}: invalid status")
    require(state not in {"partial", "blocked"} or "statusNote" in fields, f"{name}: missing statusNote")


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


def repository(files):
    missing = REQUIRED - files.keys()
    require(not missing, "missing files: " + ", ".join(sorted(missing)))
    require(files["CLAUDE.md"] == "# Claude Code Entry\n\nSee @AGENTS.md\n", "incorrect CLAUDE.md pointer")
    ruleset(json.loads(files[RULESET]))
    workflow = files[WORKFLOW]
    for line in ("  pull_request:", "    branches: [dev, master]", "  workflow_dispatch:", "  contents: read",
                 "    name: Candidate Quality", "    needs: [repository]", "    if: always()",
                 "          persist-credentials: false", "          fetch-depth: 0",
                 '        run: bash .radish-assets/check.sh --range "$RADISH_ASSET_BASE" "$RADISH_ASSET_HEAD"',
                 '        run: bash .radish-size/check.sh --range "$RADISH_SIZE_BASE" "$RADISH_SIZE_HEAD"',
                 '        run: ./scripts/check-repo.sh --range "$BASE_SHA" "$HEAD_SHA"',
                 '          bash .radish-assets/check.sh --range 0 "$GITHUB_SHA"',
                 '          bash .radish-size/check.sh --range 0 "$GITHUB_SHA"',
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
