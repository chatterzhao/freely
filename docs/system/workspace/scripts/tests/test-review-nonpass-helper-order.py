#!/usr/bin/env python3
"""raw-20261212T055405Z: helper must be defined before manual/fail branches call it."""
import subprocess
import tempfile
from pathlib import Path

SRC = Path(__file__).resolve().parents[1] / "worktree" / "pr-review-guarded"
text = SRC.read_text(encoding="utf-8")
P = F = 0
def ok(n):
    global P; P += 1; print("  [ok]", n)
def bad(n, x=""):
    global F; F += 1; print("  [FAIL]", n, x)

print("=== 055405Z review helper order ===")
lines = text.splitlines()
def_line = next((i for i, l in enumerate(lines) if l.startswith("_write_nonpass_review_doc() {")), -1)
call_lines = [i for i, l in enumerate(lines) if '_write_nonpass_review_doc "' in l]
ok("helper defined") if def_line >= 0 else bad("no definition")
ok("manual branch calls helper") if any("manual_required" in lines[i] for i in call_lines) else bad("no manual call")
ok("fail branch calls helper") if any('"fail"' in lines[i] for i in call_lines) else bad("no fail call")
ok("definition before all calls") if def_line >= 0 and all(def_line < c for c in call_lines) else bad("call before definition", f"def={def_line} calls={call_lines}")

# dynamic: source the extracted helper in a temp git repo and call it
with tempfile.TemporaryDirectory(prefix="freely-helper-order-") as td:
    repo = Path(td)
    subprocess.run(["git", "init", "-q"], cwd=repo)
    subprocess.run(["git", "-c", "user.email=t@t", "-c", "user.name=t", "commit", "--allow-empty", "-qm", "init"], cwd=repo)
    review_file = repo / "docs/B2-docs/x/code-reviews/pr-review.md"
    start = text.index("_write_nonpass_review_doc() {")
    depth = 0
    end = start
    for i in range(start, len(text)):
        if text[i] == "{":
            depth += 1
        elif text[i] == "}":
            depth -= 1
            if depth == 0:
                end = i + 1
                break
    helper = text[start:end]
    script = "\n".join([
        "set -u",
        helper,
        f'review_file="{review_file}"',
        "pr_number=1; review_branch=fix/x; base=HEAD; reviewer=test; REVIEWER_SLOT=t",
        "_issue_id=I-1; _review_json='{}'",
        '_write_nonpass_review_doc "manual_required" 1 "ACP bridge unavailable"',
    ])
    r = subprocess.run(["bash", "-c", script], cwd=repo, capture_output=True, text=True)
    ok("helper call exits 0") if r.returncode == 0 else bad("rc", r.stderr[-200:])
    ok("no command not found") if "command not found" not in r.stderr else bad("still command not found")
    ok("non-pass verdict doc written") if review_file.is_file() and "verdict: manual_required" in review_file.read_text() else bad("doc missing/wrong")

print(f"\nRESULT: {P} ok / {F} failed")
raise SystemExit(1 if F else 0)
