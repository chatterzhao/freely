#!/usr/bin/env python3
"""Contract tests for raw-20261208T153138Z: doctor UX."""
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[5]
F = ROOT / "docs/system/workspace/scripts/runtime/freely"


class DoctorUxTests(unittest.TestCase):
    def test_AT001_init_and_doctor_support_help(self):
        text = F.read_text(encoding="utf-8")
        for cmd in ("cmd_init()", "cmd_doctor()"):
            idx = text.index(cmd)
            block = text[idx:idx+400]
            self.assertIn("--help|-h", block, cmd)

    def test_AT002_actionable_error(self):
        text = F.read_text(encoding="utf-8")
        self.assertIn("下一步：在", text)
        self.assertIn("agent-table.toml 配置", text)


if __name__ == "__main__":
    unittest.main(verbosity=2)
