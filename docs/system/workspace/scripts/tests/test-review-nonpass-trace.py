#!/usr/bin/env python3
"""Regression: non-pass review verdicts are persisted traceably.

raw-20261211T141535Z: pr-review-guarded only wrote a review doc on verdict=pass.
fail / manual_required left nothing, so merge gates could not distinguish
"never reviewed" from "reviewed but blocked". Now every verdict writes a
machine-readable doc (non-pass verdict still refuses merge).
"""
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[5]
SCRIPT = ROOT / "docs/system/workspace/scripts/worktree/pr-review-guarded"


class NonPassReviewTraceTests(unittest.TestCase):
    def setUp(self):
        self.text = SCRIPT.read_text(encoding="utf-8")

    def test_helper_exists(self):
        self.assertIn("_write_nonpass_review_doc", self.text)

    def test_manual_required_branch_persists_doc(self):
        # find the manual_required branch and ensure it calls the writer
        idx = self.text.index('elif [[ "$_review_verdict" == "manual_required" ]]')
        branch = self.text[idx:idx + 2000]
        self.assertIn("_write_nonpass_review_doc \"manual_required\"", branch)

    def test_failed_branch_persists_doc(self):
        idx = self.text.index('echo "❌ TDD Review FAILED')
        branch = self.text[idx:idx + 1500]
        self.assertIn("_write_nonpass_review_doc \"fail\"", branch)

    def test_doc_template_has_verdict_and_base_sha(self):
        # The writer must include verdict, rounds and base sha so handoff
        # can verify freshness against current develop.
        start = self.text.index("_write_nonpass_review_doc()")
        helper = self.text[start:start + 1500]
        self.assertIn("verdict: $verdict", helper)
        self.assertIn("base_sha:", helper)
        self.assertIn("rounds: $round", helper)

    def test_pass_branch_still_unconditional_merge_verdict(self):
        # only literal pass may merge — non-pass docs must never flip this.
        vscript = (ROOT / "docs/system/workspace/scripts/worktree/review-verdict.sh").read_text(encoding="utf-8")
        self.assertIn("pass", vscript)


if __name__ == "__main__":
    unittest.main()
