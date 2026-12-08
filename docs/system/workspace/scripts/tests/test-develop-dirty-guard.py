#!/usr/bin/env python3
"""Regression: develop dirty guard, atomic issue-sync commit, wrapper guidance."""
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[5]
MERGE = ROOT / "docs/system/workspace/scripts/worktree/pr-merge-guarded"


class DevelopDirtyGuardTests(unittest.TestCase):
    def setUp(self):
        self.src = MERGE.read_text(encoding="utf-8")

    def test_develop_clean_guard_before_any_write(self):
        """A develop clean check must run before issue-sync writes/commits."""
        self.assertIn("_assert_develop_clean", self.src)
        guard_at = self.src.index("_assert_develop_clean() {")
        # first call must precede the issue-sync stage
        calls = [i for i in range(len(self.src)) if self.src.startswith("_assert_develop_clean", i)]
        self.assertGreater(len(calls), 1, "guard must be defined and called")
        first_call = next(i for i in calls if i > guard_at)
        sync_at = self.src.index("_sync_issues_changed_in_merge", first_call)
        self.assertLess(first_call, sync_at)

    def test_issue_sync_commit_is_atomic(self):
        """No `|| true` on the issue-sync add/commit; failures must rollback."""
        self.assertIn("_atomic_issue_sync_commit", self.src)
        start = self.src.index("_atomic_issue_sync_commit() {")
        seg = self.src[start:start + 1200]
        # The add/commit main commands must not swallow failure; only the
        # rollback `git reset ... || true` is allowed (defensive cleanup).
        self.assertNotIn('git add -- "${files[@]}" 2>/dev/null || true', seg)
        self.assertNotIn('git commit -m "chore: issue-sync before merge" 2>/dev/null || true', seg)
        self.assertIn("reset --quiet HEAD", seg)
        self.assertIn("git -C", seg)

    def test_error_guidance_uses_wrappers(self):
        """Dirty/merge error text must name freely wrapper commands, not raw git."""
        # at least one guidance block maps develop-dirty to freely commands
        self.assertIn("freely wt-close", self.src)
        self.assertIn("freely develop-push", self.src)
        # the old raw-git guidance block must be gone
        self.assertNotIn('git add <files> && git commit -m "review', self.src)
        self.assertNotIn("echo <pattern> >> .gitignore", self.src)


if __name__ == "__main__": unittest.main()
