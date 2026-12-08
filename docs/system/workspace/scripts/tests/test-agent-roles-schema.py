#!/usr/bin/env python3
"""Regression: agent roles schema + fail-closed validator (raw-20261104T080139Z)."""
from __future__ import annotations
import sys
import tempfile
from pathlib import Path
ROOT = Path(__file__).resolve().parents[5]
sys.path.insert(0, str(ROOT / "docs/system/workspace/scripts/quality"))
from agent_roles_validate import validate  # noqa: E402

schema = ROOT / "contracts/agents/roles.schema.yaml"
roles = ROOT / "docs/system/workspace/agents/agent-roles.toml"
checks = [
    ("schema exists", schema.is_file()),
    ("current config valid", validate(roles, schema)["ok"]),
]
# Fail-closed: a role missing 'skills' must be rejected.
with tempfile.TemporaryDirectory() as td:
    bad = Path(td) / "agent-roles.toml"
    bad.write_text('[bad]\nname = "Bad"\ndescription = "no skills"\n', encoding="utf-8")
    checks.append(("missing field rejected", not validate(bad, schema)["ok"]))
ok = all(c for _, c in checks)
for name, cond in checks:
    print(f"  [{'ok' if cond else 'FAIL'}] {name}")
print(f"SUMMARY: {sum(1 for _, c in checks if c)} ok, {sum(1 for _, c in checks if not c)} failed")
sys.exit(0 if ok else 1)
