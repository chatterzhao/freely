#!/usr/bin/env python3
"""AT-001: deploy-skills must honour ACP overlay [tool.skill].dir (raw-20261210T130200Z).

Bug: tool_dir() only has hardcoded cases and ignores the project-level
.freely/acp-tool-config.toml [hwdevspace.skill] dir declaration, so hwdevspace
is reported as unsupported and workflow skills never reach ~/.hwcloud/skills.

This test extracts the REAL resolver + tool_dir block from deploy-skills and runs
it in a throwaway bash process with a temp ACP config fixture.

RED on unfixed baseline: the resolver marker does not exist -> extraction fails.
"""
from __future__ import annotations

import os
import subprocess
import tempfile
import unittest
from pathlib import Path

import windows_test_support as wbs  # raw-20261207T095011Z: never spawn the WSL shim

ROOT = Path(__file__).resolve().parents[5]
SCRIPT = ROOT / "docs/system/workspace/scripts/skills/deploy-skills"

MARKER_BEGIN = "# raw-20261210T130200Z: ACP skill-dir resolver (BEGIN)"
MARKER_END = "# raw-20261210T130200Z: ACP skill-dir resolver (END)"


def extract_resolver_block(source: str) -> str:
    lines = source.splitlines()
    start = next((i for i, line in enumerate(lines)
                  if line.strip() == MARKER_BEGIN), None)
    if start is None:
        raise AssertionError("acp skill-dir resolver marker not found in deploy-skills")
    end = next((i for i, line in enumerate(lines[start + 1:], start + 1)
                if line.strip() == MARKER_END), None)
    if end is None:
        raise AssertionError("acp skill-dir resolver END marker not found in deploy-skills")
    return "\n".join(lines[start + 1:end])


class DeploySkillsAcpDirTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.block = extract_resolver_block(SCRIPT.read_text(encoding="utf-8"))

    def _run(self, tool: str, toml: str | None):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        if toml is not None:
            (root / ".freely").mkdir()
            (root / ".freely" / "acp-tool-config.toml").write_text(toml, encoding="utf-8")
        harness = root / "harness.sh"
        harness.write_text(
            "set -uo pipefail\n"
            f"ROOT_DIR={str(root)!r}\n"
            f"{self.block}\n"
            'tool_dir "$1"\n',
            encoding="utf-8",
        )
        proc = subprocess.run(
            wbs.bash_args(harness, tool),
            capture_output=True, text=True, errors="replace", timeout=60,
        )
        return proc.returncode, (proc.stdout + proc.stderr).strip()

    def test_configured_dir_is_used_and_home_expanded(self):
        rc, out = self._run("hwdevspace", '[hwdevspace.skill]\ndir = "${HOME}/.hwcloud/skills"\n')
        self.assertEqual(rc, 0, out)
        self.assertEqual(out, str(Path.home() / ".hwcloud" / "skills"), out)

    def test_other_configured_tool_without_variable(self):
        rc, out = self._run("cline", '[cline.skill]\ndir = "/tmp/cline-skills"\n')
        self.assertEqual(rc, 0, out)
        self.assertEqual(out, "/tmp/cline-skills", out)

    def test_hardcoded_fallback_preserved(self):
        rc, out = self._run("claude-opus", None)
        self.assertEqual(rc, 0, out)
        self.assertEqual(out, str(Path.home() / ".claude" / "skills"), out)

    def test_unknown_tool_still_unsupported(self):
        rc, out = self._run("totally-unknown-tool", None)
        self.assertEqual(rc, 0, out)
        self.assertEqual(out, "", out)


if __name__ == "__main__":
    unittest.main(verbosity=2)
