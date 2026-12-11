#!/usr/bin/env python3
"""Regression: harness validator + status agree on the effective ACP overlay.

raw-20261209T080531Z made ``harness_config`` and ``harness_status`` read the
assembled effective registry (system + home + project overlay) instead of the
tracked registry alone, but the regression test registered in
``bin/test-all`` (CORE and CI_CORE) was never landed.  This file restores it.

Contract under test:
  * an explicit project overlay is visible to BOTH models regardless of cwd;
  * both models report the SAME capability truth for the overlay tool
    (no "validator satisfied, status unsatisfied" split);
  * a tool that declares ``handshake_supported = false`` is unsupported in
    BOTH models (raw-20261211T142429Z).
"""
from __future__ import annotations

import importlib.util
import os
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[5]
RUNTIME = REPO_ROOT / "docs/system/workspace/scripts/runtime"
HC_PATH = RUNTIME / "harness_config.py"
HS_PATH = RUNTIME / "harness_status.py"

OVERLAY = """\
[testoverlay]
display_name = "Test Overlay ACP"
binary_resolution = "path"
aliases = []
fallback_priority = 5

[testoverlay.acp]
binary = "hwcloud"

[testoverlay.adapters]
supported = ["acp"]
default = "acp"

[testoverlay.adapters.launch_kinds]
acp = "fresh,resume,fork,fresh_with_handoff,prompt"

[testoverlay.session]
supports_fork = true
supports_resume = true
"""

BAD_HANDSHAKE = OVERLAY.replace(
    'binary = "hwcloud"', 'binary = "hwcloud"\nhandshake_supported = false'
)


def _load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class HarnessValidatorOverlayTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.hc = _load("hc_overlay_under_test", HC_PATH)
        cls.hs = _load("hs_overlay_under_test", HS_PATH)

    def setUp(self) -> None:
        self._old_cwd = os.getcwd()
        self._old_home = os.environ.get("HOME")
        self._old_project = os.environ.get("FREELY_PROJECT")
        self._tmp = tempfile.TemporaryDirectory(prefix="freely-harness-overlay-")
        self.base = Path(self._tmp.name)
        self.home = self.base / "home"
        self.home.mkdir()
        os.environ["HOME"] = str(self.home)
        os.environ.pop("FREELY_PROJECT", None)

    def tearDown(self) -> None:
        os.chdir(self._old_cwd)
        if self._old_home is not None:
            os.environ["HOME"] = self._old_home
        if self._old_project is not None:
            os.environ["FREELY_PROJECT"] = self._old_project
        else:
            os.environ.pop("FREELY_PROJECT", None)
        self._tmp.cleanup()

    def _project(self, overlay: str = OVERLAY) -> Path:
        project = self.base / "project"
        (project / ".freely").mkdir(parents=True, exist_ok=True)
        (project / ".freely/acp-tool-config.toml").write_text(overlay, encoding="utf-8")
        return project

    def test_01_both_models_see_explicit_project_overlay(self) -> None:
        """AT-001: explicit project overlay is loaded from a foreign cwd."""
        project = self._project()
        os.chdir(self.base)  # deliberately NOT the project dir
        hc_registry = self.hc._registry(project)
        hs_registry = self.hs.load_registry(str(project))
        self.assertIn("testoverlay", hc_registry, "harness_config missed the overlay")
        self.assertIn("testoverlay", hs_registry, "harness_status missed the overlay")

    def test_02_capability_truth_aligned_between_models(self) -> None:
        """AT-002: validator and status report the same capability truth."""
        project = self._project()
        hc_registry = self.hc._registry(project)
        entry = hc_registry["testoverlay"]
        hc_caps = self.hc._capabilities("testoverlay", hc_registry)
        hs_caps = self.hs.capabilities_for("testoverlay", entry)
        for key in ("session_new", "resume", "fork", "acp_handshake"):
            self.assertIn(key, hc_caps)
            self.assertEqual(
                hc_caps.get(key), hs_caps.get(key),
                f"capability split on {key}: validator={hc_caps.get(key)!r} status={hs_caps.get(key)!r}",
            )
        self.assertEqual(hc_caps.get("session_new"), True)
        self.assertEqual(hc_caps.get("resume"), True)
        self.assertEqual(hc_caps.get("fork"), "native")

    def test_03_handshake_false_is_unsupported_in_both(self) -> None:
        """AT-003: a non-handshaking ACP binary is unsupported in both models."""
        project = self._project(BAD_HANDSHAKE)
        hc_registry = self.hc._registry(project)
        entry = hc_registry["testoverlay"]
        hc_caps = self.hc._capabilities("testoverlay", hc_registry)
        hs_caps = self.hs.capabilities_for("testoverlay", entry)
        for model, caps in (("validator", hc_caps), ("status", hs_caps)):
            for key in ("session_new", "resume", "fork"):
                self.assertEqual(
                    caps.get(key), "unsupported",
                    f"{model} must mark {key} unsupported when handshake is false",
                )
            self.assertEqual(caps.get("acp_handshake"), False)


if __name__ == "__main__":
    unittest.main(verbosity=2)
