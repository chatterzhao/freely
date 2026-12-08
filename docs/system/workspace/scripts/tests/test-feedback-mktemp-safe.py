#!/usr/bin/env python3
"""Regression: production mktemp uses literal /tmp templates (raw-20261202T060135Z)."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[5]
files = [
    ROOT / "docs/system/workspace/scripts/worktree/wt-create",
    ROOT / "docs/system/workspace/scripts/runtime/freely",
    ROOT / "docs/system/workspace/scripts/worktree/pr-merge-guarded",
]
ok = True
for p in files:
    text = p.read_text(encoding="utf-8", errors="replace")
    bad = ("mktemp -t" in text or 'mktemp "${TMPDIR:-/tmp}' in text or 'mktemp -d "${TMPDIR:-/tmp}' in text)  # cpgate-allow CP-001
    if bad:
        ok = False
        print(f"  [FAIL] {p.name}: non-literal /tmp template")
    else:
        print(f"  [ok] {p.name}: literal /tmp template")
print(f"SUMMARY: {1 if ok else 0} ok, {0 if ok else 1} failed")
sys.exit(0 if ok else 1)
