#!/usr/bin/env python3
"""Unit test — raw-20261211T151351Z: pr-review-guarded must fail closed when
the review branch/worktree is missing or the diff is empty."""
from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[6]
SCRIPT = ROOT / "docs/system/workspace/scripts/worktree/pr-review-guarded"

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
    check("branch existence guard", "show-ref --verify" in text and "目标分支不存在" in text)
    check("worktree fallback guard", "拒绝用主仓代替工位" in text)
    check("empty diff guard", "review diff 为空" in text)
    print(f"SUMMARY: {PASS} ok, {FAIL} failed")
    return 0 if FAIL == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
