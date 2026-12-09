#!/usr/bin/env python3
"""Doc contract: availability-manager uses ACP truth (raw-20261209T035444Z)."""
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[5]
SKILL = ROOT / "docs/system/workspace/skills/freely-ai-cli-availability-manager/SKILL.md"

class TestAvailabilityManagerAcp(unittest.TestCase):
    def test_no_legacy_cli_switch_wording(self):
        t = SKILL.read_text(encoding="utf-8")
        for token in ("IFLOW_apiKey", "iflow -c", "iflow -r", "codex fork", "resume --last", "tool: codex/iflow/kiro"):
            self.assertNotIn(token, t, token)

    def test_acp_truth_vocabulary_present(self):
        t = SKILL.read_text(encoding="utf-8")
        for token in ("ACP", "AGENT_AI_TOOL", "slot-first", "AI_FALLBACK_TOOLS"):
            self.assertIn(token, t, token)

if __name__ == "__main__":
    unittest.main()
