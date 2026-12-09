#!/usr/bin/env python3
"""Doc contract: CONSTITUTION AI execution mode aligns with ACP truth (raw-20261209T032431Z)."""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[5]
CONST = ROOT / "docs/CONSTITUTION.md"
LAWS = ROOT / "docs/LAWS.md"
CAND = ROOT / "docs/B1-docs/raw-20261209T032431Z/candidates.md"


def section(text: str, heading: str) -> str:
    m = re.search(rf"^## {re.escape(heading)}\s*$(.*?)(?=^## |\Z)", text, re.M | re.S)
    return m.group(1) if m else ""


class TestConstitutionAcpAlignment(unittest.TestCase):
    def test_section7_has_no_legacy_wording(self):
        s7 = section(CONST.read_text(encoding="utf-8"), "7. AI 执行模式")
        self.assertTrue(s7)
        self.assertNotIn("tool:model:mode", s7)
        for tool in ("codex", "kiro-cli", "iflow"):
            self.assertNotIn(tool, s7)

    def test_section7_uses_acp_vocabulary(self):
        s7 = section(CONST.read_text(encoding="utf-8"), "7. AI 执行模式")
        for token in ("ACP", "AGENT_AI_TOOL", "AI_MODE", "task_mode"):
            self.assertIn(token, s7)

    def test_laws_section7_aligned(self):
        s7 = section(LAWS.read_text(encoding="utf-8"), "7. AI 执行模式")
        self.assertNotIn("tool:model:mode", s7)
        self.assertIn("AGENT_AI_TOOL", s7)

    def test_b1_decision_record_present(self):
        cand = CAND.read_text(encoding="utf-8")
        self.assertIn("status: promoted", cand)
        self.assertIn("C-20261209T032431Z-A", cand)


if __name__ == "__main__":
    unittest.main()
