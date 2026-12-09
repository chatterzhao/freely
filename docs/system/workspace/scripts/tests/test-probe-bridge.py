#!/usr/bin/env python3
"""Contract tests for raw-20261104T080124Z: Probe positioning and bridge schema."""
import importlib.util
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[5]
MOD = ROOT / "docs/system/workspace/scripts/commands/check_probe_bridge.py"
spec = importlib.util.spec_from_file_location("check_probe_bridge_under_test", MOD)
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)


class ProbeBridgeTests(unittest.TestCase):
    def test_AT001_intent_positions_probe(self):
        text = (ROOT / "docs/PROJECT_INTENT.md").read_text(encoding="utf-8")
        self.assertIn("Probe 与 GUI / core 的关系", text)
        self.assertIn("诊断/观测用外壳", text)

    def test_AT002_canonical_schema_exists(self):
        self.assertTrue(m.SCHEMA.is_file())

    def test_AT003_all_sources_aligned(self):
        result = m.check()
        self.assertTrue(result["ok"], result)
        self.assertEqual(len(result["sources"]), 3)


if __name__ == "__main__":
    unittest.main(verbosity=2)
