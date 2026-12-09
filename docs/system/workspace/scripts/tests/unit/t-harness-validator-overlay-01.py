#!/usr/bin/env python3
"""Validators must read the same effective registry as the runtime.

raw-20261209T080531Z / I-20261209T080531Z-A: harness_status.py and
harness_config.py used to read the system tool-registry.toml directly, so a
custom ACP tool declared in an acp-tool-config.toml overlay was visible to the
runtime but reported as "unknown tool" by every validator.
"""
import importlib.util
import json
import os
import pathlib
import subprocess
import sys
import tempfile
import tomllib
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[5]
RUNTIME = ROOT / "docs" / "system" / "workspace" / "scripts" / "runtime"
STATUS = RUNTIME / "harness_status.py"
SELECT = RUNTIME / "harness_select.py"
CONFIG = RUNTIME / "harness_config.py"
SYSTEM_REGISTRY = ROOT / "docs" / "system" / "workspace" / "tools" / "tool-registry.toml"

OVERLAY = """[demoacp]
display_name = "Demo ACP"
aliases = ["demo"]

[demoacp.acp]
binary = "demoacp-bin"
args = ["--acp"]

[demoacp.adapters]
supported = ["direct", "acp"]
default = "acp"

[demoacp.adapters.launch_kinds]
acp = "fresh,resume,fork"

[demoacp.session]
id_format = "uuid"
supports_fork = true
supports_resume = true
"""

AGENT_TABLE = """[[agents]]
role = "worker"
worker_id = "worker_01"
worker_slot = "demoacp-apikey-x"
pool = 4
"""

ENV_KEYS = ("HOME", "USERPROFILE", "HOMEDRIVE", "HOMEPATH", "FREELY_PROJECT")


class Sandbox:
    """Isolated project + home so no real ~/.freely overlay can leak in."""

    def __init__(self, overlay=None):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = pathlib.Path(self._tmp.name)
        self.project = self.root / "project"
        self.home = self.root / "home"
        (self.project / ".freely").mkdir(parents=True)
        (self.home / ".freely").mkdir(parents=True)
        # TOML literal string: a Windows path keeps its backslashes verbatim.
        (self.project / ".freely" / "config.toml").write_text(
            "AGENT_AI_TOOL_ADAPTER = \"acp\"\n"
            f"FREELY_ACP_DEMOACP_BIN = '{sys.executable}'\n",
            encoding="utf-8",
        )
        (self.project / ".freely" / "agent-table.toml").write_text(AGENT_TABLE, encoding="utf-8")
        if overlay is not None:
            (self.project / ".freely" / "acp-tool-config.toml").write_text(overlay, encoding="utf-8")

    def env(self):
        env = dict(os.environ)
        env["HOME"] = str(self.home)
        env["USERPROFILE"] = str(self.home)
        env["HOMEDRIVE"] = self.home.drive or ""
        env["HOMEPATH"] = str(self.home)
        env["FREELY_PROJECT"] = str(self.project)
        return env

    def run(self, script, *args):
        return subprocess.run(
            [sys.executable, str(script), *args],
            capture_output=True,
            text=True,
            env=self.env(),
            timeout=60,
        )

    def close(self):
        self._tmp.cleanup()


def load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class HarnessValidatorOverlayTest(unittest.TestCase):
    def setUp(self):
        self._sandboxes = []

    def tearDown(self):
        for sandbox in self._sandboxes:
            sandbox.close()

    def sandbox(self, overlay=None):
        sandbox = Sandbox(overlay)
        self._sandboxes.append(sandbox)
        return sandbox

    def test_custom_tool_visible_in_status(self):
        sandbox = self.sandbox(OVERLAY)
        result = sandbox.run(STATUS, "--project", str(sandbox.project), "--json")
        self.assertEqual(result.returncode, 0, result.stderr)
        data = json.loads(result.stdout)
        role = data["roles"][0]
        self.assertEqual(role["tool"], "demoacp")
        self.assertTrue(role["known"], f"custom tool reported unknown: {data['warnings']}")
        self.assertTrue(role["capabilities"]["session_new"])
        self.assertFalse(any("unknown adapter" in warning for warning in data["warnings"]))

    def test_validate_accepts_custom_slot(self):
        sandbox = self.sandbox(OVERLAY)
        result = sandbox.run(
            SELECT, "validate", "--project", str(sandbox.project),
            "--role", "worker", "--slot", "demoacp-apikey-x", "--json",
        )
        data = json.loads(result.stdout)
        self.assertTrue(data["ok"], data["errors"])
        self.assertEqual(data["errors"], [])
        self.assertTrue(data["health"]["acp"])
        self.assertTrue(data["capabilities"]["session_new"])

    def test_apply_writes_custom_slot(self):
        sandbox = self.sandbox(OVERLAY)
        result = sandbox.run(
            SELECT, "apply", "--project", str(sandbox.project),
            "--role", "worker", "--slot", "demoacp-apikey-y", "--json",
        )
        data = json.loads(result.stdout)
        self.assertTrue(data["applied"], data)
        table = (sandbox.project / ".freely" / "agent-table.toml").read_text(encoding="utf-8")
        self.assertIn('worker_slot = "demoacp-apikey-y"', table)
        audit = sandbox.project / ".freely" / "run" / "harness-config-audit.jsonl"
        self.assertTrue(audit.is_file())
        self.assertTrue(list((sandbox.project / ".freely").glob("agent-table.toml.bak-*")))

    def test_strict_passes_for_custom_tool(self):
        sandbox = self.sandbox(OVERLAY)
        result = sandbox.run(STATUS, "--project", str(sandbox.project), "--strict", "--json")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(json.loads(result.stdout)["roles"][0]["binary_status"], "ok")

    def test_no_overlay_matches_system_registry(self):
        sandbox = self.sandbox(None)
        expected = tomllib.loads(SYSTEM_REGISTRY.read_text(encoding="utf-8"))
        saved = {key: os.environ.get(key) for key in ENV_KEYS}
        os.environ.update(sandbox.env())
        try:
            status = load_module("harness_status_no_overlay", STATUS)
            config = load_module("harness_config_no_overlay", CONFIG)
            self.assertEqual(status.load_registry(), expected)
            self.assertEqual(config._registry(), expected)
        finally:
            for key, value in saved.items():
                if value is None:
                    os.environ.pop(key, None)
                else:
                    os.environ[key] = value

    def test_corrupt_overlay_is_skipped(self):
        sandbox = self.sandbox("[broken\n")
        result = sandbox.run(STATUS, "--project", str(sandbox.project), "--json")
        self.assertEqual(result.returncode, 0, result.stderr)
        role = json.loads(result.stdout)["roles"][0]
        self.assertEqual(role["tool"], "demoacp")
        self.assertFalse(role["known"])

    def test_missing_query_module_falls_back(self):
        sandbox = self.sandbox(None)
        expected = tomllib.loads(SYSTEM_REGISTRY.read_text(encoding="utf-8"))
        absent = RUNTIME / "tool-registry-query-absent.py"
        saved = {key: os.environ.get(key) for key in ENV_KEYS}
        os.environ.update(sandbox.env())
        try:
            status = load_module("harness_status_no_query", STATUS)
            status._QUERY_PATH = absent
            self.assertEqual(status.load_registry(), expected)
            config = load_module("harness_config_no_query", CONFIG)
            config._QUERY_PATH = absent
            self.assertEqual(config._registry(), expected)
        finally:
            for key, value in saved.items():
                if value is None:
                    os.environ.pop(key, None)
                else:
                    os.environ[key] = value


if __name__ == "__main__":
    unittest.main()
