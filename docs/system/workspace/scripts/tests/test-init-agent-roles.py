#!/usr/bin/env python3
"""Contract tests for raw-20261208T154228Z: agent-roles sync."""
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[5]
F = ROOT / "docs/system/workspace/scripts/runtime/freely"


class AgentRolesSyncTests(unittest.TestCase):
    def test_AT001_sync_includes_agent_roles(self):
        text = F.read_text(encoding="utf-8")
        idx = text.index("sync_project_tooling_from_source()")
        block = text[idx:idx+2500]
        self.assertIn("agent-roles.toml", block)
        self.assertIn("mkdir -p", block)

    def test_AT002_source_exists(self):
        self.assertTrue((ROOT / "docs/system/workspace/agents/agent-roles.toml").is_file())


if __name__ == "__main__":
    unittest.main(verbosity=2)
