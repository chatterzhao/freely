#!/usr/bin/env python3
"""Contract tests for raw-20261201T084708Z: sync-tooling variable safety."""
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[5]
F = ROOT / "docs/system/workspace/scripts/runtime/freely"


class SyncToolingWinTests(unittest.TestCase):
    def test_AT001_no_unbound_project_root_in_sync_block(self):
        text = F.read_text(encoding="utf-8")
        i = text.index("sync_project_tooling_from_source()")
        j = text.index("\ncmd_", i)
        block = text[i:j]
        self.assertNotIn("'${PROJECT_ROOT}'", block)
        self.assertIn("${PROJECT_ROOT:-$source_project}", block)


if __name__ == "__main__":
    unittest.main(verbosity=2)
