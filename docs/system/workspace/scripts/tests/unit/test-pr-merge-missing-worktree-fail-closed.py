#!/usr/bin/env python3
"""raw-20261211T082103Z: pr-merge must fail closed when local dev/test worktrees are absent."""
import re
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[6]
SRC = ROOT / "docs/system/workspace/scripts/worktree/pr-merge-guarded"
HELPER = "_freely_assert_merge_worktrees"


def _helper_block(text):
    m = re.search(rf"^{HELPER}\(\) \{{\n.*?^\}}\s*$", text, re.M | re.S)
    return m.group(0) if m else ""


class MissingWorktreeFailClosedTests(unittest.TestCase):
    def setUp(self):
        self.src = SRC.read_text(encoding="utf-8")

    def test_helper_is_defined(self):
        self.assertIn(f"{HELPER}() {{", self.src, "merge gate has no worktree assertion helper")

    def test_helper_is_called_in_main_flow(self):
        call = re.search(rf"{HELPER}\s+\"\$source_branch\"", self.src)
        self.assertIsNotNone(call, "worktree assertion is never invoked in main flow")
        tail = self.src[call.end():call.end() + 40]
        self.assertNotIn("|| true", tail, "worktree assertion failure is swallowed")

    def test_recovery_hint_is_actionable(self):
        block = _helper_block(self.src)
        self.assertIn("wt-create", block, "no worktree rebuild hint")
        self.assertIn("test-gate", block, "no test evidence rerun hint")

    def test_missing_worktree_exits_nonzero(self):
        block = _helper_block(self.src)
        self.assertTrue(block, "cannot extract helper block")
        with tempfile.TemporaryDirectory() as td:
            td = Path(td)
            bin_dir = td / "bin"
            bin_dir.mkdir()
            fake_git = bin_dir / "git"
            fake_git.write_text(
                "#!/usr/bin/env bash\n"
                "printf 'worktree /tmp/project\\nHEAD %s\\nbranch refs/heads/develop\\n' "
                "'0000000000000000000000000000000000000000'\n",
                encoding="utf-8",
            )
            fake_git.chmod(0o755)
            script = td / "run.sh"
            script.write_text(
                block + "\n" + f'{HELPER} "fix/raw-20261211T082103Z-demo"\n',
                encoding="utf-8",
            )
            env = {"PATH": f"{bin_dir}:/usr/bin:/bin", "HOME": str(td)}
            p = subprocess.run(["bash", str(script)], capture_output=True, text=True, env=env, timeout=30)
        output = p.stdout + p.stderr
        self.assertNotEqual(p.returncode, 0, "missing worktrees must fail closed")
        self.assertIn("wt-create", output, "error must tell how to rebuild worktree")
        self.assertIn("test-gate", output, "error must tell how to rerun test evidence")

    def test_present_worktrees_pass(self):
        block = _helper_block(self.src)
        self.assertTrue(block, "cannot extract helper block")
        with tempfile.TemporaryDirectory() as td:
            td = Path(td)
            bin_dir = td / "bin"
            bin_dir.mkdir()
            dev_wt = td / "dev-wt"
            test_wt = td / "test-wt"
            dev_wt.mkdir()
            test_wt.mkdir()
            branch = "refs/heads/fix/raw-20261211T082103Z-demo"
            fake_git = bin_dir / "git"
            fake_git.write_text(
                "#!/usr/bin/env bash\n"
                f"printf 'worktree %s\\nHEAD %s\\nbranch %s\\n"
                "worktree %s\\nHEAD %s\\nbranch refs/heads/test-pre-merge-20261211T082103Z-demo\\n' "
                "'%s' '%s' '%s' '%s' '%s'\n"
                % (dev_wt, "0" * 40, branch, test_wt, "0" * 40,
                   dev_wt, "0" * 40, branch, test_wt, "0" * 40),
                encoding="utf-8",
            )
            fake_git.chmod(0o755)
            script = td / "run.sh"
            script.write_text(
                block + "\n" + f'{HELPER} "fix/raw-20261211T082103Z-demo"\n',
                encoding="utf-8",
            )
            env = {"PATH": f"{bin_dir}:/usr/bin:/bin", "HOME": str(td)}
            p = subprocess.run(["bash", str(script)], capture_output=True, text=True, env=env, timeout=30)
        self.assertEqual(p.returncode, 0, "existing dev/test worktrees must not be blocked")


if __name__ == "__main__":
    unittest.main()
