#!/usr/bin/env python3
"""AT-001: wt-create doing-label claim (raw-20261205T084654Z).

Cross-device/session claim via the platform `doing` label, exposed by
platform-adapter's `claim_doing` / `release_doing` and wired into wt-create's
pre-worktree step.

RED on develop baseline: platform-adapter has no claim_doing / doing-label
add-remove capability at all (AttributeError on import-time access).
"""
import importlib.util
import os
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[5]
PA_PATH = ROOT / "docs/system/workspace/scripts/sync/platform-adapter.py"

_spec = importlib.util.spec_from_file_location("platform_adapter_claim_at", PA_PATH)
pa = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(pa)


class FakeHandler:
    def __init__(self, name, issue_id, labels):
        self.name = name
        self._issue_id = issue_id
        self._labels = list(labels)
        self.added = []
        self.removed = []

    def fetch_issue(self, issue_id):
        return {"labels": list(self._labels)}

    def add_label(self, issue_id, label):
        self.added.append(label)
        if label not in self._labels:
            self._labels.append(label)
        return {"status": "labelled"}

    def remove_label(self, issue_id, label):
        self.removed.append(label)
        self._labels = [x for x in self._labels if x != label]
        return {"status": "unlabelled"}


class DoingClaimTests(unittest.TestCase):
    def _wire(self, handlers):
        self._handlers = {h.name: h for h in handlers}
        self._orig_platforms = pa.configured_platforms
        self._orig_handler_for = pa._handler_for
        self._orig_unique = pa._unique_raw_issue
        pa.configured_platforms = lambda: list(self._handlers)
        pa._handler_for = lambda p: self._handlers.get(p)
        pa._unique_raw_issue = lambda h, k: (h._issue_id, "")

    def tearDown(self):
        if hasattr(self, "_orig_platforms"):
            pa.configured_platforms = self._orig_platforms
            pa._handler_for = self._orig_handler_for
            pa._unique_raw_issue = self._orig_unique

    def test_no_doing_acquires_on_all_platforms(self):
        g = FakeHandler("gitee", "IL0NEM", [])
        h = FakeHandler("github", "4843", ["severity/p2"])
        self._wire([g, h])
        result = pa.claim_doing("20261205T084654Z")
        self.assertFalse(result.get("claimed"), result)
        self.assertTrue(result.get("acquired"), result)
        self.assertIn("gitee", result.get("registered", []))
        self.assertIn("github", result.get("registered", []))
        self.assertIn("doing", g.added)
        self.assertIn("doing", h.added)

    def test_any_doing_blocks_and_writes_nothing(self):
        g = FakeHandler("gitee", "IL0NEM", ["doing"])
        h = FakeHandler("github", "4843", [])
        self._wire([g, h])
        result = pa.claim_doing("20261205T084654Z")
        self.assertTrue(result.get("claimed"), result)
        self.assertFalse(result.get("acquired"), result)
        holders = set(result.get("holders", []))
        self.assertEqual(holders, {"gitee"})
        self.assertEqual(g.added, [])
        self.assertEqual(h.added, [])

    def test_release_removes_doing(self):
        g = FakeHandler("gitee", "IL0NEM", ["doing", "severity/p2"])
        h = FakeHandler("github", "4843", ["doing"])
        self._wire([g, h])
        # raw-20261209T060938Z: release-doing is now session-gated. A local
        # ownership record whose session matches the current session must exist
        # before the label may be removed (isolated in a temp project root so
        # the test never writes the real repo's .freely/doing-claims/).
        with tempfile.TemporaryDirectory(prefix="freely-claim-td-") as td:
            old_root = os.environ.get("FREELY_PROJECT_ROOT")
            os.environ["FREELY_PROJECT_ROOT"] = td
            try:
                pa.write_local_ownership("20261205T084654Z")
                result = pa.release_doing("20261205T084654Z")
            finally:
                if old_root is None:
                    os.environ.pop("FREELY_PROJECT_ROOT", None)
                else:
                    os.environ["FREELY_PROJECT_ROOT"] = old_root
        self.assertIn("gitee", result.get("released", []))
        self.assertIn("github", result.get("released", []))
        self.assertIn("doing", g.removed)
        self.assertIn("doing", h.removed)
        self.assertNotIn("doing", g._labels)
        self.assertEqual(g._labels, ["severity/p2"])

    def test_unreadable_only_platform_does_not_claim(self):
        # No readable handler resolves the issue -> cannot claim, must not write.
        # `doing_status` prefers locally-recorded platform ids; isolate that
        # dimension so this test exercises only the resolution-failure path
        # (the real raw-20261205T084654Z doc exists in the repo and would
        # otherwise bypass the mocked `_unique_raw_issue`).
        _orig_read = pa.read_local_platform_ids
        h = FakeHandler("github", "4843", [])
        self._wire([h])
        pa.read_local_platform_ids = lambda k: {}
        pa._unique_raw_issue = lambda handler, k: ("", "raw key not found")
        try:
            result = pa.claim_doing("20261205T084654Z")
        finally:
            pa.read_local_platform_ids = _orig_read
        self.assertFalse(result.get("claimed"), result)
        self.assertFalse(result.get("acquired"), result)
        self.assertEqual(h.added, [])


if __name__ == "__main__":
    unittest.main(verbosity=2)
