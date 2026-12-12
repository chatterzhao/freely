#!/usr/bin/env python3
"""RED test: CI config keys must be upserted and exposed to shell."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[6]
freely = (ROOT / "docs/system/workspace/scripts/runtime/freely").read_text(encoding="utf-8")
sh = (ROOT / "docs/system/workspace/scripts/runtime/platform-roles.sh").read_text(encoding="utf-8")
fails = []


def check(name, ok, detail=""):
    print(("ok   " if ok else "FAIL ") + name + ((" " + detail) if detail else ""))
    if not ok:
        fails.append(name)


check("AT-001 init upserts FREELY_CI_PLATFORM", "FREELY_CI_PLATFORM" in freely)
check("AT-002 init upserts FREELY_CI_REQUIRED", "FREELY_CI_REQUIRED" in freely)
check("AT-003 shell exposes ci_required accessor", "freely_platform_ci_required" in sh)
check("AT-004 no CI keys keeps legacy", "ci_required" in sh and ":-0" in sh)
print(f"SUMMARY: {4 - len(fails)} ok, {len(fails)} failed")
raise SystemExit(1 if fails else 0)
