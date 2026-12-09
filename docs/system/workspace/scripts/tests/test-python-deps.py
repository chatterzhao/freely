#!/usr/bin/env python3
"""Contract tests for raw-20261208T152209Z: declared Python deps."""
import importlib.util
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[5]
MOD = ROOT / "docs/system/workspace/scripts/commands/check_python_deps.py"
spec = importlib.util.spec_from_file_location("check_python_deps_under_test", MOD)
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)


class PythonDepsTests(unittest.TestCase):
    def test_AT001_requirements_declared(self):
        declared = m.declared()
        self.assertIn("a2a-sdk[http-server]", declared)
        self.assertIn("PyYAML", declared)

    def test_AT002_module_mapping(self):
        self.assertEqual(m.IMPORT_MAP["a2a-sdk"], "a2a")
        self.assertEqual(m.IMPORT_MAP["PyYAML"], "yaml")

    def test_AT003_checker_reports_declared(self):
        result = m.check()
        self.assertEqual(result["requirements"], "requirements.txt")
        self.assertEqual(len(result["declared"]), 2)


if __name__ == "__main__":
    unittest.main(verbosity=2)
