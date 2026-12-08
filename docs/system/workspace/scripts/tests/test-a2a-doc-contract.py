#!/usr/bin/env python3
"""Contract: A2A capability docs stay aligned with the runtime.

raw-20261104T080033Z: the implementation-status checklist drifted from the
code, the Agent Card schema was embedded in Markdown with no machine
validation, and the exit_kind deprecation note did not distinguish the
runtime loop-guard parameter from the A2A Task state.
"""
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[5]
A2A = ROOT / "docs/system/workspace/a2a"
RUNTIME = ROOT / "docs/system/workspace/scripts/runtime/a2a"


class A2ADocContractTests(unittest.TestCase):
    def test_agent_card_schema_is_machine_readable(self):
        schema_path = A2A / "agent-card.schema.json"
        self.assertTrue(schema_path.is_file(), "Agent Card schema must be a standalone JSON file")
        data = json.loads(schema_path.read_text(encoding="utf-8"))
        self.assertEqual(data.get("type"), "object")
        for key in ("name", "description", "capabilities", "skills"):
            self.assertIn(key, data.get("properties", {}), f"missing schema property: {key}")
        md = (A2A / "agent-card-schema.md").read_text(encoding="utf-8")
        self.assertIn("agent-card.schema.json", md, "Markdown must reference the standalone schema")

    def test_implementation_status_names_real_symbols(self):
        md = (A2A / "protocol-design.md").read_text(encoding="utf-8")
        section = md.split("## 实现状态", 1)[1]
        for symbol in ("a2a_server.py", "a2a_client.py", "a2a_registry.py", "test_a2a.py"):
            self.assertIn(symbol, section, f"status checklist must name code symbol: {symbol}")
        for symbol in ("a2a_server.py", "a2a_client.py", "a2a_registry.py", "test_a2a.py"):
            self.assertTrue((RUNTIME / symbol).is_file(), f"declared symbol missing: {symbol}")

    def test_exit_kind_deprecation_scope_is_explicit(self):
        md = (A2A / "exit-kind-mapping.md").read_text(encoding="utf-8")
        self.assertIn("内部参数", md, "must clarify exit_kind is a runtime loop-guard parameter")
        self.assertIn("A2A Task state", md, "must distinguish internal parameter from A2A state")


if __name__ == "__main__":
    unittest.main()
