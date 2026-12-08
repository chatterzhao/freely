#!/usr/bin/env python3
"""Regression test: wt-close must use the resolved worktree path (git worktree list)
for PROJECT_WORKTREE_PATH / ISSUES_DIR, not a directory name derived from the branch.

This matters when wt-create gives the worktree directory a uniqueness suffix
(e.g. `...-c57cfac2`): the derived name lacks the suffix, so wt-close would read
a non-existent issue.md (missing_local) and fail-open on Phase 0/1.

AT-001 (unit): the resolve block overrides PROJECT_WORKTREE_PATH with "$wt_path".
AT-002 (behavioural): running the extracted resolve block with a stubbed
`_resolve_worktree_path` that returns a suffixed path makes ISSUES_DIR point at the
suffixed directory, where the raw issue.md is actually readable.
"""
from __future__ import annotations

import subprocess
import sys
import tempfile
from pathlib import Path
import windows_test_support as wbs  # raw-20261207T095011Z: no WSL shim

KEY = "20261201T094858Z"


def find_root(start: Path) -> Path:
    for anc in [start] + list(start.parents):
        if (anc / ".git").exists():
            return anc
    return start


ROOT = find_root(Path(__file__).resolve())
WT_CLOSE = ROOT / "docs/system/workspace/scripts/worktree/wt-close"
START = "# ── Resolve worktree path ──"
END = "# ── Extract issue id ──"


def resolve_block() -> str:
    text = WT_CLOSE.read_text(encoding="utf-8", errors="replace")
    i = text.find(START)
    j = text.find(END, i + 1) if i >= 0 else -1
    if i < 0 or j < 0:
        return ""
    return text[i:j]


def at001() -> int:
    block = resolve_block()
    if not block:
        print("FAIL at-001: wt-close resolve block not found")
        return 1
    if 'PROJECT_WORKTREE_PATH="$wt_path"' in block:
        print("PASS at-001: wt-close resolve block overrides path with wt_path")
        return 0
    print("FAIL at-001: wt-close keeps derived PROJECT_WORKTREE_PATH")
    return 1


def at002() -> int:
    block = resolve_block()
    if not block:
        print("FAIL at-002: ISSUES_DIR points to derived path without suffix")
        return 1
    with tempfile.TemporaryDirectory(prefix="at-wt-close-suffix-") as td:
        wts = Path(td) / "wts"
        derived = wts / f"fix-raw-{KEY}-slug"
        suffixed = wts / f"fix-raw-{KEY}-slug-c57cfac2"
        raw_dir = suffixed / "docs/B1-docs" / f"raw-{KEY}"
        raw_dir.mkdir(parents=True)
        (raw_dir / "issue.md").write_text("---\nphase_state: absorbed\n---\n", encoding="utf-8")
        derived.mkdir(parents=True)

        script = (
            "set -uo pipefail\n"
            f"branch='fix/raw-{KEY}-slug'\n"
            "FORCE=false\nPLATFORM_ONLY=false\n"
            f"PROJECT_WORKTREES_ROOT='{wts}'\n"
            f"PROJECT_WORKTREE_PATH='{derived}'\n"
            'ISSUES_DIR="$PROJECT_WORKTREE_PATH/docs/B1-docs"\n'
            f"_resolve_worktree_path() {{ printf '%s\\n' '{suffixed}'; }}\n"
            + block
            + "\nprintf 'FINAL_ISSUES_DIR=%s\\n' \"$ISSUES_DIR\"\n"
            "printf 'FINAL_WT=%s\\n' \"$PROJECT_WORKTREE_PATH\"\n"
        )
        sp = Path(td) / "run.sh"
        sp.write_text(script, encoding="utf-8")
        r = subprocess.run(wbs.bash_args(sp), capture_output=True, text=True, timeout=120)
        out = (r.stdout or "") + (r.stderr or "")
        expected_issues = str(suffixed / "docs/B1-docs")
        expected_file = suffixed / "docs/B1-docs" / f"raw-{KEY}" / "issue.md"
        if f"FINAL_ISSUES_DIR={expected_issues}" in out and expected_file.is_file():
            print("PASS at-002: wt-close reads raw issue from suffixed worktree path")
            return 0
        print("FAIL at-002: ISSUES_DIR points to derived path without suffix")
        print(out.strip()[-400:])
        return 1


CASES = {"at-001": at001, "at-002": at002}


def main() -> int:
    if len(sys.argv) > 1:
        fn = CASES.get(sys.argv[1])
        if fn is None:
            print(f"unknown case: {sys.argv[1]}", file=sys.stderr)
            return 2
        return fn()
    rc = 0
    for name in ("at-001", "at-002"):
        rc |= CASES[name]()
    return 0 if rc == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
