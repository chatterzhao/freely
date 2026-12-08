#!/usr/bin/env python3
"""Regression: guarded PR commands sync local develop and close PR only after push."""
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[5]
CREATE = ROOT / "docs/system/workspace/scripts/worktree/pr-create-guarded"
MERGE = ROOT / "docs/system/workspace/scripts/worktree/pr-merge-guarded"


class DevelopFfTests(unittest.TestCase):
    def setUp(self):
        self.create = CREATE.read_text(encoding="utf-8")
        self.merge = MERGE.read_text(encoding="utf-8")

    def test_pr_create_syncs_local_develop_before_gate(self):
        # governance gate uses `--range develop..HEAD`; local develop must be
        # fast-forwarded to origin/develop first.
        self.assertIn('update-ref "refs/heads/$base"', self.create)
        self.assertIn("fetch origin \"$base\"", self.create)
        gate_at = self.create.index("governance-merge-gate")
        sync_at = self.create.index('update-ref "refs/heads/$base"')
        self.assertLess(sync_at, gate_at)

    def test_pr_merge_ffs_local_develop_after_fetch(self):
        fetch_at = self.merge.index('fetch origin "$target"')
        ff_at = self.merge.index('update-ref "refs/heads/$target"')
        self.assertLess(fetch_at, ff_at)
        # fast-forward only: ancestor check must precede the update
        ancestor_at = self.merge.index("merge-base --is-ancestor")
        self.assertLess(ancestor_at, ff_at)

    def test_pr_closed_only_after_push_success(self):
        # The close-pr call must be inside the push-success branch, not before.
        close_at = self.merge.index("close-pr github")
        push_ok_at = self.merge.index("all remotes synced")
        self.assertGreater(close_at, push_ok_at, "PR must not close before develop push succeeds")

    def test_no_bare_freely_calls(self):
        # usage text may show `freely develop-push status` as a hint, but the
        # actual invocation must use the absolute wrapper path.
        self.assertNotIn('    freely develop-push attempt', self.merge)
        self.assertIn('"$PROJECT_ROOT/bin/freely" develop-push attempt', self.merge)


if __name__ == "__main__": unittest.main()
