#!/usr/bin/env python3
"""AT-001..003: platform-role config bridge (raw-20261211T010338Z).

RED baseline: resolve_roles() read env only, so a project configured with
gitee=primary / github=intake in .freely/config.toml silently degraded to
legacy all-platform behaviour; guarded lifecycle entrypoints did not export
config roles, so Python and shell saw different worlds.
"""
from __future__ import annotations

import importlib.util
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[5]
ROLES_PY = ROOT / "docs/system/workspace/scripts/sync/platform_roles.py"
ROLES_SH = ROOT / "docs/system/workspace/scripts/runtime/platform-roles.sh"
spec = importlib.util.spec_from_file_location("platform_roles_under_test", ROLES_PY)
roles = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = roles
spec.loader.exec_module(roles)

CONFIG = '''PROJECT_ROOT = "/tmp/project"
FREELY_REPO_PLATFORMS = "gitee,github"
FREELY_PRIMARY_PLATFORM = "gitee"
FREELY_INTAKE_PLATFORMS = "github"
FREELY_CI_REQUIRED = "0"
'''


class PlatformRolesConfigBridgeTest(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory(prefix="freely-roles-bridge-")
        self.project = Path(self._tmp.name)
        (self.project / ".freely").mkdir()
        (self.project / ".freely/config.toml").write_text(CONFIG, encoding="utf-8")

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def test_01_read_config_roles(self) -> None:
        """AT-001: config values are read without mutating the caller's env."""
        got = roles.read_config_roles(self.project)
        self.assertEqual(got.get("FREELY_PRIMARY_PLATFORM"), "gitee")
        self.assertEqual(got.get("FREELY_INTAKE_PLATFORMS"), "github")
        self.assertEqual(roles.read_config_roles(self.project / "missing"), {})

    def test_02_resolve_from_config_and_env_precedence(self) -> None:
        """AT-002: config drives roles; explicit env always wins."""
        from_config = roles.resolve_roles(["gitee", "github"], {}, project=self.project)
        self.assertTrue(from_config.role_based)
        self.assertEqual(from_config.primary, "gitee")
        self.assertEqual(from_config.intake, ("github",))
        self.assertFalse(from_config.legacy)

        explicit = roles.resolve_roles(
            ["gitee", "github"], {"FREELY_PRIMARY_PLATFORM": "github"}, project=self.project,
        )
        self.assertEqual(explicit.primary, "github", "explicit env must override config")

        legacy = roles.resolve_roles(["gitee", "github"], {}, project=self.project / "missing")
        self.assertTrue(legacy.legacy, "no config => legacy all-platform behaviour")

    def test_03_shell_bridge_exports_roles(self) -> None:
        """AT-003: shell guarded entrypoints export the same roles from config."""
        script = (
            f"source '{ROLES_SH}'\n"
            f"freely_export_platform_roles '{self.project}'\n"
            "printf '%s|%s|%s\\n' \"$FREELY_PRIMARY_PLATFORM\" "
            "\"$FREELY_INTAKE_PLATFORMS\" \"${FREELY_CI_REQUIRED:-}\"\n"
        )
        proc = subprocess.run(["bash", "-c", script], capture_output=True, text=True)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertEqual(proc.stdout.strip(), "gitee|github|0")


if __name__ == "__main__":
    unittest.main(verbosity=2)
