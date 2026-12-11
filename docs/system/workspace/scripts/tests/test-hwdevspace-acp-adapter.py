#!/usr/bin/env python3
"""Regression tests for the hwdevspace ACP adapter registration.

Verifies that the local `hwdevspace-account-default` ACP slot resolves through
tool-registry.toml to a usable ACP tool, and that all three agent roles
(manager/worker/reviewer) are satisfied by harness_config's capability model.

RED before implementation: registry has no `hwdevspace` entry -> assertions fail.
GREEN after implementation: every assertion passes.
"""
from __future__ import annotations

import importlib.util
import tomllib
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[5]
REGISTRY_PATH = REPO_ROOT / "docs" / "system" / "workspace" / "tools" / "tool-registry.toml"
HARNESS_CONFIG_PATH = REPO_ROOT / "docs" / "system" / "workspace" / "scripts" / "runtime" / "harness_config.py"


def _load_registry() -> dict:
    with REGISTRY_PATH.open("rb") as fh:
        return tomllib.load(fh)


def _load_harness():
    spec = importlib.util.spec_from_file_location("harness_config_under_test", HARNESS_CONFIG_PATH)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class HwdevspaceAcpAdapterTest(unittest.TestCase):
    def setUp(self) -> None:
        self.registry = _load_registry()
        self.harness = _load_harness()

    def test_01_hwdevspace_registered_with_opencode_acp(self) -> None:
        """AT-001: registry declares hwdevspace with opencode ACP + full launch kinds."""
        self.assertIn("hwdevspace", self.registry, "tool-registry.toml must register hwdevspace tool")
        entry = self.registry["hwdevspace"]
        acp = entry.get("acp") or {}
        self.assertEqual(acp.get("binary"), "opencode", "hwdevspace ACP binary must be opencode")
        self.assertEqual(acp.get("args"), ["acp"], "hwdevspace ACP args must be ['acp']")
        launch = ((entry.get("adapters") or {}).get("launch_kinds") or {}).get("acp", "")
        kinds = {k.strip() for k in launch.split(",") if k.strip()}
        self.assertTrue({"fresh", "resume", "fork"}.issubset(kinds),
                        f"hwdevspace ACP launch kinds must include fresh/resume/fork, got {kinds}")

    def test_02_harness_resolves_hwdevspace_slot(self) -> None:
        """AT-002: harness_config maps the slot to the tool with capabilities and a healthy binary."""
        tool = self.harness._tool("hwdevspace-account-default", self.registry)
        self.assertEqual(tool, "hwdevspace", "slot prefix must resolve to hwdevspace tool")
        caps = self.harness._capabilities(tool, self.registry)
        self.assertTrue(caps, "hwdevspace must have capabilities in registry")
        # raw-20261211T142429Z: handshake_supported=false -> ACP session caps
        # are unsupported in BOTH capability models (no second semantics).
        for cap in ("session_new", "resume", "fork"):
            self.assertEqual(caps.get(cap), "unsupported",
                             f"hwdevspace {cap} must be unsupported: {caps}")
        self.assertIs(caps.get("acp_handshake"), False)
        for cap in ("tools", "skills"):
            self.assertTrue(caps.get(cap) in (True, "native"),
                            f"hwdevspace missing capability {cap}: {caps}")
        health = self.harness._health(REPO_ROOT, tool, self.registry)
        self.assertTrue(health.get("ok"), f"hwdevspace ACP binary must be available: {health}")

    def test_03_role_requirements_satisfied(self) -> None:
        """AT-003: hwdevspace ACP session capabilities are honestly unsupported.

        raw-20261211T142429Z: `opencode acp` does not complete the bridge
        handshake, so ACP session caps must be unsupported in both models —
        a false satisfied would let harness_select validate mis-delegate.
        """
        tool = self.harness._tool("hwdevspace-account-default", self.registry)
        caps = self.harness._capabilities(tool, self.registry)
        for cap in ("session_new", "resume"):
            self.assertEqual(caps.get(cap), "unsupported",
                             f"role requirement {cap} not honestly unsupported: {caps}")


if __name__ == "__main__":
    unittest.main(verbosity=2)
