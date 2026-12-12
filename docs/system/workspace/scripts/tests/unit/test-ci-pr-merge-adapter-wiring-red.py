#!/usr/bin/env python3
"""RED test: pr-merge CI decision must use adapter, not hardcoded gh api."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[6]
merge = (ROOT / "docs/system/workspace/scripts/worktree/pr-merge-guarded").read_text(encoding="utf-8")
align = (ROOT / "docs/system/workspace/scripts/tests/test-governance-check-doc-alignment.py").read_text(encoding="utf-8")
fails = []


def check(name, ok, detail=""):
    print(("ok   " if ok else "FAIL ") + name + ((" " + detail) if detail else ""))
    if not ok:
        fails.append(name)


n_gh = merge.count("gh api")
check("AT-001 adapter-based CI gate present", "list_ci_checks" in merge or "ci_checks" in merge)
check("AT-002 no gh api check-runs call sites", 'check-runs' not in merge and n_gh == 0, f"gh_api={n_gh}")
check("AT-003 doc-alignment no-self-sign guard intact", "no call site" in align or "call site" in align)
print(f"SUMMARY: {3 - len(fails)} ok, {len(fails)} failed")
raise SystemExit(1 if fails else 0)
