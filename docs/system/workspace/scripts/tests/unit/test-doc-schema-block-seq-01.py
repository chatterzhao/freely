#!/usr/bin/env python3
"""Function-level tests for doc_schema block-sequence parsing (raw-20261209T084620Z).

RED on baseline: load_schema('pre-tests') returns '' for the four block-sequence
keys. GREEN: those keys are lists with exact expected contents; inline arrays
and existing 4 contract tests remain unchanged.
"""
import importlib.util
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[6]
MOD = ROOT / "docs/system/workspace/scripts/quality/doc_schema.py"
spec = importlib.util.spec_from_file_location("doc_schema_block_seq", MOD)
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)


class TestDocSchemaBlockSequence(unittest.TestCase):
    def test_block_sequence_keys_are_lists(self):
        s = m.load_schema("pre-tests")
        self.assertEqual(s.get("required_sections"),
                         ["Unit", "Integration", "End-to-End", "Real-Environment"])
        self.assertEqual(s.get("adequacy_required_fields"),
                         ["surface_kind", "target_lane", "promotion_gate"])
        self.assertEqual(s.get("adequacy_hint_fields"), ["task_refs", "case_design"])
        self.assertEqual(len(s.get("not_applicable_reasons", [])), 5)

    def test_inline_arrays_unchanged(self):
        s = m.load_schema("pre-tests")
        self.assertIn("unit", s["surface_kinds"])
        self.assertIn("premerge-integration", s["target_lanes"])
        self.assertIn("green", s["red_green_statuses"])

    def test_existing_contract_tests_still_pass(self):
        r = subprocess.run([sys.executable, str(ROOT / "docs/system/workspace/scripts/tests/test-doc-schema.py")],
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)


if __name__ == "__main__":
    unittest.main()
