#!/usr/bin/env python3
"""Slot base_tool resolved from registered tools/aliases (raw-20261209T080757Z)."""
import importlib.util
import os
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[5]
RUNTIME = Path(os.environ.get("FREELY_RUNTIME_DIR") or (ROOT / "docs/system/workspace/scripts/runtime"))
sys.path.insert(0, str(RUNTIME))
spec = importlib.util.spec_from_file_location("sbt", RUNTIME / "slot_base_tool.py")
sbt = importlib.util.module_from_spec(spec)
spec.loader.exec_module(sbt)


class TestSlotBaseTool(unittest.TestCase):
    def setUp(self):
        self.registry = {
            "claude": {"aliases": ["cc", "kiro-cli", "iflow"]},
            "codex": {}, "opencode": {}, "cline": {},
            "qoder-cli": {}, "qoder2": {}, "my_tool": {},
        }

    def test_registered_tool_prefix_resolution(self):
        cases = {
            "qoder-cli-account-x": "qoder-cli",
            "qoder2-apikey-x": "qoder2",
            "my_tool-account-x": "my_tool",
            "cc-apikey-x": "cc",
        }
        for slot, expected in cases.items():
            self.assertEqual(sbt.resolve_base_tool(slot, self.registry), expected, slot)

    def test_builtin_tool_parsing_unchanged(self):
        for tool in ("claude", "codex", "opencode", "cline"):
            self.assertEqual(sbt.resolve_base_tool(f"{tool}-apikey-x", self.registry), tool)


if __name__ == "__main__":
    unittest.main()
