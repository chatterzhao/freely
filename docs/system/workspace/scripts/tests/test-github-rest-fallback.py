#!/usr/bin/env python3
"""Contract tests for raw-20261204T131307Z: GitHub REST without gh."""
import importlib.util
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[5]
PA = ROOT / "docs/system/workspace/scripts/sync/platform-adapter.py"
spec = importlib.util.spec_from_file_location("pa_rest_under_test", PA)
pa = importlib.util.module_from_spec(spec)
spec.loader.exec_module(pa)


class GithubRestFallbackTests(unittest.TestCase):
    def setUp(self):
        self.h = pa.GitHubHandler()
        self.h._repo = lambda: "o/r"
        self._avail = self.h._gh_available
        self._rest = self.h._rest_read

    def tearDown(self):
        self.h._gh_available = self._avail
        self.h._rest_read = self._rest

    def test_AT001_rest_uses_bearer_token_not_gh(self):
        seen = {}
        def fake_rest(method, path, params=None):
            seen.update({"method": method, "path": path, "params": params})
            return {"items": [{"number": 7, "title": "[RAW-20261208T120000Z] fix: x",
                               "html_url": "u", "state": "open"}]}
        self.h._gh_available = lambda: False
        self.h._rest_read = fake_rest
        found = self.h._search_raw_issue_via_rest("20261208T120000Z", "o/r")
        self.assertEqual(seen["method"], "GET")
        self.assertEqual(seen["path"], "/search/issues")
        self.assertIn("raw-20261208T120000Z in:title repo:o/r", seen["params"]["q"])
        self.assertEqual(found["issue_number"], "7")

    def test_AT002_rest_read_failure_is_unknown(self):
        self.h._gh_available = lambda: False
        self.h._rest_read = lambda *a, **k: None
        self.assertIsNone(self.h._search_raw_issue_via_rest("20261208T120000Z", "o/r"))

    def test_AT003_search_issues_rest_fallback(self):
        self.h._gh_available = lambda: False
        self.h._rest_read = lambda method, path, params=None: {
            "items": [{"number": 9, "title": "fix: x", "html_url": "u", "state": "open"}]
        }
        out = self.h.search_issues("feedback")
        self.assertEqual(len(out), 1)
        self.assertEqual(out[0]["number"], "9")

    def test_AT003_gh_still_preferred_when_available(self):
        calls = []
        self.h._gh_available = lambda: True
        self.h._rest_read = lambda *a, **k: calls.append("rest") or {}
        pa.run_text = lambda *a, **k: type("R", (), {
            "returncode": 0, "stdout": '[]', "stderr": ""})()
        out = self.h.search_issues("feedback")
        self.assertEqual(out, [])
        self.assertEqual(calls, [])


if __name__ == "__main__":
    unittest.main(verbosity=2)
