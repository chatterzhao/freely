#!/usr/bin/env python3
"""Unit test — raw-20261210T082656Z: branch gate must not suggest a local
rename for a master that only exists as a remote-tracking branch."""
from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[6]
FREELY = ROOT / "docs/system/workspace/scripts/runtime/freely"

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
    text = FREELY.read_text(encoding="utf-8")
    start = text.find("if grep -qx \"master\" <<< \"$bad_branches\"")
    block = text[start:start + 1200] if start >= 0 else ""
    check("master hint block present", start >= 0)
    check("checks local master before suggesting rename",
          "show-ref --verify --quiet refs/heads/master" in block)
    check("explains remote-only master", "master 仅存在于远端" in block)
    print(f"SUMMARY: {PASS} ok, {FAIL} failed")
    return 0 if FAIL == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
