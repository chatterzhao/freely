#!/usr/bin/env python3
"""AT-001/002: fork capability is registry-driven, not hardcoded (raw-20261209T080904Z).

RED on baseline: both validators use hardcoded tool→fork dicts, so a custom
tool declaring fork support is judged unsupported/degraded. GREEN: both
validators share one registry-driven calculation.
"""
import importlib.util
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[6]
RUNTIME = ROOT / "docs/system/workspace/scripts/runtime"
REGISTRY = ROOT / "docs/system/workspace/tools/tool-registry.toml"


def _load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


config = _load("harness_config_fork", RUNTIME / "harness_config.py")
status = _load("harness_status_fork", RUNTIME / "harness_status.py")


def _toml(path: Path) -> dict:
    import tomllib
    with path.open("rb") as fh:
        return tomllib.load(fh)


class TestForkModeRegistryDriven(unittest.TestCase):
    def test_custom_tool_fork_is_registry_driven(self):
        entry = {
            "acp": {"binary": "qoder-acp"},
            "session": {"supports_fork": True, "supports_resume": True},
            "adapters": {"launch_kinds": {"acp": "fresh,resume,fork"}},
        }
        registry = {"qoder": entry}
        cfg_fork = config._capabilities("qoder", registry).get("fork")
        st_fork = status.capabilities_for("qoder", entry).get("fork")
        self.assertEqual(cfg_fork, "native", "harness_config must honour registry fork declaration")
        self.assertEqual(st_fork, "native", "harness_status must honour registry fork declaration")
        self.assertEqual(cfg_fork, st_fork, "both validators must agree")

    def test_builtin_fork_modes_unchanged(self):
        registry = _toml(REGISTRY)
        expected = {"claude": "native", "opencode": "native", "codex": "degraded", "cline": "degraded"}
        for tool, want in expected.items():
            entry = registry.get(tool, {})
            self.assertEqual(config._capabilities(tool, registry).get("fork"), want, tool)
            self.assertEqual(status.capabilities_for(tool, entry).get("fork"), want, tool)


if __name__ == "__main__":
    unittest.main()
