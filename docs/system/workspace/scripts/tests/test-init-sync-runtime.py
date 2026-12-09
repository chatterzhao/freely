#!/usr/bin/env python3
"""Contract tests for raw-20261208T160811Z: init runtime tool sync."""
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[5]
F = ROOT / "docs/system/workspace/scripts/runtime/freely"


class InitRuntimeSyncTests(unittest.TestCase):
    def test_AT001_syncs_required_dirs(self):
        text = F.read_text(encoding="utf-8")
        idx = text.index("sync_project_tooling_from_source()")
        block = text[idx:idx+3200]
        self.assertIn("bin docs/system/workspace/scripts docs/system/workspace/agents", block)
        self.assertIn('cp -R "$_tool_src" "$_tool_dst"', block)

    def test_AT002_selfhost_skipped(self):
        text = F.read_text(encoding="utf-8")
        idx = text.index("raw-20261208T160811Z")
        block = text[idx:idx+1100]
        self.assertIn('[[ "$_src_root" != "$_dst_root" ]]', block)


if __name__ == "__main__":
    unittest.main(verbosity=2)
