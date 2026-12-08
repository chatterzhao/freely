#!/usr/bin/env python3
"""Regression: deploy-skills must not pass MSYS paths into python literals or xargs."""
import subprocess
import tempfile
import unittest
from pathlib import Path

import windows_test_support as wbs

ROOT = Path(__file__).resolve().parents[5]
SCRIPT = ROOT / "docs/system/workspace/scripts/skills/deploy-skills"


class DeploySkillsMsysTests(unittest.TestCase):
    def setUp(self):
        self.src = SCRIPT.read_text(encoding="utf-8")

    def test_no_xargs(self):
        self.assertNotIn("xargs", self.src, "xargs breaks under large MSYS env")

    def test_python_reads_path_from_argv(self):
        self.assertIn('python3 - "$skill_md"', self.src)
        self.assertIn("sys.argv[1]", self.src)
        self.assertNotIn("open('$skill_md'", self.src)

    def test_errors_are_not_silently_swallowed(self):
        self.assertNotIn('2>/dev/null; then', self.src)

    def test_failed_deploy_exits_nonzero(self):
        # A global failure accumulator must feed the exit status.
        self.assertIn("TOTAL_FAILED", self.src)
        self.assertIn("exit 1", self.src.split("TOTAL_FAILED")[-1])

    def test_trim_uses_bash_expansion(self):
        self.assertIn("${", self.src)
        self.assertNotIn("| xargs)", self.src)

    def test_real_dry_run_succeeds_under_large_env(self):
        env = {"PATH": __import__("os").environ["PATH"],
               "BIG_ENV": "x" * 20000, "HOME": str(Path.home())}
        with tempfile.TemporaryDirectory() as td:
            r = subprocess.run([wbs.bash(), str(SCRIPT), "--dry-run", "--tools", "claude"],
                               env=env, capture_output=True, text=True, timeout=120)
        self.assertEqual(r.returncode, 0, (r.stdout + r.stderr)[-800:])
        self.assertIn("failed=0", r.stdout)


if __name__ == "__main__": unittest.main()
