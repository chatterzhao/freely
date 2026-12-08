#!/usr/bin/env python3
"""Regression: develop ref sync must not fake-dirty the primary worktree.

raw-20261208T145938Z: pr-create Step 1b used bare `git update-ref` on the
shared develop ref while fix worktrees ran it, so the checked-out develop
worktree went stale/dirty. Hook boundaries also lacked conflict-marker
detection, and pr-merge had no duplicate-merge guard.
"""
import os
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[5]
PR_CREATE = ROOT / "docs/system/workspace/scripts/worktree/pr-create-guarded"
PR_MERGE = ROOT / "docs/system/workspace/scripts/worktree/pr-merge-guarded"
GUARD = ROOT / "docs/system/workspace/hooks/conflict-marker-guard.sh"


def _step1b_source() -> str:
    text = PR_CREATE.read_text(encoding="utf-8")
    start = text.index("Step 1b")
    end = text.find("Step 2", start)
    return text[start:end if end > start else start + 3000]


class DevelopSyncIdempotencyTests(unittest.TestCase):
    def test_pr_create_step1b_uses_ff_only_for_checked_out_base(self):
        step = _step1b_source()
        self.assertIn("merge --ff-only", step,
                      "Step 1b must use ff-only merge for checked-out develop")
        self.assertIn("diff --quiet", step,
                      "Step 1b must require a clean worktree before ref sync")
        self.assertIn("abbrev-ref HEAD", step,
                      "Step 1b must detect the checked-out branch")

    def test_conflict_marker_guard_fails_closed(self):
        self.assertTrue(GUARD.is_file(),
                        "conflict-marker guard truth script must exist")
        with tempfile.TemporaryDirectory(prefix="freely-cmg-") as td:
            marker = Path(td) / "bad.txt"
            marker.write_text("good\n<<<<<<< HEAD\nconflict\n>>>>>>> x\n",
                              encoding="utf-8")
            clean = Path(td) / "good.txt"
            clean.write_text("good\nno markers here\n", encoding="utf-8")
            env = dict(os.environ)
            bad = subprocess.run(["bash", str(GUARD), str(marker)],
                                 capture_output=True, text=True, env=env)
            self.assertEqual(bad.returncode, 1,
                             "conflict markers must fail closed (rc=1)")
            ok = subprocess.run(["bash", str(GUARD), str(clean)],
                                capture_output=True, text=True, env=env)
            self.assertEqual(ok.returncode, 0,
                             "clean file must pass the guard")

    def test_pr_merge_has_duplicate_merge_guard(self):
        text = PR_MERGE.read_text(encoding="utf-8")
        self.assertIn("duplicate", text.lower(),
                      "pr-merge must detect duplicate merge of the same raw")
        self.assertIn("is-ancestor", text,
                      "duplicate guard must inspect develop history")


if __name__ == "__main__":
    unittest.main(verbosity=2)
