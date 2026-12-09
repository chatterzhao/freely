#!/usr/bin/env python3
"""AT-016: tool-registry-query list output is whitespace-separated (raw-20261209T080618Z).

RED on the baseline: a multi-element acp.args is comma-joined, so both
consumers (freely's `read -ra`, acp-bridge.py's `.split()`) see one illegal argv.
GREEN: output is whitespace-separated and splits into the declared arguments.
"""
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[6]
QUERY = ROOT / "docs/system/workspace/scripts/runtime/tool-registry-query.py"
REGISTRY = ROOT / "docs/system/workspace/tools/tool-registry.toml"


def _field(project: Path, home: Path, tool: str, key: str) -> tuple[int, str]:
    env = dict(os.environ)
    env["FREELY_PROJECT"] = str(project)
    env["HOME"] = str(home)
    r = subprocess.run(
        [sys.executable, str(QUERY), str(REGISTRY), tool, key],
        capture_output=True, text=True, env=env,
    )
    return r.returncode, r.stdout.strip()


class TestAcpArgsMultiElementQuery(unittest.TestCase):
    def setUp(self):
        self.base = Path(tempfile.mkdtemp(prefix="freely-at016-"))

    def tearDown(self):
        shutil.rmtree(self.base, ignore_errors=True)

    def _overlay(self, name: str, text: str) -> tuple[Path, Path]:
        project, home = self.base / name, self.base / ("h-" + name)
        (project / ".freely").mkdir(parents=True)
        (home / ".freely").mkdir(parents=True)
        (project / ".freely" / "acp-tool-config.toml").write_text(text, encoding="utf-8")
        return project, home

    def test_multi_element_args_are_space_separated(self):
        project, home = self._overlay(
            "p1", '[qoder]\n[qoder.acp]\nargs = ["--acp", "--dangerously-skip-permissions"]\n')
        rc, val = _field(project, home, "qoder", "acp.args")
        self.assertEqual(rc, 0)
        self.assertEqual(val, "--acp --dangerously-skip-permissions")

    def test_multi_element_args_split_into_separate_argv(self):
        project, home = self._overlay(
            "p2", '[qoder]\n[qoder.acp]\nargs = ["--acp", "--dangerously-skip-permissions"]\n')
        rc, val = _field(project, home, "qoder", "acp.args")
        self.assertEqual(rc, 0)
        self.assertEqual(val.split(), ["--acp", "--dangerously-skip-permissions"])

    def test_single_element_tools_unchanged(self):
        project, home = self._overlay("p3", "")
        rc, val = _field(project, home, "opencode", "acp.args")
        self.assertEqual(rc, 0)
        self.assertEqual(val, "acp")
        rc, val = _field(project, home, "cline", "acp.args")
        self.assertEqual(rc, 0)
        self.assertEqual(val, "--acp")


if __name__ == "__main__":
    unittest.main()
