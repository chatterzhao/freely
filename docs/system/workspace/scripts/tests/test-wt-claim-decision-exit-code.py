#!/usr/bin/env python3
"""Regression: wt_claim_decision returns a (dict, exit_code) 2-tuple on every path.

raw-20261208T052604Z (#4999): `wt_claim_decision(raw_key) -> tuple[dict, int]`
declares a 2-tuple, but resume / acquired / degraded returned a bare dict, so the
caller `result, code = wt_claim_decision(...)` in `__main__` raised
`ValueError: too many values to unpack (expected 2)` on all three normal paths.

This test stubs `doing_status` + `claim_doing` to hit resume / acquired / degraded
and asserts the tuple contract at the function level (exit code + decision JSON
payload). It is process-free: it imports the module and monkey-patches, mirroring
`test-doing-status-readonly.py` so it runs identically in dev and test-pre-merge.
"""
from __future__ import annotations

import importlib.util
import os
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[5]
PA = ROOT / "docs/system/workspace/scripts/sync/platform-adapter.py"
spec = importlib.util.spec_from_file_location("pa", PA)
pa = importlib.util.module_from_spec(spec)
spec.loader.exec_module(pa)

KEY = "20261208T052604Z"


class WtClaimDecisionExitCodeTests(unittest.TestCase):
    def setUp(self):
        self.orig_doing = pa.doing_status
        self.orig_claim = pa.claim_doing
        self.env_keys = ("CODEBUDDY_SESSION_ID", "CLAUDE_SESSION_ID")
        self.saved_env = {k: os.environ.get(k) for k in self.env_keys}

    def tearDown(self):
        pa.doing_status = self.orig_doing
        pa.claim_doing = self.orig_claim
        for k, v in self.saved_env.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v

    def _no_session(self):
        for k in self.env_keys:
            os.environ.pop(k, None)

    def test_resume_returns_tuple_0(self):
        self._no_session()
        os.environ["CODEBUDDY_SESSION_ID"] = "sess-x"
        pa.doing_status = lambda key: {"holders": [], "local": {"session": "sess-x"}}
        pa.claim_doing = lambda key: {"acquired": False, "claimed": False}
        res = pa.wt_claim_decision(KEY)
        self.assertIsInstance(res, tuple)
        self.assertEqual(len(res), 2)
        self.assertEqual(res[1], 0)
        self.assertEqual(res[0].get("decision"), "resume")

    def test_acquired_returns_tuple_0(self):
        self._no_session()
        pa.doing_status = lambda key: {"holders": [], "local": {}}
        pa.claim_doing = lambda key: {"acquired": True, "claimed": False, "holders": []}
        res = pa.wt_claim_decision(KEY)
        self.assertIsInstance(res, tuple)
        self.assertEqual(len(res), 2)
        self.assertEqual(res[1], 0)
        self.assertEqual(res[0].get("decision"), "acquired")

    def test_degraded_returns_tuple_1(self):
        self._no_session()
        pa.doing_status = lambda key: {"holders": [], "local": {}}
        pa.claim_doing = lambda key: {"acquired": False, "claimed": False}
        res = pa.wt_claim_decision(KEY)
        self.assertIsInstance(res, tuple)
        self.assertEqual(len(res), 2)
        self.assertEqual(res[1], 1)
        self.assertEqual(res[0].get("decision"), "degraded")


if __name__ == "__main__":
    unittest.main(verbosity=2)