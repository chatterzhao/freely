#!/usr/bin/env python3
"""Regression test for raw-20261207T035240Z: pre-commit.sh must NOT run
`pretests-gate --staged-only` on a merge-completion commit (MERGE_HEAD present).

A feature-branch merge of develop stages foreign already-committed issue docs;
re-scanning them blocks the merge on debt the feature author did not create.

AT-001 (structural): the pretests-gate invocation is guarded by a MERGE_HEAD
skip (its `else` branch runs the gate only when MERGE_HEAD is absent).

AT-002 (behavioural): the extracted guard block runs pretests-gate on a normal
commit (MERGE_HEAD absent) and skips it on a merge completion (MERGE_HEAD present).

Usage: python3 test-pretests-gate-merge-scope.py [at-001|at-002] [--source-dir DIR]
"""
from __future__ import annotations

import argparse
import subprocess
import sys
import tempfile
from pathlib import Path
import windows_test_support as wbs  # raw-20261207T095011Z: no WSL shim

OK = 0
FAIL = 0


def check(name: str, cond: bool, detail: str = "") -> None:
    global OK, FAIL
    if cond:
        OK += 1
        print(f"ok   {name}")
    else:
        FAIL += 1
        print(f"FAIL {name}" + (f" — {detail}" if detail else ""))


def find_root(start: Path) -> Path:
    for anc in [start] + list(start.parents):
        if (anc / ".git").exists():
            return anc
    return start


ROOT = find_root(Path(__file__).resolve())
HOOK = ROOT / "docs/system/workspace/hooks/pre-commit.sh"
START = "# A merge-completion commit (MERGE_HEAD present)"
END = "# ── Cross-platform compatibility gate"


def guard_block(text: str) -> str:
    i = text.find(START)
    if i < 0:
        return ""
    j = text.find(END, i + 1)
    if j < 0:
        return text[i:]
    return text[i:j]


def at001() -> int:
    text = HOOK.read_text(encoding="utf-8", errors="replace")
    idx = text.find("./bin/pretests-gate --staged-only")
    if idx < 0:
        check("pretests-gate invocation present", False, "call not found")
        return 1
    window = text[max(0, idx - 200):idx]
    has_guard = ("MERGE_HEAD" in window and "else" in window)
    check("pre-commit.sh guards pretests-gate with MERGE_HEAD skip", has_guard)
    return 0 if FAIL == 0 else 1


def run_block(block: str, merge_present: bool) -> bool:
    """Return True if pretests-gate was invoked (via a marker file, since the block
    invokes it inside a command substitution subshell)."""
    merge = "1" if merge_present else "0"
    with tempfile.TemporaryDirectory(prefix="at-pretests-merge-scope-") as td:
        marker = str(Path(td) / "pretests.called")
        script = (
            "#!/usr/bin/env bash\n"
            "set -uo pipefail\n"
            f"MERGE_PRESENT={merge}\n"
            f"MARKER_FILE={marker}\n"
            'git() { if [[ "$1" == "rev-parse" ]]; then [[ "$MERGE_PRESENT" == 1 ]] && return 0 || return 1; fi; }\n'
            '_bin_pretests_gate() { printf "1" > "$MARKER_FILE"; return 0; }\n'
            "if true; then\n"
            + block.replace("./bin/pretests-gate", "_bin_pretests_gate")
            + "\nprintf 'DONE\\n'\n"
            + "exit 0\n"
        )
        sp = Path(td) / "sim.sh"
        sp.write_text(script, encoding="utf-8")
        sp.chmod(0o755)
        subprocess.run(wbs.bash_args(sp), capture_output=True, text=True, timeout=60)
        return Path(marker).is_file()


def at002() -> int:
    text = HOOK.read_text(encoding="utf-8", errors="replace")
    block = guard_block(text)
    if not block:
        check("guard block found", False, "start marker missing")
        return 1
    called_merge = run_block(block, merge_present=True)
    called_normal = run_block(block, merge_present=False)
    check("merge completion skips pretests-gate", not called_merge)
    check("non-merge commit runs pretests-gate", called_normal)
    return 0 if FAIL == 0 else 1


CASES = {"at-001": at001, "at-002": at002}


def main() -> int:
    global OK, FAIL, HOOK
    ap = argparse.ArgumentParser()
    ap.add_argument("case", nargs="?", default="")
    ap.add_argument("--source-dir", default="")
    args = ap.parse_args()
    if args.source_dir:
        HOOK = Path(args.source_dir).resolve() / "docs/system/workspace/hooks/pre-commit.sh"
    if args.case:
        fn = CASES.get(args.case)
        if fn is None:
            print(f"unknown case: {args.case}", file=sys.stderr)
            return 2
        return fn()
    rc = 0
    for n in ("at-001", "at-002"):
        FAIL = 0
        rc |= CASES[n]()
    print(f"SUMMARY: {OK} ok, {FAIL} failed")
    return 0 if rc == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())