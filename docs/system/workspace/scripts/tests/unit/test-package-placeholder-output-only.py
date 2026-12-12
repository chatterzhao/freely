#!/usr/bin/env python3
"""Unit test — raw-20261210T083121Z: package placeholder must be written only
into the output tree, never into the source tree."""
from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[6]
SCRIPT = ROOT / "bin/freely-package"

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
    start = text.find("_is_known_generated_allowlist_path \"$line\"; then")
    block = text[start:start + 700] if start >= 0 else ""
    check("allowlist branch present", start >= 0)
    check("placeholder written to OUTPUT",
          "_write_generated_placeholder \"$dst\"" in block or "_write_generated_placeholder \"$OUTPUT" in block)
    check("no placeholder written to src in allowlist branch",
          "_write_generated_placeholder \"$src\"" not in block)
    check("no cp from src in allowlist branch", "cp \"$src\" \"$dst\"" not in block)
    print(f"SUMMARY: {PASS} ok, {FAIL} failed")
    return 0 if FAIL == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
