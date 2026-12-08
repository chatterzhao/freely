#!/usr/bin/env python3
"""Regression: doctor source-mode exemption (raw-20261208T155539Z)."""
from __future__ import annotations
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[5]
sys.path.insert(0, str(ROOT / "docs/system/workspace/scripts/quality"))
from install_state import check_state  # noqa: E402
src = (ROOT / "docs/system/workspace/scripts/quality/install_state.py").read_text(encoding="utf-8")
r = check_state(Path("/tmp/freely-empty-home"), ROOT, ROOT / "bin/freely")
checks = [
    ("source mode ok", r.get("ok") is True and r.get("details", {}).get("mode") == "source"),
    ("installed mode still strict", 'details["mode"] = "installed"' in src and "dangling latest" in src),
]
ok = all(c for _, c in checks)
for name, cond in checks:
    print(f"  [{'ok' if cond else 'FAIL'}] {name}")
print(f"SUMMARY: {sum(1 for _, c in checks if c)} ok, {sum(1 for _, c in checks if not c)} failed")
sys.exit(0 if ok else 1)
