#!/usr/bin/env python3
"""Contract tests for raw-20261208T095542Z."""
import importlib.util
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[5]
LIFECYCLE = ROOT / "docs/system/workspace/scripts/lifecycle"
QUALITY = ROOT / "docs/system/workspace/scripts/quality"


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


gate = load("closeout_gate_under_test", LIFECYCLE / "raw_closeout_gate.py")
ev = load("test_evidence_under_test", QUALITY / "test-evidence.py")


class FakeResult:
    def __init__(self, rc, out):
        self.returncode = rc
        self.stdout = out
        self.stderr = ""


class CloseoutUnknownTests(unittest.TestCase):
    def test_AT001_pr_read_failure_is_unknown(self):
        """gh failure must be None (unknown), never False (confirmed no PR)."""
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            import subprocess
            class CP:
                def __init__(self, *a, **k):
                    self.returncode = 0
                    self.stdout = "fix/raw-20261208T095542Z-closeout-gate-unknown-semantics\n"
                    self.stderr = ""
            orig_git = gate._git
            gate._git = CP
            try:
                adapter = load("pa_stub", ROOT / "docs/system/workspace/scripts/sync/platform-adapter.py")
                orig_run = adapter.run_text
                adapter.run_text = lambda *a, **k: FakeResult(1, "")
                # gate imports adapter by path, so patch its module in sys.modules
                import sys
                saved = sys.modules.get("pa")
                sys.modules["pa"] = adapter
                try:
                    self.assertIsNone(gate._open_pr_to_develop(root))
                finally:
                    if saved is None:
                        sys.modules.pop("pa", None)
                    else:
                        sys.modules["pa"] = saved
                    adapter.run_text = orig_run
            finally:
                gate._git = orig_git


class EvidencePathTests(unittest.TestCase):
    def test_AT003_hard_excluded_uses_segment_boundary(self):
        hit = getattr(ev, "hard_excluded_hit", None)
        self.assertIsNotNone(hit, "test-evidence must expose hard_excluded_hit()")
        self.assertTrue(hit("runtime/daemon.sh"))
        self.assertFalse(hit("docs/B2-docs/runtime/projection-lock-gate/raw-x/issues/I-x.md"))

    def test_AT004_sensitive_glob_matches_deep_path(self):
        match = getattr(ev, "sensitive_path_match", None)
        self.assertIsNotNone(match, "test-evidence must expose sensitive_path_match()")
        self.assertTrue(match("docs/B2-docs/runtime/x/raw-y/verification/pre-tests.md",
                              "docs/B2-docs/**/verification/"))
        self.assertFalse(match("docs/B2-docs/runtime/x/issues/I-y.md",
                               "docs/B2-docs/**/verification/"))


if __name__ == "__main__":
    unittest.main(verbosity=2)
