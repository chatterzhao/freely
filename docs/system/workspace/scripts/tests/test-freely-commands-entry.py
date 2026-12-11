#!/usr/bin/env python3
"""Entry-level regression test for raw-20261210T132952Z.

Guards the user-visible `freely commands` CLI entry. The pre-existing
test-command-manifest.py imports command_manifest.py directly and therefore
cannot detect a broken bin/commands wrapper.
"""
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[5]


class FreelyCommandsEntryTests(unittest.TestCase):
    def test_commands_entry_is_executable(self):
        proc = subprocess.run(
            ["bash", str(ROOT / "bin" / "freely"), "commands"],
            cwd=str(ROOT),
            capture_output=True,
            text=True,
        )
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertIn('"total"', proc.stdout, proc.stdout)

    def test_commands_wrapper_has_executable_git_mode(self):
        proc = subprocess.run(
            ["git", "ls-files", "-s", "bin/commands"],
            cwd=str(ROOT),
            capture_output=True,
            text=True,
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertTrue(
            proc.stdout.startswith("100755 "),
            f"bin/commands must be 100755 in git index, got: {proc.stdout!r}",
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)
