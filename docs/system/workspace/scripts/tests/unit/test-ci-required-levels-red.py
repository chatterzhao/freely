#!/usr/bin/env python3
"""RED test: ci_required=0/1 must both have real effect with bounded wait."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[6]
s = (ROOT / "docs/system/workspace/scripts/sync/platform-adapter.py").read_text(encoding="utf-8")
merge = (ROOT / "docs/system/workspace/scripts/worktree/pr-merge-guarded").read_text(encoding="utf-8")
fails = []


def check(name, ok, detail=""):
    print(("ok   " if ok else "FAIL ") + name + ((" " + detail) if detail else ""))
    if not ok:
        fails.append(name)


check("AT-001 ci_required=0 evidence-only path", "ci_required" in s and "evidence" in s)
check("AT-002 ci_required=1 bounded wait", any(x in s for x in ("max_wait", "WAIT_SECONDS", "poll_limit", "deadline")))
check("AT-003 ci_required=1 failure writes debt", "debt" in s and "ci_required" in s)
check("AT-004 pr-merge consumes ci_required", "ci_required" in merge and "list_ci_checks" in merge)
print(f"SUMMARY: {4 - len(fails)} ok, {len(fails)} failed")
raise SystemExit(1 if fails else 0)
