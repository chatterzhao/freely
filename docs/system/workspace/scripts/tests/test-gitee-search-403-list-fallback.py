#!/usr/bin/env python3
"""Regression: gitee /search/issues 403 falls back to an available list read.

raw-20261211T141602Z: repo-scoped Gitee tokens have no search permission
(HTTP 403) but list/get/create work. Before this fix GiteeHandler.search_issues
returned None on 403, discover_raw_replicas marked the primary unreadable, and
wt-create fail-closed for EVERY raw issue. The fix keeps the server-side search
path for healthy tokens (raw-20261208T060346Z performance contract) and only
falls back to a paginated local `list` filter when search is explicitly denied.

Fail-closed is preserved: a non-permission read failure still returns None.
"""
import importlib.util
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[5]
PA_PATH = ROOT / "docs/system/workspace/scripts/sync/platform-adapter.py"
_spec = importlib.util.spec_from_file_location("platform_adapter", PA_PATH)
pa = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(pa)

TARGET_KEY = "20261211T141602Z"
TARGET_TITLE = f"[RAW-{TARGET_KEY}] fix: gitee /search/issues 403"
TARGET_ID = "IL28KK"


class FakeResult:
    def __init__(self, payload=None, *, returncode=0, stdout="", stderr=""):
        self.returncode = returncode
        self.stdout = stdout if stdout else json.dumps(payload or [])
        self.stderr = stderr


class GiteeSearch403FallbackTests(unittest.TestCase):
    def setUp(self):
        self.handler = pa.GiteeHandler()
        self.handler._repo = lambda: "zhaoquan/freely"
        self.calls = []
        self.list_issues = [
            {"number": TARGET_ID, "title": TARGET_TITLE,
             "html_url": f"https://gitee.com/zhaoquan/freely/issues/{TARGET_ID}",
             "state": "open", "body": "## 根因\n... raw-20261211T141602Z ..."},
            {"number": "IL0000", "title": "unrelated", "html_url": "",
             "state": "open", "body": "nothing relevant"},
        ]

    def _run_403_search(self, *args):
        self.calls.append(args)
        if args[0] == "search":
            return FakeResult(returncode=1, stdout="GET /search/issues failed: HTTP 403: 仓库级私人令牌无权执行此操作")
        if args[0] == "list":
            # first page returns all, second page empty stops pagination
            if "--page" in args and args[args.index("--page") + 1] != "1":
                return FakeResult(payload=[])
            return FakeResult(payload=self.list_issues)
        return FakeResult(returncode=1, stdout="unknown command")

    def _run_transport_failure(self, *args):
        self.calls.append(args)
        if args[0] == "search":
            return FakeResult(returncode=1, stdout="connection reset by peer")  # NOT 403
        if args[0] == "list":
            raise AssertionError("list fallback must not run for a non-permission failure")
        return FakeResult(returncode=1, stdout="?")

    def test_403_falls_back_to_list_and_finds_identity(self):
        self.handler._run = self._run_403_search
        found = self.handler.search_raw_issue(TARGET_KEY)
        matches = (found or {}).get("matches") or []
        self.assertEqual(len(matches), 1, f"expected one identity match via list fallback, got {matches}")
        self.assertEqual(matches[0]["issue_number"], TARGET_ID)
        self.assertTrue(any(c[0] == "list" for c in self.calls), "403 must trigger list fallback")

    def test_403_fallback_filters_out_unrelated_issues(self):
        self.handler._run = self._run_403_search
        found = self.handler.search_raw_issue(TARGET_KEY)
        matches = (found or {}).get("matches") or []
        self.assertTrue(all(m["issue_number"] == TARGET_ID for m in matches))

    def test_non_permission_failure_stays_none(self):
        self.handler._run = self._run_transport_failure
        self.assertIsNone(self.handler.search_raw_issue(TARGET_KEY),
                          "transport failure (non-403) must remain unknown=None, never fallback")

    def test_healthy_search_does_not_use_list(self):
        calls = []
        def ok_run(*args):
            calls.append(args)
            if args[0] == "search":
                return FakeResult(payload=[{
                    "number": TARGET_ID, "title": TARGET_TITLE,
                    "html_url": "u", "state": "open"}])
            raise AssertionError("list must not run when search is healthy")
        self.handler._run = ok_run
        found = self.handler.search_raw_issue(TARGET_KEY)
        matches = (found or {}).get("matches") or []
        self.assertEqual(len(matches), 1)
        self.assertTrue(all(c[0] == "search" for c in calls), "healthy token keeps server-side search")


if __name__ == "__main__":
    unittest.main()
