#!/usr/bin/env python3
"""Contract tests for raw-20261104T080243Z: unified command usage surfaces."""
import importlib.util
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[5]
MOD = ROOT / "docs/system/workspace/scripts/commands/usage_check.py"
spec = importlib.util.spec_from_file_location("usage_check_under_test", MOD)
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)


class CommandUsageTests(unittest.TestCase):
    def test_AT001_no_stale_patterns(self):
        result = m.check()
        self.assertEqual(result["stale_count"], 0, result["hits"])

    def test_AT002_checker_detects_stale(self):
        line = "freely feedback --repo owner/repo --title x"
        self.assertTrue(m.STALE_PATTERNS["feedback --repo"].search(line))

    def test_AT003_manifest_is_source_of_truth(self):
        manifest = ROOT / "contracts/doc-schema/pre-tests.yaml"
        self.assertTrue(manifest.is_file())


if __name__ == "__main__":
    unittest.main(verbosity=2)
