#!/usr/bin/env python3
"""Unit test: task_scan_preflight.preflight() reuses check_python_deps.

Covers raw-20261210T111822Z: the scan entry must fail fast with a structured,
actionable result when Python runtime deps are missing, and stay silent when
they are present. The dependency check itself is the single source of truth;
this test only verifies the wrapper's contract.
"""
import importlib.util
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[6]
RUNTIME = ROOT / "docs" / "system" / "workspace" / "scripts" / "runtime"
if str(RUNTIME) not in sys.path:
    sys.path.insert(0, str(RUNTIME))

spec = importlib.util.spec_from_file_location(
    "task_scan_preflight", str(RUNTIME / "task_scan_preflight.py"))
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)


def test_preflight_ok_when_deps_present(monkeypatch=None):
    if monkeypatch is not None:
        monkeypatch.setattr(mod.check_python_deps, "check",
                            lambda: {"ok": True, "declared": [], "missing": []})
    result = mod.preflight()
    assert result["ok"] is True
    assert result["missing"] == []
    assert result["install_hint"] == mod.INSTALL_HINT


def test_preflight_reports_missing_with_install_hint(monkeypatch=None):
    if monkeypatch is not None:
        monkeypatch.setattr(
            mod.check_python_deps, "check",
            lambda: {"ok": False, "declared": ["PyYAML"],
                     "missing": [{"package": "PyYAML", "module": "yaml"}]})
    result = mod.preflight()
    assert result["ok"] is False
    assert any(m["module"] == "yaml" for m in result["missing"])
    assert "pip install" in result["install_hint"]
    assert result["error"] == "missing Python runtime dependencies"


if __name__ == "__main__":
    # Standalone mode: exercise both branches with a stubbed upstream check.
    original = mod.check_python_deps.check
    try:
        mod.check_python_deps.check = (
            lambda: {"ok": True, "declared": [], "missing": []})
        test_preflight_ok_when_deps_present()
        mod.check_python_deps.check = (
            lambda: {"ok": False, "declared": ["PyYAML"],
                     "missing": [{"package": "PyYAML", "module": "yaml"}]})
        test_preflight_reports_missing_with_install_hint()
    finally:
        mod.check_python_deps.check = original
    print("all task-scan-preflight assertions passed")
