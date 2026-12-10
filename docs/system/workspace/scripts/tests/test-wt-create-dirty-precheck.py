#!/usr/bin/env python3
"""AT-001/AT-002: wt-create must check develop clean BEFORE claiming doing (raw-20261210T130754Z).

Bug: wt-create claims doing (platform label + local ownership) at line ~414,
then fails at the develop-dirty check (~1073) without rolling back. The issue
gets stuck as "claimed by another session". This test extracts the REAL
pre-check block from wt-create and runs it in a throwaway bash process against
a temporary git repository, with a stub `python3` standing in for the claim.

RED on unfixed baseline: the pre-check marker does not exist -> extraction
fails -> test fails, proving the missing guard.
"""
from __future__ import annotations

import os
import subprocess
import tempfile
import unittest
from pathlib import Path

import windows_test_support as wbs  # raw-20261207T095011Z: never spawn the WSL shim

ROOT = Path(__file__).resolve().parents[5]
WT_CREATE = ROOT / "docs/system/workspace/scripts/worktree/wt-create"

PRECHECK_HEADER = "# ── Pre-check: develop clean before doing claim"
PRECHECK_GUARD = 'if [[ "$_primary_head" == "develop" ]]; then'

STUB_PYTHON = """#!/usr/bin/env bash
set -u
: > "${CLAIM_MARKER}"
"""


def extract_precheck_block(source: str) -> str:
    """Return the real outer pre-check `if ... fi` block from wt-create."""
    lines = source.splitlines()
    start = next((i for i, line in enumerate(lines)
                  if line.startswith(PRECHECK_HEADER)), None)
    if start is None:
        raise AssertionError("dirty pre-check marker not found in wt-create")
    for j in range(start, len(lines)):
        if lines[j].strip() == PRECHECK_GUARD:
            block = []
            for line in lines[j:]:
                block.append(line)
                if line == "fi":
                    return "\n".join(block)
            break
    raise AssertionError("dirty pre-check guard/fi not found in wt-create")


class WtCreateDirtyPrecheckTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.block = extract_precheck_block(WT_CREATE.read_text(encoding="utf-8"))

    def _make_repo(self, base: Path, dirty: bool) -> Path:
        repo = base / "repo"
        repo.mkdir()
        subprocess.run(["git", "init", "-q", "-b", "develop", str(repo)], check=True)
        subprocess.run(["git", "-C", str(repo), "config", "user.email", "t@e.st"], check=True)
        subprocess.run(["git", "-C", str(repo), "config", "user.name", "tester"], check=True)
        (repo / "tracked.txt").write_text("clean\n", encoding="utf-8")
        subprocess.run(["git", "-C", str(repo), "add", "tracked.txt"], check=True)
        subprocess.run(["git", "-C", str(repo), "commit", "-qm", "init"], check=True)
        if dirty:
            # both unstaged and staged modifications must be caught
            (repo / "tracked.txt").write_text("dirty\n", encoding="utf-8")
            (repo / "staged.txt").write_text("staged\n", encoding="utf-8")
            subprocess.run(["git", "-C", str(repo), "add", "staged.txt"], check=True)
        return repo

    def _run(self, dirty: bool):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        base = Path(tmp.name)
        repo = self._make_repo(base, dirty)
        marker = base / "claim_invoked"

        stub_dir = base / "bin"
        stub_dir.mkdir()
        stub = stub_dir / "python3"
        stub.write_text(STUB_PYTHON, encoding="utf-8")
        stub.chmod(0o755)

        harness = base / "harness.sh"
        harness.write_text(
            "set -euo pipefail\n"
            f"ROOT_DIR={str(repo)!r}\n"
            f"CLAIM_MARKER={str(marker)!r}\n"
            f"{self.block}\n"
            'python3\n'
            'echo "SENTINEL_CLAIM_REACHED"\n',
            encoding="utf-8",
        )
        env = dict(os.environ)
        env["PATH"] = f"{stub_dir}{os.pathsep}{env.get('PATH', '')}"
        env["CLAIM_MARKER"] = str(marker)
        proc = subprocess.run(
            wbs.bash_args(harness),
            capture_output=True, text=True, errors="replace", timeout=60, env=env,
        )
        return proc.returncode, proc.stdout + proc.stderr, marker.exists()

    def test_dirty_develop_exits_before_claim(self):
        rc, out, claimed = self._run(dirty=True)
        self.assertIn("primary develop worktree is dirty", out)
        self.assertNotIn("SENTINEL_CLAIM_REACHED", out)
        self.assertFalse(claimed, "claim must not be invoked when develop is dirty")
        self.assertNotEqual(rc, 0, out)

    def test_clean_develop_allows_claim(self):
        rc, out, claimed = self._run(dirty=False)
        self.assertIn("SENTINEL_CLAIM_REACHED", out)
        self.assertTrue(claimed, "claim must be reachable when develop is clean")
        self.assertEqual(rc, 0, out)


if __name__ == "__main__":
    unittest.main(verbosity=2)
