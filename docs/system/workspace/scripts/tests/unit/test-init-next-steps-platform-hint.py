#!/usr/bin/env python3
"""Unit test — raw-20261210T083034Z: init next-steps must not ask users to
confirm an already auto-filled FREELY_REPO_PLATFORMS."""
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
    start = text.find('echo "┌─ 下一步')
    block = text[start:start + 2200] if start >= 0 else ""
    check("next-steps block present", start >= 0)
    check("does not ask to confirm FREELY_REPO_PLATFORMS",
          "至少需确认: FREELY_REPO_PLATFORMS" not in block)
    check("points to config.toml.example template",
          "config.toml.example" in block)
    print(f"SUMMARY: {PASS} ok, {FAIL} failed")
    return 0 if FAIL == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
