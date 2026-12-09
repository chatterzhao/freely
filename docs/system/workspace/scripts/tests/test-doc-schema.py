#!/usr/bin/env python3
"""Contract tests for raw-20261104T080236Z: canonical doc schemas."""
import importlib.util
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[5]
MOD = ROOT / "docs/system/workspace/scripts/quality/doc_schema.py"
spec = importlib.util.spec_from_file_location("doc_schema_under_test", MOD)
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)


class DocSchemaTests(unittest.TestCase):
    def test_AT001_schema_is_source_of_truth(self):
        schema = m.load_schema("pre-tests")
        self.assertEqual(set(schema["surface_kinds"]),
                         {"unit", "integration", "end_to_end", "real_environment", "post_merge_followthrough"})
        self.assertEqual(set(schema["target_lanes"]),
                         {"feature-local", "premerge-integration", "post-merge-followthrough"})

    def test_AT002_gate_loads_from_schema(self):
        gate = (ROOT / "docs/system/workspace/scripts/quality/pretests-gate").read_text(encoding="utf-8")
        self.assertIn('import doc_schema as _schema', gate)
        self.assertIn('_schema.load_schema("pre-tests")', gate)
        self.assertNotIn('VALID_SURFACE_KINDS = {', gate)

    def test_AT003_validate_reports_invalid_enum(self):
        errors = m.validate_pre_tests("- surface_kind: bogus\n- target_lane: bogus\n")
        self.assertEqual(len(errors), 2)

    def test_AT005_block_sequence_parsed_as_list(self):
        schema = m.load_schema("pre-tests")
        self.assertEqual(schema["required_sections"],
                         ["Unit", "Integration", "End-to-End", "Real-Environment"])
        self.assertEqual(schema["adequacy_required_fields"],
                         ["surface_kind", "target_lane", "promotion_gate"])
        self.assertEqual(schema["adequacy_hint_fields"], ["task_refs", "case_design"])
        self.assertEqual(len(schema["not_applicable_reasons"]), 5)

    def test_AT004_batch_validate_runs(self):
        import subprocess
        import sys
        r = subprocess.run([sys.executable, str(ROOT / "docs/system/workspace/scripts/quality/docs_validate.py"), "--json"],
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 0)
        import json
        out = json.loads(r.stdout)
        self.assertGreater(out["total"], 0)


if __name__ == "__main__":
    unittest.main(verbosity=2)
