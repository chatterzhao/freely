#!/usr/bin/env python3
"""Contract tests for raw-20261104T080040Z: stale artifact cleanup."""
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[5]


class StaleArtifactTests(unittest.TestCase):
    def test_AT001_no_bak_files(self):
        stale = (list(ROOT.rglob("*.bak.py")) + list(ROOT.rglob("*.bak.sh"))
                 + list(ROOT.rglob("*.old.py")) + list(ROOT.rglob("*.old.sh")))
        self.assertEqual(stale, [])

    def test_AT002_githooks_has_no_sh_copies(self):
        self.assertEqual(list((ROOT / ".githooks").glob("*.sh")), [])

    def test_AT003_checker_present(self):
        checker = ROOT / "docs/system/workspace/scripts/quality/check_stale_artifacts.sh"
        self.assertTrue(checker.is_file())
        self.assertIn("stale-artifacts", checker.read_text(encoding="utf-8"))
        self.assertTrue((ROOT / "bin/check-stale-artifacts").is_file())


if __name__ == "__main__":
    unittest.main(verbosity=2)
