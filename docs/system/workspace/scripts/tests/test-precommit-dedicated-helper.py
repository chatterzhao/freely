#!/usr/bin/env python3
"""Contract: pre-commit dedicated worktree helper is defined and guarded merge stays intact (raw-20261210T080507Z)."""
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[5]
COMMON = ROOT / "docs/system/workspace/scripts/worktree/worktree-common.sh"
PRECOMMIT = ROOT / "docs/system/workspace/hooks/pre-commit.sh"


class TestPrecommitDedicatedHelper(unittest.TestCase):
    def test_dedicated_helper_defined_and_excludes_primary(self):
        src = COMMON.read_text(encoding="utf-8")
        self.assertIn("freely_wt_existing_dedicated_for_branch()", src)
        out = subprocess.run(
            ["bash", "-c", f'source "{COMMON}" >/dev/null 2>&1; '
             'v="$(freely_wt_existing_dedicated_for_branch develop)"; printf "%s" "$v"'],
            capture_output=True, text=True, cwd=str(ROOT),
        )
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertEqual(out.stdout.strip(), "", f"primary worktree must be excluded, got {out.stdout!r}")

    def test_guarded_merge_path_intact(self):
        src = PRECOMMIT.read_text(encoding="utf-8")
        self.assertIn("FREELY_GUARDED_MERGE_COMPLETION", src)
        self.assertIn("require_valid_guarded_completion_state", src)
        self.assertIn("MERGE_HEAD", src)
        self.assertIn("freely_wt_existing_dedicated_for_branch", src)


if __name__ == "__main__":
    unittest.main()
