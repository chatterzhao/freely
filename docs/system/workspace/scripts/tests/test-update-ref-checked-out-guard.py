#!/usr/bin/env python3
"""Static contract: update-ref must be gated by primary-worktree checkout (raw-20261209T113234Z).

Set FREELY_TRUTH_DIR to a directory holding baseline copies of the three
scripts to run the same checks against pre-fix sources (RED evidence).
"""
import os
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[5]
SCRIPT_DIR = Path(os.environ.get("FREELY_TRUTH_DIR") or (ROOT / "docs/system/workspace/scripts/worktree"))
SITES = ["pr-create-guarded", "wt-close", "pr-merge-guarded"]


def source(name: str) -> str:
    return (SCRIPT_DIR / name).read_text(encoding="utf-8")


class TestUpdateRefCheckedOutGuard(unittest.TestCase):
    def test_all_sites_use_primary_checkout_guard(self):
        for name in SITES:
            t = source(name)
            self.assertIn("_checked_out", t, name)
            self.assertIn('_primary_wt="$(git worktree list', t, name)
            self.assertIn('git -C "$_primary_wt" merge --ff-only', t, name)

    def test_update_ref_retained_for_non_checked_out(self):
        for name in SITES:
            t = source(name)
            self.assertIn("git update-ref", t, name)


if __name__ == "__main__":
    unittest.main()
