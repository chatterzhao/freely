#!/usr/bin/env python3
"""Regression: test-gate refuses to run on a stale test worktree."""
import re
import subprocess
import tempfile
import unittest
from pathlib import Path

import windows_test_support as wbs  # raw-20261207T095011Z: no WSL shim

ROOT = Path(__file__).resolve().parents[5]
SRC = ROOT / "bin/test-gate"


def git(*args, cwd=None):
    return subprocess.run(["git", "-c", "user.email=t@t", "-c", "user.name=t", *args],
                          cwd=cwd, capture_output=True, text=True)


def extract_helper(src):
    m = re.search(r"^_assert_upstream_aligned\(\) \{.*?^\}", src, re.M | re.S)
    return m.group(0) if m else ""


class UpstreamAlignmentTests(unittest.TestCase):
    def test_stale_worktree_blocks_and_aligned_runs(self):
        helper = extract_helper(SRC.read_text(encoding="utf-8"))
        self.assertTrue(helper, "helper not found")
        with tempfile.TemporaryDirectory(prefix="freely-upstream-align-") as td:
            base = Path(td)
            origin = base / "origin.git"
            self.assertEqual(git("init", "--bare", str(origin)).returncode, 0)

            work = base / "work"
            self.assertEqual(git("clone", str(origin), str(work)).returncode, 0)
            (work / "f").write_text("v1\n")
            git("add", "f", cwd=work)
            git("commit", "-m", "init", cwd=work)
            git("checkout", "-b", "test-pre-merge-x", cwd=work)
            git("push", "origin", "HEAD:refs/heads/develop", cwd=work)

            upstream = base / "upstream"
            git("clone", "-b", "develop", str(origin), str(upstream))
            (upstream / "g").write_text("upstream\n")
            git("add", "g", cwd=upstream)
            git("commit", "-m", "upstream", cwd=upstream)
            git("push", "origin", "develop", cwd=upstream)

            script = f'set -u\n{helper}\n_assert_upstream_aligned "{work}"\n'
            stale = subprocess.run([wbs.bash(), "-c", script], capture_output=True, text=True)
            self.assertNotEqual(stale.returncode, 0, stale.stderr)
            self.assertIn("UPSTREAM ALIGNMENT GATE FAILED", stale.stderr)
            self.assertIn("merge --no-edit", stale.stderr)

            merged = git("merge", "--no-edit", "origin/develop", cwd=work)
            self.assertEqual(merged.returncode, 0, merged.stderr)
            aligned = subprocess.run([wbs.bash(), "-c", script], capture_output=True, text=True)
            self.assertEqual(aligned.returncode, 0, aligned.stderr)


    def test_docs_only_upstream_delta_is_tolerated(self):
        """171340Z: a moving develop with docs-only delta must not invalidate evidence."""
        helper = extract_helper(SRC.read_text(encoding="utf-8"))
        self.assertTrue(helper, "helper not found")
        with tempfile.TemporaryDirectory(prefix="freely-upstream-docs-") as td:
            base = Path(td)
            origin = base / "origin.git"
            self.assertEqual(git("init", "--bare", str(origin)).returncode, 0)
            work = base / "work"
            self.assertEqual(git("clone", str(origin), str(work)).returncode, 0)
            (work / "code.py").write_text("v1\n")
            git("add", "code.py", cwd=work)
            git("commit", "-m", "init", cwd=work)
            git("checkout", "-b", "test-pre-merge-x", cwd=work)
            git("push", "origin", "HEAD:refs/heads/develop", cwd=work)
            upstream = base / "upstream"
            git("clone", "-b", "develop", str(origin), str(upstream))
            (upstream / "docs").mkdir()
            (upstream / "docs" / "milestones.md").write_text("upstream doc\n")
            git("add", "docs/milestones.md", cwd=upstream)
            git("commit", "-m", "docs only", cwd=upstream)
            git("push", "origin", "develop", cwd=upstream)
            script = f'set -u\n{helper}\n_assert_upstream_aligned "{work}"\n'
            # test HEAD is now behind origin/develop, but delta is docs-only
            res = subprocess.run([wbs.bash(), "-c", script], capture_output=True, text=True)
            self.assertEqual(res.returncode, 0, res.stderr)
            self.assertIn("docs-only", res.stderr)

    def test_gate_invoked_before_test_command(self):
        src = SRC.read_text(encoding="utf-8")
        self.assertIn('_assert_upstream_aligned "$target" || return 1', src)


if __name__ == "__main__": unittest.main()
