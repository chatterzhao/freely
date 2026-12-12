#!/usr/bin/env python3
"""Regression tests for platform-neutral PR gate (raw-20261210T125009Z).

RED before fix: platform-adapter has no pr_open_check and pr-merge-guarded only
calls `gh pr list`. GREEN after fix: a Gitee OPEN PR satisfies the gate and gh
remains a fallback.
"""
from __future__ import annotations

import importlib.util
import sys
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[5]
ADAPTER_PATH = REPO_ROOT / "docs/system/workspace/scripts/sync/platform-adapter.py"
MERGE_GUARD_PATH = REPO_ROOT / "docs/system/workspace/scripts/worktree/pr-merge-guarded"
BRANCH = "fix/raw-20261210T125009Z-gitee-pr-gate"


def _load_adapter():
    sys.path.insert(0, str(ADAPTER_PATH.parent))
    spec = importlib.util.spec_from_file_location("platform_adapter_under_test", ADAPTER_PATH)
    module = importlib.util.module_from_spec(spec)
    sys.modules["platform_adapter_under_test"] = module
    spec.loader.exec_module(module)
    return module


class PrMergeGiteeGateTest(unittest.TestCase):
    def test_01_gitee_open_pr_satisfies_check(self) -> None:
        """AT-001: injected Gitee OPEN PR is found; read errors are not 'no PR'."""
        adapter = _load_adapter()
        lister = lambda platform: [
            {"platform": "gitee", "number": "326", "head_ref": BRANCH,
             "state": "open", "url": "https://gitee.com/zhaoquan/freely/pulls/326"}
        ]
        result = adapter.pr_open_check(BRANCH, platforms=["gitee"], lister=lister)
        self.assertTrue(result["found"], result)
        self.assertEqual(result["matches"][0]["platform"], "gitee", result)
        self.assertEqual(result["matches"][0]["number"], "326", result)
        self.assertFalse(result["error"], result)

        def broken(_platform):
            raise RuntimeError("gitee read failed")

        degraded = adapter.pr_open_check(BRANCH, platforms=["gitee"], lister=broken)
        self.assertFalse(degraded["found"], degraded)
        self.assertIn("gitee", degraded["error"], degraded)

    def test_02_merge_guard_uses_adapter_without_direct_cli(self) -> None:
        """AT-002: merge gate queries the adapter and has no direct PR CLI read.

        raw-20261212T045433Z §C: the GitHub-only CLI fallback was removed. It
        was not a harmless extra: on a gitee-primary project it could satisfy
        the PR gate from the intake platform, and the AT-C04 acceptance scan
        requires zero direct platform PR reads in this file.
        """
        text = MERGE_GUARD_PATH.read_text(encoding="utf-8")
        self.assertIn("pr-open-check", text)
        self.assertNotIn("gh pr list", text)


if __name__ == "__main__":
    unittest.main(verbosity=2)
