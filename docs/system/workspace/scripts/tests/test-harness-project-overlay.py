#!/usr/bin/env python3
"""Regression tests for explicit --project ACP overlay resolution (raw-20261210T120250Z).

RED before fix: the registry resolver ignores an explicit project, so a project
overlay is not loaded from a different cwd and harness roles report unknown.
GREEN after fix: resolver accepts `project` and every caller passes it through.
"""
from __future__ import annotations

import importlib.util
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[5]
QUERY_PATH = REPO_ROOT / "docs/system/workspace/scripts/runtime/tool-registry-query.py"
STATUS_PATH = REPO_ROOT / "docs/system/workspace/scripts/runtime/harness_status.py"
REGISTRY_PATH = REPO_ROOT / "docs/system/workspace/tools/tool-registry.toml"

OVERLAY = """\
[testoverlay]
display_name = "Test Overlay ACP"
binary_resolution = "path"
aliases = []
fallback_priority = 5

[testoverlay.acp]
binary = "hwcloud"
args = ["serve", "--acp"]

[testoverlay.adapters]
supported = ["acp"]
default = "acp"

[testoverlay.adapters.launch_kinds]
acp = "fresh,resume,fork,fresh_with_handoff,prompt"

[testoverlay.session]
supports_fork = true
supports_resume = true
"""

AGENT_TABLE = """\
[[agents]]
role = "manager"
manager_id = "manager_01"
manager_slot = "testoverlay-apikey-x"
pool = 1
"""


def _load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _make_project(tmp: Path) -> Path:
    project = tmp / "project"
    (project / ".freely").mkdir(parents=True)
    (project / ".freely/acp-tool-config.toml").write_text(OVERLAY, encoding="utf-8")
    (project / ".freely/agent-table.toml").write_text(AGENT_TABLE, encoding="utf-8")
    return project


class HarnessProjectOverlayTest(unittest.TestCase):
    def setUp(self) -> None:
        self._old_cwd = os.getcwd()
        self._old_project = os.environ.pop("FREELY_PROJECT", None)
        self._tmp = tempfile.TemporaryDirectory()
        self.project = _make_project(Path(self._tmp.name))

    def tearDown(self) -> None:
        os.chdir(self._old_cwd)
        if self._old_project is not None:
            os.environ["FREELY_PROJECT"] = self._old_project
        self._tmp.cleanup()

    def test_01_find_project_root_accepts_explicit_project(self) -> None:
        """AT-001: _find_project_root resolves explicit project regardless of cwd."""
        q = _load_module("trq_under_test", QUERY_PATH)
        os.chdir(self._tmp.name)
        root = q._find_project_root(str(REGISTRY_PATH), project=str(self.project))
        self.assertEqual(Path(root).resolve(), self.project.resolve())

    def test_02_resolve_registry_merges_project_overlay(self) -> None:
        """AT-002: _resolve_registry accepts project and merges its overlay tool."""
        q = _load_module("trq_under_test_2", QUERY_PATH)
        os.chdir(self._tmp.name)
        registry = q._resolve_registry(str(REGISTRY_PATH), project=str(self.project))
        self.assertIn("testoverlay", registry)
        self.assertEqual(
            (registry["testoverlay"].get("acp") or {}).get("binary"), "hwcloud"
        )

    def test_03_harness_status_cli_outside_project(self) -> None:
        """AT-003: CLI --project from a foreign cwd reports known/satisfied roles."""
        os.chdir(self._tmp.name)
        env = dict(os.environ)
        env.pop("FREELY_PROJECT", None)
        proc = subprocess.run(
            [sys.executable, str(STATUS_PATH), "--project", str(self.project), "--json"],
            cwd=self._tmp.name,
            env=env,
            capture_output=True,
            text=True,
            timeout=60,
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        data = json.loads(proc.stdout)
        roles = {r["role"]: r for r in data["roles"]}
        self.assertIn("manager", roles)
        self.assertTrue(roles["manager"]["known"], data)
        self.assertTrue(roles["manager"]["satisfied"], data)
        self.assertEqual(roles["manager"]["missing"], [])


if __name__ == "__main__":
    unittest.main(verbosity=2)
