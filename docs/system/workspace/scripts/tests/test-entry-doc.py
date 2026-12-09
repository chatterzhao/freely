#!/usr/bin/env python3
"""Contract tests for raw-20261104T080047Z: first-hop entry doc."""
import importlib.util
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[5]
MOD = ROOT / "docs/system/workspace/scripts/commands/check_entry_links.py"
spec = importlib.util.spec_from_file_location("check_entry_links_under_test", MOD)
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)


class EntryDocTests(unittest.TestCase):
    def test_AT001_entry_is_short_and_complete(self):
        result = m.check()
        self.assertTrue(result["ok"], result)
        self.assertLessEqual(result["lines"], 80)
        text = m.ENTRY.read_text(encoding="utf-8")
        for heading in ("现在在哪", "下一步做什么", "三条硬约束", "去哪查细节"):
            self.assertIn(heading, text)

    def test_AT002_all_links_valid(self):
        self.assertEqual(m.check()["broken"], [])


if __name__ == "__main__":
    unittest.main(verbosity=2)
