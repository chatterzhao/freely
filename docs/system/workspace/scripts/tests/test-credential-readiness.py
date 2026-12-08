#!/usr/bin/env python3
"""Regression: credential readiness aggregate + auth dispatch (raw-20261208T162331Z)."""
from __future__ import annotations
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[5]
sys.path.insert(0, str(ROOT / "docs/system/workspace/scripts/sync"))
import importlib.util
p = ROOT / "docs/system/workspace/scripts/sync/platform-adapter.py"
spec = importlib.util.spec_from_file_location("pa", p)
pa = importlib.util.module_from_spec(spec)
sys.modules["pa"] = pa
spec.loader.exec_module(pa)
rt = (ROOT / "docs/system/workspace/scripts/runtime/freely").read_text(encoding="utf-8")
checks = [
    ("aggregate function", callable(getattr(pa, "credential_readiness", None))),
    ("auth dispatch", "auth) cmd_auth" in rt),
    ("aggregate correctness", set(pa.credential_readiness(["github", "gitee"]).keys()) == {"github", "gitee"}),
]
ok = all(c for _, c in checks)
for name, cond in checks:
    print(f"  [{'ok' if cond else 'FAIL'}] {name}")
print(f"SUMMARY: {sum(1 for _, c in checks if c)} ok, {sum(1 for _, c in checks if not c)} failed")
sys.exit(0 if ok else 1)
