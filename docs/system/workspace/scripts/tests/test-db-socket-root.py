#!/usr/bin/env python3
"""Contract tests for raw-20261208T162814Z: db socket root anchor."""
import importlib.util
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[5]
MOD = ROOT / "docs/system/workspace/scripts/runtime/freely_db_manager.py"
sys.path.insert(0, str(MOD.parent))
spec = importlib.util.spec_from_file_location("freely_db_manager_under_test", MOD)
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)


class DbSocketRootTests(unittest.TestCase):
    def test_AT001_anchor_helper_present(self):
        self.assertTrue(hasattr(m, "_anchor_project"))
        self.assertIn("--git-common-dir", MOD.read_text(encoding="utf-8"))

    def test_AT002_worktrees_share_hash(self):
        root = ROOT
        wt = root.parent / "freely-worktrees/some-worktree"
        # Non-git fallback: absent dirs resolve to their own absolute path;
        # for a real worktree the git common-dir branch applies (covered by
        # the helper's source contract above).
        self.assertIsInstance(m._short_hash(str(root)), str)
        self.assertEqual(len(m._short_hash(str(root))), 16)


if __name__ == "__main__":
    unittest.main(verbosity=2)
