#!/usr/bin/env python3
"""Regression: capability index exists (raw-20261208T152050Z)."""
from __future__ import annotations
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[5]
p = ROOT / "docs/project-docs/README.md"
ok = p.is_file() and all(k in p.read_text(encoding="utf-8") for k in ("QUICKSTART", "PROJECT_INTENT", "skills"))
print(f"  [{'ok' if ok else 'FAIL'}] AT-001 capability index")
print(f"SUMMARY: {1 if ok else 0} ok, {0 if ok else 1} failed")
sys.exit(0 if ok else 1)
