#!/usr/bin/env python3
"""Regression: reconcile uses known platform_ids instead of full enumeration."""
import importlib.util
import os
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[5]
PA = ROOT / "docs/system/workspace/scripts/sync/platform-adapter.py"
spec = importlib.util.spec_from_file_location("pa", PA)
pa = importlib.util.module_from_spec(spec); spec.loader.exec_module(pa)

KEY = "20261207T212131Z"


class KnownIdTests(unittest.TestCase):
    def setUp(self):
        self.td = tempfile.TemporaryDirectory(prefix="freely-known-id-")
        self.root = Path(self.td.name)
        raw_dir = self.root / "docs" / "B1-docs" / f"raw-{KEY}"
        raw_dir.mkdir(parents=True)
        (raw_dir / "issue.md").write_text(
            "---\n"
            "schema_version: '1'\n"
            "local_id: raw-" + KEY + "\n"
            "phase_state: absorbed\n"
            "platform_ids:\n"
            "  gitee:\n"
            "    issue_id: IL123\n"
            "  github:\n"
            "    issue_id: '9999'\n"
            "---\n\n# [RAW-" + KEY + "] fix: x\n",
            encoding="utf-8",
        )
        self.old_root = os.environ.get("FREELY_PROJECT_ROOT")
        os.environ["FREELY_PROJECT_ROOT"] = str(self.root)

    def tearDown(self):
        if self.old_root is None:
            os.environ.pop("FREELY_PROJECT_ROOT", None)
        else:
            os.environ["FREELY_PROJECT_ROOT"] = self.old_root
        self.td.cleanup()

    def test_read_local_platform_ids(self):
        ids = pa.read_local_platform_ids(KEY)
        self.assertEqual(ids.get("gitee"), "IL123")
        self.assertEqual(ids.get("github"), "9999")

    def test_discover_uses_known_id_without_full_search(self):
        calls = []

        class Stub:
            name = "gitee"
            def search_raw_issue(self, key):
                calls.append("search")
                raise AssertionError("full enumeration must not run when known id present")
            def fetch_issue(self, num):
                calls.append(("fetch", num))
                return {"title": f"[RAW-{KEY}] fix: x", "body": "b", "state": "CLOSED"}

        orig = pa._handler_for
        pa._handler_for = lambda p: Stub() if p == "gitee" else None
        try:
            result = pa._discover_one("gitee", KEY)
        finally:
            pa._handler_for = orig
        self.assertEqual(result.get("status"), "ok")
        self.assertEqual(result.get("issue_id"), "IL123")
        self.assertIn(("fetch", "IL123"), calls)
        self.assertNotIn("search", calls)

    def test_falls_back_to_search_when_no_known_id(self):
        calls = []

        class Stub:
            name = "gitee"
            def search_raw_issue(self, key):
                calls.append("search")
                return {"matches": [{"issue_number": "IL999", "title": f"[RAW-{KEY}] fix: x", "url": "u"}]}
            def fetch_issue(self, num):
                return {"title": f"[RAW-{KEY}] fix: x", "body": "b", "state": "OPEN"}

        # remove the local doc to simulate a fresh raw with no recorded ids
        (self.root / "docs" / "B1-docs" / f"raw-{KEY}" / "issue.md").unlink()
        orig = pa._handler_for
        pa._handler_for = lambda p: Stub() if p == "gitee" else None
        try:
            result = pa._discover_one("gitee", KEY)
        finally:
            pa._handler_for = orig
        self.assertEqual(result.get("status"), "ok")
        self.assertIn("search", calls)


if __name__ == "__main__": unittest.main()
