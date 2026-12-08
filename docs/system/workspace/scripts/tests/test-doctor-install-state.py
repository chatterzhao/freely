#!/usr/bin/env python3
"""Contract tests for raw-20261208T161439Z: dev-mode install_state."""
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[5]
F = ROOT / "docs/system/workspace/scripts/runtime/freely"


class DoctorInstallStateTests(unittest.TestCase):
    def test_AT001_dev_mode_exempt(self):
        text = F.read_text(encoding="utf-8")
        idx = text.index("Installed-state identity (#4194)")
        block = text[idx:idx+1300]
        self.assertIn("not_applicable (source checkout)", block)
        self.assertIn('git -C "$ROOT_DIR" rev-parse --git-dir', block)

    def test_AT002_installed_mode_still_reports_mismatch(self):
        text = F.read_text(encoding="utf-8")
        idx = text.index("Installed-state identity (#4194)")
        block = text[idx:idx+1400]
        self.assertIn("install_state: MISMATCH", block)
        self.assertIn("freely-package --version auto --activate", block)


if __name__ == "__main__":
    unittest.main(verbosity=2)
