#!/usr/bin/env python3
"""Contract tests for raw-20261205T063823Z: external issue adoption."""
import importlib.util
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[5]
MOD = ROOT / "docs/system/workspace/scripts/lifecycle/issue-adopt.py"
spec = importlib.util.spec_from_file_location("issue_adopt_under_test", MOD)
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)


class AdoptTests(unittest.TestCase):
    def test_AT001_mint_key_format(self):
        key = m.mint_raw_key(datetime(2026, 12, 8, 12, 34, 56, tzinfo=timezone.utc))
        self.assertEqual(key, "20261208T123456Z")

    def test_AT002_identity_detection(self):
        self.assertTrue(m.has_raw_identity("[RAW-20261208T123456Z] fix: x"))
        self.assertTrue(m.has_raw_identity("[I-20261130T150738Z-A] x"))
        self.assertFalse(m.has_raw_identity("fix: platform config"))

    def test_AT003_adopt_creates_local_doc_and_renames(self):
        calls = []
        class Handler:
            def fetch_issue(self, issue_id):
                return {"title": "fix: platform config", "body": "body text",
                        "html_url": "https://gitee.com/o/r/issues/X"}
            def update_issue(self, issue_id, title="", body=""):
                calls.append(("update", issue_id, title)); return {"status": "updated"}
            def add_comment(self, issue_id, text):
                calls.append(("comment", issue_id, text)); return {"status": "created"}
        class Contract:
            @staticmethod
            def canonical_raw_title(key, title, max_len=100):
                return f"[RAW-{key}] {title.split('] ',1)[-1]}"
        orig = m._load
        class Adapter:
            _handler_for = staticmethod(lambda platform: Handler())
        m._load = lambda name, path: Adapter() if "platform_adapter" in name else Contract
        try:
            with tempfile.TemporaryDirectory() as td:
                r = m.adopt_external_issue(Path(td), "gitee", "XX1", raw_key="20261208T123456Z")
                self.assertEqual(r["status"], "adopted")
                self.assertEqual(r["raw_key"], "20261208T123456Z")
                self.assertTrue(calls[0][2].startswith("[RAW-20261208T123456Z] "))
                doc = Path(td) / "docs/B1-docs/raw-20261208T123456Z/issue.md"
                self.assertTrue(doc.is_file())
                self.assertIn("phase_state: proposed", doc.read_text(encoding="utf-8"))
        finally:
            m._load = orig

    def test_AT003_already_adopted_fails_closed(self):
        class Handler:
            def fetch_issue(self, issue_id):
                return {"title": "[RAW-20261208T000000Z] already", "body": ""}
            def update_issue(self, *a, **k): raise AssertionError("must not write")
            def add_comment(self, *a, **k): raise AssertionError("must not write")
        orig = m._load
        class Adapter:
            _handler_for = staticmethod(lambda platform: Handler())
        m._load = lambda name, path: Adapter()
        try:
            with tempfile.TemporaryDirectory() as td:
                r = m.adopt_external_issue(Path(td), "gitee", "XX2")
        finally:
            m._load = orig
        self.assertEqual(r["status"], "error")
        self.assertEqual(r["reason"], "already_has_identity")


if __name__ == "__main__":
    unittest.main(verbosity=2)
