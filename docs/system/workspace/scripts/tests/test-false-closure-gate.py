#!/usr/bin/env python3
"""Regression: promote-finalize must not close a raw whose I-* owner is missing."""
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[5]
FINALIZE = ROOT / "bin/issue-sync.d/cmd-promote-finalize.sh"
EFFECTS = ROOT / "docs/system/workspace/scripts/lifecycle/raw_lifecycle_effects.py"


class FalseClosureTests(unittest.TestCase):
    def test_finalize_uses_primary_child(self):
        """promote-finalize must resolve and verify the I-* via _primary_child."""
        src = FINALIZE.read_text(encoding="utf-8")
        self.assertIn("_primary_child", src, "finalize must verify I-* existence")
        self.assertIn("_assert_promoted_child_exists", src, "finalize must call the gate")
        self.assertIn("does not exist", src, "must reject missing owner")

    def test_primary_child_is_reused(self):
        """The canonical existence check comes from raw_lifecycle_effects."""
        src = EFFECTS.read_text(encoding="utf-8")
        self.assertIn("def _primary_child", src)
        self.assertIn("no promoted child has a canonical issue file", src)

    def test_rejection_is_before_close(self):
        src = FINALIZE.read_text(encoding="utf-8")
        verify_at = src.index("_primary_child")
        close_at = src.index("cmd_close", verify_at)
        self.assertLess(verify_at, close_at)


if __name__ == "__main__": unittest.main()
