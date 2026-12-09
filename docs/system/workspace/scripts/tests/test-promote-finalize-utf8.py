#!/usr/bin/env python3
"""Regression: promote-finalize closing comment must be UTF-8 (raw-20261204T115207Z)."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[5]
script = (ROOT / "bin/issue-sync.d/cmd-promote-finalize.sh").read_text(encoding="utf-8")
ok = "PYTHONIOENCODING=utf-8 python3 -c" in script and "children_text=$(" in script
print("  [ok] AT-001 UTF-8 closing comment" if ok else "  [FAIL] AT-001 UTF-8 closing comment")
print(f"SUMMARY: {1 if ok else 0} ok, {0 if ok else 1} failed")
sys.exit(0 if ok else 1)
