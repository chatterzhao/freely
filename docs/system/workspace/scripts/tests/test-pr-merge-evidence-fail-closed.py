#!/usr/bin/env python3
"""Regression: pr-merge must block on stale test evidence, not swallow it."""
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[5]
SRC = ROOT / "docs/system/workspace/scripts/worktree/pr-merge-guarded"
WT_CLOSE = ROOT / "docs/system/workspace/scripts/worktree/wt-close"


class EvidenceFailClosedTests(unittest.TestCase):
    def setUp(self):
        self.src = SRC.read_text(encoding="utf-8")
        self.wtc = WT_CLOSE.read_text(encoding="utf-8")

    def test_no_or_true_on_attestation(self):
        self.assertNotIn('_attest_test_evidence_equivalent "$_test_wt" || true',
                         self.src, "evidence failure is still swallowed")

    def test_attestation_failure_aborts_merge(self):
        self.assertIn("aborting merge: test evidence stale", self.src)

    def test_wt_close_usage_matches_postmerge_check(self):
        self.assertNotIn("passed pretests, completed phase_state", self.wtc)
        self.assertIn("post-merge", self.wtc)


if __name__ == "__main__": unittest.main()
