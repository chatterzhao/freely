#!/usr/bin/env python3
"""Regression: release-doing is session-gated (raw-20261209T060938Z).

Old `release_doing` removed the `doing` label unconditionally, letting any
caller strip another session/device's claim. New contract:

  - local record session == current session  -> mine  -> remove label (released)
  - no local record                          -> block (no_local_record)
  - different session                        -> block (foreign_session)
  - --human-authorized --reason              -> atomic takeover (from->to + reason),
                                                   label retained, prior record rewritten
  - human-authorized without reason          -> block (reason_required)

Process-free: imports the module and monkey-patches handlers, mirroring
test-doing-status-readonly.py / test-wt-create-doing-claim.py, so it runs
identically in dev and test-pre-merge.
"""
from __future__ import annotations

import importlib.util
import json
import os
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[5]
PA = ROOT / "docs/system/workspace/scripts/sync/platform-adapter.py"
spec = importlib.util.spec_from_file_location("pa", PA)
pa = importlib.util.module_from_spec(spec)
spec.loader.exec_module(pa)

KEY = "20261209T060938Z"
_SESSION_KEYS = ("CODEBUDDY_SESSION_ID", "CLAUDE_SESSION_ID")


class FakeHandler:
    def __init__(self, name, issue_id, labels):
        self.name = name
        self._issue_id = issue_id
        self._labels = list(labels)
        self.removed = []

    def fetch_issue(self, issue_id):
        return {"labels": list(self._labels)}

    def add_label(self, issue_id, label):
        return {"status": "labelled"}

    def remove_label(self, issue_id, label):
        self.removed.append(label)
        self._labels = [x for x in self._labels if x != label]
        return {"status": "unlabelled"}


class ReleaseSessionGateTests(unittest.TestCase):
    def setUp(self):
        self.td = tempfile.TemporaryDirectory(prefix="freely-release-gate-")
        self.root = Path(self.td.name)
        (self.root / ".freely").mkdir()
        self._saved_env = {k: os.environ.get(k) for k in _SESSION_KEYS}
        os.environ["FREELY_PROJECT_ROOT"] = str(self.root)
        self.h = FakeHandler("github", "5183", ["doing"])
        self._orig_platforms = pa.configured_platforms
        self._orig_handler_for = pa._handler_for
        self._orig_unique = pa._unique_raw_issue
        pa.configured_platforms = lambda: ["github"]
        pa._handler_for = lambda p: self.h if p == "github" else None
        pa._unique_raw_issue = lambda h, k: ("5183", "")

    def tearDown(self):
        pa.configured_platforms = self._orig_platforms
        pa._handler_for = self._orig_handler_for
        pa._unique_raw_issue = self._orig_unique
        os.environ.pop("FREELY_PROJECT_ROOT", None)
        for k, v in self._saved_env.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v
        self.td.cleanup()

    def _set_session(self, value):
        for k in _SESSION_KEYS:
            os.environ.pop(k, None)
        if value:
            os.environ["CODEBUDDY_SESSION_ID"] = value

    def test_mine_release_removes_label(self):
        self._set_session("sess-A")
        pa.write_local_ownership(KEY, session="sess-A")
        result = pa.release_doing(KEY)
        self.assertEqual(result.get("decision"), "released")
        self.assertIn("github", result.get("released", []))
        self.assertIn("doing", self.h.removed)

    def test_empty_session_matches_empty_record(self):
        # No session env (current=""), record session="" -> mine (backward compat).
        self._set_session("")
        pa.write_local_ownership(KEY)
        result = pa.release_doing(KEY)
        self.assertEqual(result.get("decision"), "released")
        self.assertIn("doing", self.h.removed)

    def test_no_local_record_blocks(self):
        self._set_session("sess-A")
        result = pa.release_doing(KEY)
        self.assertEqual(result.get("decision"), "blocked")
        self.assertEqual(result.get("code"), "no_local_record")
        self.assertEqual(self.h.removed, [])

    def test_foreign_session_blocks(self):
        self._set_session("sess-B")
        pa.write_local_ownership(KEY, session="sess-A")
        result = pa.release_doing(KEY)
        self.assertEqual(result.get("decision"), "blocked")
        self.assertEqual(result.get("code"), "foreign_session")
        self.assertEqual(self.h.removed, [])

    def test_human_authorized_takeover(self):
        self._set_session("sess-B")
        pa.write_local_ownership(KEY, session="sess-A")
        result = pa.release_doing(KEY, human_authorized=True,
                                  reason="人类要求接管", authorized_by="ops-1")
        self.assertEqual(result.get("decision"), "takeover")
        self.assertEqual(result.get("from_session"), "sess-A")
        self.assertEqual(result.get("to_session"), "sess-B")
        # label retained (no remove); local record rewritten to current session
        self.assertEqual(self.h.removed, [])
        rec = pa.read_local_ownership(KEY)
        self.assertEqual(rec.get("session"), "sess-B")
        self.assertEqual(rec.get("takeover", {}).get("from_session"), "sess-A")
        self.assertEqual(rec.get("takeover", {}).get("reason"), "人类要求接管")

    def test_human_authorized_requires_reason(self):
        self._set_session("sess-B")
        pa.write_local_ownership(KEY, session="sess-A")
        result = pa.release_doing(KEY, human_authorized=True, reason="")
        self.assertEqual(result.get("decision"), "blocked")
        self.assertEqual(result.get("code"), "reason_required")
        self.assertEqual(self.h.removed, [])


if __name__ == "__main__":
    unittest.main(verbosity=2)