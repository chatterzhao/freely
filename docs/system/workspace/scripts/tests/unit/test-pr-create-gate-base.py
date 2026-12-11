#!/usr/bin/env python3
"""Unit test — raw-20261211T101019Z: pr-create must use a fresh gate baseline
when the local develop ref cannot be synced (dirty primary worktree)."""
from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[6]
SCRIPT = ROOT / "docs/system/workspace/scripts/worktree/pr-create-guarded"

PASS = 0
FAIL = 0


def check(name: str, cond: bool, detail: str = "") -> None:
    global PASS, FAIL
    if cond:
        PASS += 1
        print(f"[ok] {name}")
    else:
        FAIL += 1
        print(f"[FAIL] {name}" + (f" — {detail}" if detail else ""))


def main() -> int:
    text = SCRIPT.read_text(encoding="utf-8")
    check("gate base variable declared", "_gate_base=\"$base\"" in text or "_gate_base=${base}" in text)
    check("dirty path switches gate base to origin",
          "_gate_base=\"$_origin_ref\"" in text or "_gate_base=refs/remotes" in text)
    check("gate range uses gate base", "--range \"$_gate_base..HEAD\"" in text)
    print(f"SUMMARY: {PASS} ok, {FAIL} failed")
    return 0 if FAIL == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
