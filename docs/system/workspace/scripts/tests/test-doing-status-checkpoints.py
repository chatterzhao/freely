#!/usr/bin/env python3
"""Regression: checkpoints use read-only decision, never claim-doing as a query."""
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[5]
WTC = ROOT / "docs/system/workspace/scripts/worktree/wt-create"
WTCLOSE = ROOT / "docs/system/workspace/scripts/worktree/wt-close"
RUNTIME = ROOT / "docs/system/workspace/scripts/runtime/freely"
PA = ROOT / "docs/system/workspace/scripts/sync/platform-adapter.py"


class CheckpointTests(unittest.TestCase):
    def test_wt_create_uses_decision_not_claim_as_query(self):
        src = WTC.read_text(encoding="utf-8")
        self.assertIn("wt-claim-decision", src)
        # The claim-check block must not call claim-doing directly any more.
        self.assertNotIn('claim-doing "$raw_key" 2>&1', src)

    def test_wt_close_clears_local_ownership(self):
        src = WTCLOSE.read_text(encoding="utf-8")
        self.assertIn("abandon_local_ownership", src)

    def test_runtime_exposes_doing_commands(self):
        src = RUNTIME.read_text(encoding="utf-8")
        for cmd in ("doing-status", "doing-handoff", "doing-abandon"):
            self.assertIn(cmd, src)

    def test_claim_reuses_status(self):
        src = PA.read_text(encoding="utf-8")
        self.assertIn("status = doing_status(raw_key)", src)
        self.assertIn("def doing_status(", src)
        self.assertIn("def wt_claim_decision(", src)


if __name__ == "__main__": unittest.main()
