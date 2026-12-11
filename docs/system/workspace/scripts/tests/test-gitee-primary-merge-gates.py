#!/usr/bin/env python3
"""Regression: guarded merge/closeout must be platform-role neutral.

raw-20261211T142309Z: under FREELY_PRIMARY_PLATFORM=gitee with github as
intake-only, pr-merge-guarded and raw_closeout_gate hardcoded github as the
authoritative code remote / PR source, blocking every governed merge.
"""
import importlib.util
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[5]
MERGE = ROOT / "docs/system/workspace/scripts/worktree/pr-merge-guarded"
GATE = ROOT / "docs/system/workspace/scripts/lifecycle/raw_closeout_gate.py"

spec = importlib.util.spec_from_file_location("raw_closeout_gate", GATE)
gate = importlib.util.module_from_spec(spec)
spec.loader.exec_module(gate)


def _git(cwd, *args):
    return subprocess.run(
        ["git", "-c", "user.email=t@t", "-c", "user.name=t", *args],
        cwd=cwd, capture_output=True, text=True,
    )


class GiteePrimaryMergeGateTests(unittest.TestCase):
    def test_sync_check_uses_primary_remote_not_hardcoded_github(self):
        text = MERGE.read_text(encoding="utf-8")
        start = text.index("Local↔Remote sync check")
        block = text[start:start + 1600]
        self.assertIn("$_PM_PRIMARY_REMOTE", block,
                      "sync check must resolve the primary code remote")
        self.assertNotIn('git fetch github "$source_branch"', block,
                         "sync check must not hardcode the intake remote")
        self.assertNotIn('refs/remotes/github/$source_branch', block,
                         "sync check must not read the intake tracking ref")

    def test_closeout_pr_check_delegates_to_platform_adapter(self):
        text = GATE.read_text(encoding="utf-8")
        start = text.index("def _platform_pr_open")
        end = text.index("def _replicas_declared_closed")
        block = text[start:end]
        self.assertIn("pr_open_check", block,
                      "closeout gate must use the platform-neutral PR check")
        self.assertNotIn('"gh", "pr", "list"', block,
                         "closeout gate must not hardcode gh/github PR lookup")

    def test_open_pr_to_develop_accepts_gitee_open_pr(self):
        """Behavioural: a platform-neutral 'found' result must pass the gate."""
        orig = getattr(gate, "_platform_pr_open", None)
        gate._platform_pr_open = lambda branch, root=None: True
        td = tempfile.TemporaryDirectory(prefix="freely-prcheck-")
        try:
            root = Path(td.name)
            _git(root, "init", "-q")
            _git(root, "checkout", "-q", "-b", "fix/raw-20261211T142309Z-test")
            _git(root, "commit", "-q", "--allow-empty", "-m", "init")
            self.assertIs(gate._open_pr_to_develop(root), True)
        finally:
            if orig is None:
                del gate._platform_pr_open
            else:
                gate._platform_pr_open = orig
            td.cleanup()


if __name__ == "__main__":
    unittest.main()
