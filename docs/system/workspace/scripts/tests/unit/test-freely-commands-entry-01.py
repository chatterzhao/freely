#!/usr/bin/env python3
"""Function-level regression for raw-20261210T132952Z: commands entry.

The dispatch line in bin/freely and the git file mode of bin/commands are the
two failure points that made `freely commands` unreachable. Both are asserted
without invoking the full CLI, so this unit test runs on any platform.
"""
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[6]


class FreelyCommandsEntryUnitTests(unittest.TestCase):
    def test_dispatch_uses_bash_wrapper(self):
        text = (ROOT / "bin" / "freely").read_text(encoding="utf-8")
        self.assertIn(
            'exec bash "$ROOT_DIR/bin/commands" "$@"',
            text,
            "commands dispatch must not rely on the exec bit",
        )
        self.assertNotIn(
            'exec "$ROOT_DIR/bin/commands" "$@"',
            text,
            "bare exec of bin/commands must be gone",
        )

    def test_commands_wrapper_git_mode_is_executable(self):
        proc = subprocess.run(
            ["git", "ls-files", "-s", "bin/commands"],
            cwd=str(ROOT),
            capture_output=True,
            text=True,
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertTrue(
            proc.stdout.startswith("100755 "),
            f"expected 100755, got {proc.stdout!r}",
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)
