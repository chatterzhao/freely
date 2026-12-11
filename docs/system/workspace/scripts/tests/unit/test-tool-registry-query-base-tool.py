#!/usr/bin/env python3
"""Unit test: tool-registry-query.py --base-tool resolution + failure signal.

Covers raw-20261210T082759Z: the ``--base-tool`` branch must resolve a
registered base tool for a compliant slot without raising ``NameError`` and
must fail closed (non-zero exit + explicit stderr) when the registry file is
missing, so a tool failure is never downgraded to a user naming violation.
"""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[6]
RUNTIME = ROOT / "docs" / "system" / "workspace" / "scripts" / "runtime"
QUERY = RUNTIME / "tool-registry-query.py"
REGISTRY = ROOT / "docs" / "system" / "workspace" / "tools" / "tool-registry.toml"


def _run(args):
    return subprocess.run(
        [sys.executable, str(QUERY)] + args,
        capture_output=True,
        text=True,
    )


def test_compliant_slot_resolves_base_tool():
    result = _run([str(REGISTRY), "--base-tool", "cline-account-default"])
    assert result.returncode == 0, result.stderr
    assert result.stdout.strip() == "cline", result.stdout
    assert "NameError" not in result.stderr


def test_registered_tool_two_resolves():
    result = _run([str(REGISTRY), "--base-tool", "codex-account-default"])
    assert result.returncode == 0, result.stderr
    assert result.stdout.strip() == "codex", result.stdout


def test_missing_registry_fails_closed():
    result = _run(["/nonexistent/tool-registry.toml", "--base-tool",
                   "cline-account-default"])
    assert result.returncode != 0, "missing registry must exit non-zero"
    assert "registry file not found" in result.stderr, result.stderr


if __name__ == "__main__":
    test_compliant_slot_resolves_base_tool()
    test_registered_tool_two_resolves()
    test_missing_registry_fails_closed()
    print("all tool-registry-query --base-tool assertions passed")
