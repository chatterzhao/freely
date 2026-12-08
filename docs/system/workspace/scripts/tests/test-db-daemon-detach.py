#!/usr/bin/env python3
"""Contract tests for raw-20261208T162158Z: db daemon session detach."""
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[5]
F = ROOT / "docs/system/workspace/scripts/runtime/freely"


class DbDaemonDetachTests(unittest.TestCase):
    def test_AT001_setsid_launch(self):
        text = F.read_text(encoding="utf-8")
        self.assertGreaterEqual(text.count("setsid python3 \"$daemon_py\" start"), 2)
        self.assertIn("command -v setsid", text)

    def test_AT002_fallback_present(self):
        text = F.read_text(encoding="utf-8")
        idx = text.index("raw-20261208T162158Z")
        block = text[idx:idx+900]
        self.assertIn("else", block)
        self.assertIn("python3 \"$daemon_py\" start", block)


if __name__ == "__main__":
    unittest.main(verbosity=2)
