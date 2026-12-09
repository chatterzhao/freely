#!/usr/bin/env python3
"""Contract tests for raw-20261208T095516Z: pr-merge ref sync must not
update-ref a checked-out target branch (fake dirty state)."""
import re
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[5]
SCRIPT = ROOT / "docs/system/workspace/scripts/worktree/pr-merge-guarded"


class PrMergeRefSyncTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.text = SCRIPT.read_text(encoding="utf-8", errors="replace")

    def _sync_block(self):
        m = re.search(r"_origin_ref=\"refs/remotes/origin/\$target\"(.*?)validate_merge_direction", self.text, re.S)
        self.assertIsNotNone(m, "ref sync block not found")
        return m.group(1)

    def test_AT001_checked_out_target_uses_ff_only(self):
        block = self._sync_block()
        self.assertIn("merge --ff-only", block, "checked-out target must be synced with merge --ff-only")
        self.assertIn("abbrev-ref", block, "sync must branch on the current branch")

    def test_AT001_no_unconditional_update_ref(self):
        block = self._sync_block()
        self.assertNotIn('git update-ref "refs/heads/$target" "$_origin_head"\n      echo',
                         block, "update-ref must not be unconditional for checked-out target")

    def test_AT002_non_checkout_update_ref_preserved(self):
        block = self._sync_block()
        self.assertIn("update-ref", block, "non-checkout branch sync must be preserved")

    def test_AT002_dirty_guard_preserved(self):
        self.assertIn("_assert_develop_clean", self.text)

    def test_AT001_bash_syntax(self):
        r = subprocess.run(["bash", "-n", str(SCRIPT)], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)


if __name__ == "__main__":
    unittest.main(verbosity=2)
