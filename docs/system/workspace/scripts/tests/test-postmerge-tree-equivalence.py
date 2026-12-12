#!/usr/bin/env python3
"""AT-001/002: tree-equivalence fallback for post-merge branch cleanup.

raw-20261211T071653Z: a parallel/cross-device flow can leave a `fix/*` branch
whose only extra commits are merges of develop. Their tree equals develop's,
but `git cherry` never reports merge commits as patch-equivalent, so
`postmerge_commit_guard.classify()` called them NOT-EQUIV and wt-close refused a
zero-loss `--discard-unmerged` forever.

RED baseline: tree_equivalent absent; merge commits always NOT-EQUIV;
allow_discard=False even though `git diff develop..branch` is empty.
"""
from __future__ import annotations

import importlib.util
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[5]
GUARD = ROOT / "docs/system/workspace/scripts/worktree/postmerge_commit_guard.py"
spec = importlib.util.spec_from_file_location("postmerge_guard_under_test", GUARD)
guard = importlib.util.module_from_spec(spec)
spec.loader.exec_module(guard)

RAW_KEY = "20261211T071653Z"
BRANCH = f"fix/raw-{RAW_KEY}-tree-equivalence"


def git(root: Path, *args: str) -> str:
    proc = subprocess.run(["git", "-C", str(root), *args],
                          capture_output=True, text=True)
    if proc.returncode != 0:
        raise AssertionError(f"git {args} failed: {proc.stderr}")
    return proc.stdout.strip()


class PostmergeTreeEquivalenceTest(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory(prefix="freely-tree-equiv-")
        self.root = Path(self._tmp.name)
        git(self.root, "init", "-q", "-b", "develop")
        git(self.root, "config", "user.email", "test@example.invalid")
        git(self.root, "config", "user.name", "Test")
        (self.root / "README.md").write_text("base\n", encoding="utf-8")
        git(self.root, "add", "README.md")
        git(self.root, "commit", "-qm", "base")
        # A raw-key merge in develop whose second parent is the branch tip.
        git(self.root, "checkout", "-qb", f"impl-{RAW_KEY}")
        (self.root / "impl.txt").write_text("impl\n", encoding="utf-8")
        git(self.root, "add", "impl.txt")
        git(self.root, "commit", "-qm", f"impl {RAW_KEY}")
        git(self.root, "checkout", "-q", "develop")
        git(self.root, "merge", "-q", "--no-ff", f"impl-{RAW_KEY}",
            "-m", f"Merge branch 'fix/raw-{RAW_KEY}-x' into develop")

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def test_01_tree_identical_merge_is_discardable(self) -> None:
        """AT-001: identical tree => merge commits equivalent => allow discard."""
        # Branch from the raw implementation (before develop's merge) so the
        # back-merge creates a real merge commit, as in the cross-device case.
        git(self.root, "checkout", "-qb", BRANCH, f"impl-{RAW_KEY}")
        git(self.root, "merge", "-q", "--no-ff", "develop", "-m", "merge develop back")
        self.assertEqual(git(self.root, "diff", "develop.." + BRANCH), "")
        self.assertEqual(git(self.root, "rev-list", "--count", f"develop..{BRANCH}"), "1")
        result = guard.classify(str(self.root), BRANCH, "develop")
        self.assertTrue(result["has_merge"], result)
        self.assertTrue(result["tree_equivalent"], result)
        self.assertTrue(result["all_equivalent"], result)
        self.assertTrue(result["allow_discard"], result)
        self.assertTrue(any(c["is_merge"] and c["equivalent_in_develop"]
                            for c in result["commits"]), result)
        self.assertEqual(result["target_tree"], result["branch_tree"])

    def test_02_unique_content_is_not_discardable(self) -> None:
        """AT-002: a real tree difference still blocks discard."""
        git(self.root, "checkout", "-qb", BRANCH, "develop")
        (self.root / "unique.txt").write_text("keep me\n", encoding="utf-8")
        git(self.root, "add", "unique.txt")
        git(self.root, "commit", "-qm", "unique work")
        result = guard.classify(str(self.root), BRANCH, "develop")
        self.assertFalse(result["tree_equivalent"], result)
        self.assertFalse(result["allow_discard"], result)
        self.assertFalse(all(c["equivalent_in_develop"] for c in result["commits"]))


if __name__ == "__main__":
    unittest.main(verbosity=2)
