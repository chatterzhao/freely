#!/usr/bin/env python3
"""Regression: GitHub raw search must not turn transport errors into 'missing'."""
import importlib.util
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[5]
PA_PATH = ROOT / "docs/system/workspace/scripts/sync/platform-adapter.py"
_spec = importlib.util.spec_from_file_location("platform_adapter", PA_PATH)
pa = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(pa)

KEY = "20261207T055200Z"
TITLE = f"[RAW-{KEY}] fix: github search transport"


class FakeResult:
    def __init__(self, rc, stdout="", stderr=""):
        self.returncode = rc
        self.stdout = stdout
        self.stderr = stderr


def rest_payload(items):
    return json.dumps([{"items": items}])


class GitHubSearchTransportTests(unittest.TestCase):
    def setUp(self):
        self.handler = pa.GitHubHandler()
        self.handler._repo = lambda: "chatterzhao/freely"
        self.calls = []

    def install(self, graphql, rest):
        def fake_run(cmd, **kwargs):
            self.calls.append(list(cmd))
            if "issue" in cmd and "list" in cmd:
                return graphql
            if "api" in cmd and "search/issues" in " ".join(cmd):
                return FakeResult(0, rest, "")
            return FakeResult(1, "", "unexpected command")
        pa.subprocess.run = fake_run

    def test_graphql_transport_error_falls_back_to_rest(self):
        self.install(
            FakeResult(1, "", "Post https://api.github.com/graphql: net/http: TLS handshake timeout"),
            rest_payload([{"number": 4944, "title": TITLE, "html_url": "https://github.com/x/issues/4944"}]),
        )
        found = self.handler.search_raw_issue(KEY)
        self.assertIsInstance(found, dict, found)
        self.assertEqual(str(found.get("issue_number")), "4944")
        self.assertEqual(len(found.get("matches", [])), 1)
        self.assertTrue(any("api" in c and "search/issues" in " ".join(c) for c in self.calls), self.calls)

    def test_both_transports_fail_returns_none(self):
        self.install(
            FakeResult(1, "", "TLS handshake timeout"),
            FakeResult(1, "", "REST unavailable"),
        )
        self.assertIsNone(self.handler.search_raw_issue(KEY))

    def test_verified_empty_rest_returns_empty_matches(self):
        self.install(FakeResult(1, "", "TLS handshake timeout"), rest_payload([]))
        found = self.handler.search_raw_issue(KEY)
        self.assertIsInstance(found, dict)
        self.assertEqual(found.get("matches"), [])

    def test_discover_one_classifies_transport_vs_verified_absence(self):
        original = pa._handler_for
        pa._handler_for = lambda platform: self.handler
        try:
            self.handler.search_raw_issue = lambda key: None
            unknown = pa._discover_one("github", KEY)
            self.assertEqual(unknown.get("status"), "unknown", unknown)

            self.handler.search_raw_issue = lambda key: {"matches": []}
            missing = pa._discover_one("github", KEY)
            self.assertEqual(missing.get("status"), "missing", missing)
        finally:
            pa._handler_for = original


if __name__ == "__main__":
    unittest.main()
