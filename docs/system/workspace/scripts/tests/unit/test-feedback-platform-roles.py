#!/usr/bin/env python3
"""Unit test — raw-20261210T123321Z: feedback create sources config before adapter.

Static structural guard complementing the integration harness
`docs/system/workspace/scripts/tests/test-feedback-platform-roles.py`.

Exit 0 iff the create branch of cmd_feedback exports config.toml (incl.
capability roles) before spawning platform-adapter, and derives primary from
FREELY_PRIMARY_PLATFORM.
"""
from __future__ import annotations

import sys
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
    if not FREELY.is_file():
        check("runtime/freely exists", False, str(FREELY))
        return 1
    text = FREELY.read_text(encoding="utf-8")
    start = text.find("cmd_feedback()")
    if start < 0:
        check("cmd_feedback defined", False)
        return 1
    end = text.find("\ncmd_", start + 10)
    whole = text[start:end if end > start else start + 12000]
    marker = "feedback create (existing behaviour)"
    at = whole.find(marker)
    body = whole[at:] if at != -1 else whole

    source_at = body.find("source_config")
    adapter_at = body.find("platform-adapter.py")
    check("cmd_feedback create calls source_config", source_at != -1)
    check("source_config precedes platform-adapter call",
          source_at != -1 and adapter_at != -1 and source_at < adapter_at,
          f"source_at={source_at} adapter_at={adapter_at}")
    check("create branch references FREELY_PRIMARY_PLATFORM",
          "FREELY_PRIMARY_PLATFORM" in body)
    print(f"SUMMARY: {PASS} ok, {FAIL} failed")
    return 0 if FAIL == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
