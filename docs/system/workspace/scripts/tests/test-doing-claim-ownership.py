#!/usr/bin/env python3
"""Doing claim ownership guard (raw-20261209T104357Z).

FREELY_TRUTH_PATH may point to a baseline platform-adapter.py for RED evidence.
"""
import importlib.util
import json
import os
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[5]
import sys
sys.path.insert(0, str(ROOT / "docs/system/workspace/scripts/sync"))
sys.path.insert(0, str(ROOT / "docs/system/workspace/scripts/runtime"))
PATH = Path(os.environ.get("FREELY_TRUTH_PATH") or (ROOT / "docs/system/workspace/scripts/sync/platform-adapter.py"))
spec = importlib.util.spec_from_file_location("pa_doing", PATH)
pa = importlib.util.module_from_spec(spec)
spec.loader.exec_module(pa)


class TestDoingOwnership(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        os.environ["FREELY_PROJECT_ROOT"] = str(self.root)
        os.environ["FREELY_SESSION_ID"] = "self-session"

    def tearDown(self):
        self.tmp.cleanup()
        os.environ.pop("FREELY_SESSION_ID", None)

    def _write_claim(self, session):
        d = self.root / ".freely/doing-claims"
        d.mkdir(parents=True, exist_ok=True)
        (d / "20261209T104357Z.json").write_text(json.dumps({"session": session}), encoding="utf-8")

    def test_no_local_claim_is_other(self):
        self.assertEqual(pa.claim_ownership_decision("20261209T104357Z"), (False, "no_local_claim"))

    def test_same_session_is_self(self):
        self._write_claim("self-session")
        self.assertEqual(pa.claim_ownership_decision("20261209T104357Z"), (True, "same_session"))

    def test_other_session_is_other(self):
        self._write_claim("other-session")
        self.assertEqual(pa.claim_ownership_decision("20261209T104357Z"), (False, "other_session"))

    def test_undetermined_defaults_self(self):
        self._write_claim("none")
        self.assertEqual(pa.claim_ownership_decision("20261209T104357Z"), (True, "undetermined_default_self"))

    def test_unauthorized_release_blocked(self):
        result = pa.release_doing("20261209T104357Z")
        self.assertTrue(result.get("blocked"))
        self.assertIn("ownership", result.get("failures", {}))

    def test_handoff_rebinds_session(self):
        self._write_claim("other-session")
        pa.handoff_local_ownership("20261209T104357Z", to_session="self-session")
        self.assertEqual(pa.claim_ownership_decision("20261209T104357Z"), (True, "same_session"))


if __name__ == "__main__":
    unittest.main()
