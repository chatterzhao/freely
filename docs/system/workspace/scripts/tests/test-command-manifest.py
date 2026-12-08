#!/usr/bin/env python3
"""Contract tests for raw-20261104T080251Z: command manifests."""
import importlib.util
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[5]
MOD = ROOT / "docs/system/workspace/scripts/commands/command_manifest.py"
spec = importlib.util.spec_from_file_location("command_manifest_under_test", MOD)
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)


class CommandManifestTests(unittest.TestCase):
    def test_AT001_full_manifest_coverage(self):
        cov = m.coverage()
        self.assertEqual(cov["manifest_count"], cov["total"])
        self.assertEqual(cov["manifest_percent"], 100.0)
        self.assertEqual(cov["missing"], [])

    def test_AT002_high_risk_commands_audited(self):
        for name in ("pr-create-guarded", "pr-merge-guarded", "issue-sync"):
            manifest = m.read_manifest(name)
            self.assertEqual(manifest.get("audit_status"), "audited", name)
            self.assertTrue(manifest.get("dry_run") is True or name == "issue-sync", name)
            self.assertIn("gates", manifest, name)

    def test_AT003_manifest_fields_present(self):
        for name in m.commands()[:5]:
            manifest = m.read_manifest(name)
            for field in m.FIELDS:
                self.assertIn(field, manifest, f"{name}:{field}")


if __name__ == "__main__":
    unittest.main(verbosity=2)
