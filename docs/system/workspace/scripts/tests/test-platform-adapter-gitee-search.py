#!/usr/bin/env python3
"""Regression: Gitee raw-issue search uses server-side search, not enumeration.

raw-20261208T060346Z supersedes the former "paginate up to 20 pages" contract:
`search_raw_issue` now delegates to `GiteeHandler.search_issues` (gitee-issue.py
`search`), which performs ONE server-side keyword read. Full enumeration was the
root cause of the multi-minute pr-create/pr-merge gate stalls (#4976).
"""
import importlib.util
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[5]
PA_PATH = ROOT / "docs/system/workspace/scripts/sync/platform-adapter.py"
_spec = importlib.util.spec_from_file_location("platform_adapter", PA_PATH)
pa = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(pa)

TARGET_KEY = "20260715T131531Z"
TARGET_TITLE = f"[RAW-{TARGET_KEY}] fix: target"


class FakeResult:
    def __init__(self, payload, returncode=0):
        self.returncode = returncode
        self.stdout = json.dumps(payload)
        self.stderr = ""


class GiteeServerSideSearchTests(unittest.TestCase):
    def setUp(self):
        self.handler = pa.GiteeHandler()
        self.handler._repo = lambda: "zhaoquan/freely"
        self.calls = []

    def _run(self, *args):
        self.calls.append(args)
        return FakeResult([
            {"number": "IK1ATI", "title": TARGET_TITLE,
             "html_url": "https://gitee.com/zhaoquan/freely/issues/IK1ATI",
             "state": "open"},
            {"number": "IK00000", "title": "unrelated hit",
             "html_url": "", "state": "open"},
        ])

    def test_search_finds_identity_issue_via_single_server_search(self):
        self.handler._run = self._run
        found = self.handler.search_raw_issue(TARGET_KEY)
        matches = (found or {}).get("matches") or []
        self.assertEqual(len(matches), 1, f"expected one match, got {matches}")
        self.assertEqual(matches[0]["issue_number"], "IK1ATI")
        self.assertEqual(len(self.calls), 1, "one server-side read, not 20 pages")
        self.assertEqual(self.calls[0][0], "search")
        self.assertIn(f"raw-{TARGET_KEY}", self.calls[0])

    def test_no_full_enumeration_under_any_result_size(self):
        self.handler._run = self._run
        self.handler.search_raw_issue(TARGET_KEY)
        self.assertTrue(
            all(call[0] != "list" for call in self.calls),
            "`list` full enumeration must be gone from search_raw_issue",
        )

    def test_state_all_is_normalized_to_single_plain_read(self):
        """raw-20261208T105122Z: Gitee v5 rejects state=all with HTTP 400."""
        self.handler._run = self._run
        found = self.handler.search_raw_issue(TARGET_KEY)
        matches = (found or {}).get("matches") or []
        self.assertEqual(len(matches), 1, f"expected one match, got {matches}")
        self.assertEqual(len(self.calls), 1, "state normalization must stay one server-side read")
        self.assertEqual(self.calls[0][0], "search")
        self.assertEqual(
            self.calls[0][-1], "",
            "Gitee state='all' must be normalized to plain state (open+closed)",
        )


if __name__ == "__main__":
    unittest.main()
