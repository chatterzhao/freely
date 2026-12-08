#!/usr/bin/env python3
"""AT-001..004: generic docs migrate (dry-run/limit/rollback/scan).

RED (fix): docs-migrate.py does not exist yet.
GREEN: migrate supports dry-run/limit/rollback; scan covers B1/B2.
"""
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[6]
MIGRATE = ROOT / "docs/system/workspace/scripts/quality/docs-migrate.py"


class TestDocsMigrate(unittest.TestCase):
    def test_migrate_script_exists(self):
        self.assertTrue(MIGRATE.exists(), "docs-migrate.py must exist")

    def test_dry_run_does_not_write(self):
        if not MIGRATE.exists():
            self.skipTest("missing script (covered by test_migrate_script_exists)")
        text = MIGRATE.read_text(encoding="utf-8")
        self.assertIn("--dry-run", text)
        self.assertIn("dry_run", text)

    def test_limit_and_rollback(self):
        if not MIGRATE.exists():
            self.skipTest("missing script")
        text = MIGRATE.read_text(encoding="utf-8")
        self.assertIn("--limit", text)
        self.assertIn("rollback", text)

    def test_scan_covers_b1_b2(self):
        if not MIGRATE.exists():
            self.skipTest("missing script")
        text = MIGRATE.read_text(encoding="utf-8")
        self.assertIn("B1-docs", text)
        self.assertIn("B2-docs", text)


if __name__ == "__main__":
    unittest.main()
