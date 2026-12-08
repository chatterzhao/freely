#!/usr/bin/env python3
"""Regression: close checks fail closed on unconfigured git-remote platforms (raw-20261201T061313Z)."""
from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[5]
SYNC = ROOT / "docs/system/workspace/scripts/sync"
sys.path.insert(0, str(SYNC))

spec = importlib.util.spec_from_file_location("pa_drift", SYNC / "platform-adapter.py")
mod = importlib.util.module_from_spec(spec)
sys.modules["pa_drift"] = mod
spec.loader.exec_module(mod)

src = (SYNC / "platform-adapter.py").read_text(encoding="utf-8")
checks = [
    ("source uses drift detection", "detected_git_remote_platforms()" in src.split("def find_open_replicas_by_local_id", 1)[1].split("def ", 2)[0]),
]
# Dynamic: configured=[gitee], remotes=[github,gitee] -> ok=False, degraded names github.
orig_configured = mod.configured_platforms
orig_detected = mod.detected_git_remote_platforms
orig_records = mod.list_open_issue_records
orig_handlers = mod._handlers
try:
    mod.configured_platforms = lambda: ["gitee"]
    mod.detected_git_remote_platforms = lambda: ["github", "gitee"]
    mod.list_open_issue_records = lambda platforms=None: {}
    mod._handlers = lambda: []
    truth = mod.find_open_replicas_by_local_id("raw-test", "raw")
    checks.append(("fail-closed on unconfigured platform",
                   (truth.get("ok") is False) and any(
                       "github" in str(d.get("platform")) and "not configured" in str(d.get("error"))
                       for d in (truth.get("degraded") or []))))
finally:
    mod.configured_platforms = orig_configured
    mod.detected_git_remote_platforms = orig_detected
    mod.list_open_issue_records = orig_records
    mod._handlers = orig_handlers

ok = all(cond for _, cond in checks)
for name, cond in checks:
    print(f"  [{'ok' if cond else 'FAIL'}] {name}")
print(f"SUMMARY: {sum(1 for _, c in checks if c)} ok, {sum(1 for _, c in checks if not c)} failed")
sys.exit(0 if ok else 1)
