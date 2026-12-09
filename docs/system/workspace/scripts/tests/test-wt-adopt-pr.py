#!/usr/bin/env python3
"""Contract: wt-adopt-pr adopts a foreign PR without loosening any gate."""
from pathlib import Path
import subprocess
import unittest

ROOT = Path(__file__).resolve().parents[5]
SCRIPT = ROOT / "docs/system/workspace/scripts/worktree/wt-adopt-pr"
FREELY = ROOT / "bin/freely"
SHIM = ROOT / "bin/wt-adopt-pr"


class WtAdoptPrTests(unittest.TestCase):
    def setUp(self):
        self.src = SCRIPT.read_text(encoding="utf-8")

    def test_help_documents_adoption_flow(self):
        out = subprocess.run([str(FREELY), "wt-adopt-pr", "--help"],
                             capture_output=True, text=True)
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertIn("wt-adopt-pr <pr-ref>", out.stdout)
        self.assertIn("--take-over", out.stdout)
        self.assertIn("gitee:", out.stdout)

    def test_dispatch_wired(self):
        self.assertIn('"wt-adopt-pr"', FREELY.read_text(encoding="utf-8"))
        self.assertTrue(SHIM.is_file())

    def test_resolves_pr_ref(self):
        self.assertIn('^(github|gitee):([0-9]+)$', self.src)
        self.assertIn('pulls/([0-9]+)', self.src)
        self.assertIn("--platform github|gitee is required", self.src)

    def test_duplicate_pr_blocks_adoption(self):
        self.assertIn("duplicate", self.src.lower())
        self.assertIn("Close this PR instead of adopting it", self.src)

    def test_honours_doing_claim(self):
        self.assertIn("wt-claim-decision", self.src)
        self.assertIn("--take-over requires --reason", self.src)
        self.assertIn("release-doing", self.src)

    def test_creates_normal_worktree_then_fills_from_pr_branch(self):
        self.assertIn("wt-create --raw-key", self.src)
        self.assertIn("fetch \"$REMOTE\" \"$HEAD_REF\"", self.src)
        self.assertIn("reset --hard FETCH_HEAD", self.src)
        fill_at = self.src.index("reset --hard FETCH_HEAD")
        create_at = self.src.index("wt-create --raw-key")
        self.assertLess(create_at, fill_at, "wt-create must run before branch fill")

    def test_syncs_companion_test_worktree(self):
        self.assertIn("test-pre-merge-", self.src)
        self.assertIn("reset --hard \"$HEAD_SHA\"", self.src)

    def test_remaining_steps_are_standard_guarded_flow(self):
        for cmd in ("pr-create-guarded", "pr-review-guarded",
                    "pr-merge-guarded", "wt-close"):
            self.assertIn(cmd, self.src)

    def test_no_gate_bypass(self):
        for bad in ("--no-verify", "--force", "FREELY_SKIP_IBM_GATE"):
            self.assertNotIn(bad, self.src)


if __name__ == "__main__":
    unittest.main()
