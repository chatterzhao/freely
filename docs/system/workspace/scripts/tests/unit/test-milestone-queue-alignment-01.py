#!/usr/bin/env python3
"""Unit tests for milestone queue alignment (raw-20261210T050048Z).

AT-001 function-level coverage: frontmatter phase truth and the effective
queue model shared by governance-check / governance-merge-gate / CLI.
"""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[6]
MODULE = ROOT / "docs/system/workspace/scripts/quality/milestone_queue_alignment.py"
sys.path.insert(0, str(MODULE.parent))
import milestone_queue_alignment as mqa  # noqa: E402


class TestPhaseTruth(unittest.TestCase):
    def test_frontmatter_phase_wins(self):
        text = (
            "---\nphase_state: completed\n---\n\n"
            "# I\n\n- phase_state: in_dev\n"
        )
        self.assertEqual(mqa.read_phase(text), "completed")

    def test_body_phase_fallback(self):
        text = "# I\n\n## 状态\n\n- phase_state: in_dev\n"
        self.assertEqual(mqa.read_phase(text), "in_dev")


class TestEffectiveQueueModel(unittest.TestCase):
    def test_committed_status_completed_is_completion_index(self):
        text = (
            "## M-X\n- status: active\n### committed_issues\n"
            "1. `I-X`\n- status: completed\n"
            "- issue_path: docs/B2-docs/e/s/raw-X/issues/I-X.md\n"
            "### completed_issues\n"
            "1. `I-X`\n- status: completed\n"
            "- issue_path: docs/B2-docs/e/s/raw-X/issues/I-X.md\n"
        )
        entries = mqa.parse_milestones(text)
        path = "docs/B2-docs/e/s/raw-X/issues/I-X.md"
        self.assertEqual(len(entries[path]), 2)
        self.assertTrue(all(e.get("status") == "completed" for e in entries[path]))

    def test_active_committed_has_no_completed_status(self):
        text = (
            "## M-Y\n- status: active\n### committed_issues\n"
            "1. `I-Y`\n- status: in_dev\n"
            "- issue_path: docs/B2-docs/e/s/raw-Y/issues/I-Y.md\n"
        )
        entries = mqa.parse_milestones(text)
        path = "docs/B2-docs/e/s/raw-Y/issues/I-Y.md"
        self.assertEqual(entries[path][0]["queue"], "committed_issues")
        self.assertNotEqual(entries[path][0].get("status"), "completed")


if __name__ == "__main__":
    unittest.main()
