#!/usr/bin/env python3
"""Regression: dedicated pr-merge lane core (raw-20261208T152157Z)."""
from __future__ import annotations
import datetime as dt
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[5]
sys.path.insert(0, str(ROOT / "docs/system/workspace/scripts/runtime"))
from merge_lane import classify_pr, stop_after  # noqa: E402

now = dt.datetime(2026, 12, 8, 12, 0, tzinfo=dt.timezone.utc)
checks = [
    ("stop_after default", stop_after(str(ROOT)) in ("full", "pr_create")),
    ("pickup without doing", classify_pr(number="1", head="fix/x", base="develop", state="OPEN", doing_since=None, now=now)["decision"] == "pickup"),
    ("takeover eligible", classify_pr(number="2", head="fix/y", base="develop", state="OPEN", doing_since="2026-12-08T10:00:00Z", now=now, timeout_secs=3600)["decision"] == "takeover_eligible"),
    ("skip active doing", classify_pr(number="3", head="fix/z", base="develop", state="OPEN", doing_since="2026-12-08T11:50:00Z", now=now, timeout_secs=3600)["decision"] == "skip"),
]
ok = all(c for _, c in checks)
for name, cond in checks:
    print(f"  [{'ok' if cond else 'FAIL'}] {name}")
print(f"SUMMARY: {sum(1 for _, c in checks if c)} ok, {sum(1 for _, c in checks if not c)} failed")
sys.exit(0 if ok else 1)
