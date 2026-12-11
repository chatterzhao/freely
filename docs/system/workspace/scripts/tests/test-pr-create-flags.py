#!/usr/bin/env python3
"""AT-001/AT-003: pr-create-guarded must parse --title/--body/--base flags (raw-20261210T135849Z).

Bug: commands.md:120 and the script header declare flag arguments, but the
implementation used positional args (title="$1" body="$2" base="$3"). Calling
per the help made `--body` land in the wrong slot and phase_gate.py failed with
`argument --base: expected one argument`.

This test extracts the REAL unified argument-parsing block from
pr-create-guarded and runs it in a throwaway bash process with controlled args.

RED on unfixed baseline: the parsing marker does not exist -> extraction fails
-> test fails, proving the missing flag parsing.
"""
from __future__ import annotations

import subprocess
import tempfile
import unittest
from pathlib import Path

import windows_test_support as wbs  # raw-20261207T095011Z: never spawn the WSL shim

ROOT = Path(__file__).resolve().parents[5]
SCRIPT = ROOT / "docs/system/workspace/scripts/worktree/pr-create-guarded"

MARKER_BEGIN = "# raw-20261210T135849Z: unified argument parsing (BEGIN)"
MARKER_END = "# raw-20261210T135849Z: unified argument parsing (END)"


def extract_parsing_block(source: str) -> str:
    """Return the real unified argument-parsing block from pr-create-guarded."""
    lines = source.splitlines()
    start = next((i for i, line in enumerate(lines)
                  if line.strip() == MARKER_BEGIN), None)
    if start is None:
        raise AssertionError("unified argument parsing marker not found in pr-create-guarded")
    end = next((i for i, line in enumerate(lines[start + 1:], start + 1)
                if line.strip() == MARKER_END), None)
    if end is None:
        raise AssertionError("unified argument parsing END marker not found in pr-create-guarded")
    return "\n".join(lines[start + 1:end])


class PrCreateFlagTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.block = extract_parsing_block(SCRIPT.read_text(encoding="utf-8"))

    def _run(self, *args: str):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        harness = Path(tmp.name) / "harness.sh"
        harness.write_text(
            "set -uo pipefail\n"
            "parse_args() {\n"
            f"{self.block}\n"
            "  printf 'title=%s\\nbody=%s\\nbase=%s\\n' \"$title\" \"$body\" \"$base\"\n"
            "}\n"
            'parse_args "$@"\n',
            encoding="utf-8",
        )
        proc = subprocess.run(
            wbs.bash_args(harness, *args),
            capture_output=True, text=True, errors="replace", timeout=60,
        )
        out = proc.stdout + proc.stderr
        parsed = {}
        for line in out.splitlines():
            if "=" in line and line.split("=", 1)[0] in {"title", "body", "base"}:
                k, v = line.split("=", 1)
                parsed[k] = v
        return proc.returncode, out, parsed

    def test_flag_call_parses_each_value(self):
        rc, out, p = self._run("--title", "T", "--body", "B", "--base", "X")
        self.assertEqual(rc, 0, out)
        self.assertEqual(p.get("title"), "T", out)
        self.assertEqual(p.get("body"), "B", out)
        self.assertEqual(p.get("base"), "X", out)
        # the bug: --body used to land in the positional slot and base became empty
        self.assertNotIn("--body", out, out)

    def test_equals_form(self):
        rc, out, p = self._run("--title=T", "--body=B", "--base=X")
        self.assertEqual(rc, 0, out)
        self.assertEqual((p.get("title"), p.get("body"), p.get("base")), ("T", "B", "X"), out)

    def test_positional_fallback_backward_compatible(self):
        rc, out, p = self._run("T", "B", "X")
        self.assertEqual(rc, 0, out)
        self.assertEqual((p.get("title"), p.get("body"), p.get("base")), ("T", "B", "X"), out)

    def test_defaults_when_no_args(self):
        rc, out, p = self._run()
        self.assertEqual(rc, 0, out)
        self.assertEqual((p.get("title"), p.get("body"), p.get("base")), ("", "", "develop"), out)

    def test_flags_win_over_positional(self):
        # ACP review found a third positional could override --base; flags must win.
        rc, out, p = self._run("--base", "X", "T", "B", "Y")
        self.assertEqual(rc, 0, out)
        self.assertEqual((p.get("title"), p.get("body"), p.get("base")), ("T", "B", "X"), out)


if __name__ == "__main__":
    unittest.main(verbosity=2)
