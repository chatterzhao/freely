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
        # raw-20261211T141947Z: a single state-less read covers open+closed;
        # do NOT split into two open/closed reads (doubled cost on 403 fallback).
        self.assertEqual(len(self.calls), 1, "single state-less server search, not open+closed")
        self.assertTrue(all(c[0] == "search" for c in self.calls))
        self.assertIn(f"raw-{TARGET_KEY}", self.calls[0])
        self.assertIn("--state", self.calls[0])
        self.assertEqual(self.calls[0][self.calls[0].index("--state") + 1], "")

    def test_no_full_enumeration_under_any_result_size(self):
        self.handler._run = self._run
        self.handler.search_raw_issue(TARGET_KEY)
        self.assertTrue(
            all(call[0] != "list" for call in self.calls),
            "`list` full enumeration must be gone from search_raw_issue",
        )

    def test_state_all_is_never_sent_to_gitee_v5(self):
        """raw-20261208T105122Z: Gitee v5 rejects state=all with HTTP 400.

        Contract: no server-side read may send state='all'; open and closed
        coverage is achieved either by one plain read (state='') or by two
        legal reads (state='open' + state='closed'). Both converged fixes are
        accepted so the gate checks the contract, not a particular strategy.
        """
        self.handler._run = self._run
        found = self.handler.search_raw_issue(TARGET_KEY)
        matches = (found or {}).get("matches") or []
        self.assertEqual(len(matches), 1, f"expected one match, got {matches}")
        self.assertTrue(self.calls, "at least one server-side read is required")
        self.assertTrue(all(c[0] == "search" for c in self.calls))
        states = [c[-1] for c in self.calls]
        self.assertNotIn("all", states, "Gitee v5 rejects state='all' with HTTP 400")
        self.assertTrue(
            "" in states or ("open" in states and "closed" in states),
            f"open+closed coverage required, got states={states}",
        )


if __name__ == "__main__":
    unittest.main()
