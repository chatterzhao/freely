#!/usr/bin/env python3
"""Regression: doing-status is read-only; claim reuses it; local ownership is explicit."""
import importlib.util
import json
import os
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[5]
PA = ROOT / "docs/system/workspace/scripts/sync/platform-adapter.py"
spec = importlib.util.spec_from_file_location("pa", PA)
pa = importlib.util.module_from_spec(spec); spec.loader.exec_module(pa)

KEY = "20261207T103836Z"


class StubHandler:
    name = "gitee"
    def __init__(self, labels):
        self.labels = list(labels)
        self.writes = []
    def fetch_issue(self, num):
        return {"title": f"[RAW-{KEY}] fix: x", "labels": self.labels}
    def add_label(self, num, label):
        self.writes.append(("add", num, label)); return {"status": "labelled"}
    def remove_label(self, num, label):
        self.writes.append(("remove", num, label)); return {"status": "unlabelled"}


class DoingStatusTests(unittest.TestCase):
    def setUp(self):
        self.td = tempfile.TemporaryDirectory(prefix="freely-doing-status-")
        self.root = Path(self.td.name)
        (self.root / ".freely").mkdir()
        self.old_root = os.environ.get("FREELY_PROJECT_ROOT")
        os.environ["FREELY_PROJECT_ROOT"] = str(self.root)
        self.orig_handler = pa._handler_for
        self.orig_platforms = pa.configured_platforms

    def tearDown(self):
        pa._handler_for = self.orig_handler
        pa.configured_platforms = self.orig_platforms
        if self.old_root is None:
            os.environ.pop("FREELY_PROJECT_ROOT", None)
        else:
            os.environ["FREELY_PROJECT_ROOT"] = self.old_root
        self.td.cleanup()

    def test_doing_status_is_readonly(self):
        h = StubHandler(["kind/raw"])
        pa._handler_for = lambda p: h if p == "gitee" else None
        pa.configured_platforms = lambda: ["gitee"]
        # resolve known id via local doc
        d = self.root / "docs" / "B1-docs" / f"raw-{KEY}"
        d.mkdir(parents=True)
        (d / "issue.md").write_text("---\nplatform_ids:\n  gitee:\n    issue_id: IL1\n---\n")
        s1 = pa.doing_status(KEY)
        s2 = pa.doing_status(KEY)
        self.assertEqual(s1, s2)
        self.assertEqual(h.writes, [], "doing-status must not write")

    def test_local_ownership_roundtrip(self):
        pa.write_local_ownership(KEY, session="s1", agent="codebuddy", worktree="/w")
        rec = pa.read_local_ownership(KEY)
        self.assertEqual(rec["session"], "s1")
        self.assertEqual(rec["agent"], "codebuddy")
        self.assertEqual(rec["worktree"], "/w")
        self.assertIn("claimed_at", rec)

    def test_handoff_and_abandon(self):
        pa.write_local_ownership(KEY, session="s1")
        pa.handoff_local_ownership(KEY, to_session="s2")
        rec = pa.read_local_ownership(KEY)
        self.assertEqual(rec["session"], "s2")
        self.assertEqual(rec.get("previous_session"), "s1")
        pa.abandon_local_ownership(KEY)
        self.assertIsNone(pa.read_local_ownership(KEY))


if __name__ == "__main__": unittest.main()
