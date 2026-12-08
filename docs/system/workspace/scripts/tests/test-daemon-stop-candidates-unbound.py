#!/usr/bin/env python3
"""Regression: daemon stop candidate pids are initialized (raw-20261208T115840Z)."""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[5]
src = (ROOT / "docs/system/workspace/scripts/runtime/freely").read_text(encoding="utf-8")
m = re.search(r"stop_project_runtime\(\)\s*\{(.{0,600})", src, re.S)
block = m.group(1) if m else ""
names = ("supervisor_candidates", "watchdog_candidates", "dispatcher_candidates")
ok = all(re.search(rf"\b{name}=\"\"", block) for name in names)
print(f"  [{'ok' if ok else 'FAIL'}] AT-001 candidate pids initialized")
print(f"SUMMARY: {1 if ok else 0} ok, {0 if ok else 1} failed")
sys.exit(0 if ok else 1)
