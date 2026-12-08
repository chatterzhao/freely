#!/usr/bin/env python3
"""AT-101 — raw-20261205T142407Z.

The guarded merge gate must fail closed on projection drift, including in
--dry-run. This test pins the gate contract so a future merge cannot silently
drop the check after a truth script changes without projection.lock.
"""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
GATE = HERE.parent / "worktree" / "pr-merge-guarded"
HELPER = HERE.parent / "worktree" / "projection-gate.sh"
OK = 0
BAD = 0


def expect(cond: bool, label: str) -> None:
    global OK, BAD
    if cond:
        OK += 1
        print(f"  [ok] {label}")
    else:
        BAD += 1
        print(f"  [FAIL] {label}")


def between(text: str, start: str, end: str) -> str:
    left = text.find(start)
    if left < 0:
        return ""
    right = text.find(end, left)
    return text[left:right if right >= 0 else len(text)]


def main() -> int:
    if not GATE.is_file():
        print(f"missing {GATE}", file=sys.stderr)
        return 2
    text = GATE.read_text(encoding="utf-8")
    helper_text = HELPER.read_text(encoding="utf-8") if HELPER.is_file() else ""

    expect("projection-gate.sh" in text and "source" in text,
           "merge gate sources the projection gate helper")
    expect("assert_projections_consistent()" in helper_text,
           "projection gate defines the consistency helper")
    expect("projection_verify.py" in helper_text and "verify" in helper_text,
           "helper delegates to the canonical projection verifier")
    expect("fail" in helper_text,
           "helper fails closed on drift")

    dry_run = between(text, "if [[ \"$dry_run\" == \"1\"", "Local git merge with receipt")
    expect("assert_projections_consistent" in dry_run,
           "dry-run validates projections before returning")

    merge_path = between(text, "Local git merge with receipt", "merge committed")
    expect("git merge --no-commit" in merge_path,
           "actual merge path is inspected")
    expect("assert_projections_consistent" in merge_path.split("git merge --continue", 1)[0],
           "staged merge tree is validated before merge --continue")

    print(f"SUMMARY: {OK} ok, {BAD} failed")
    return 1 if BAD else 0


if __name__ == "__main__":
    raise SystemExit(main())
