#!/usr/bin/env python3
"""Contract tests for raw-20261208T063451Z: B0 platform open-issue broad search."""
import importlib.util
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[5]
PA = ROOT / "docs/system/workspace/scripts/sync/platform-adapter.py"
spec = importlib.util.spec_from_file_location("pa_b0_under_test", PA)
pa = importlib.util.module_from_spec(spec)
spec.loader.exec_module(pa)


class CompileIntentTests(unittest.TestCase):
    def test_AT001_github_and_join_and_repo_qualifier(self):
        q = pa.compile_search_intent("github", ["feedback", "daemon"], state="open", repo="o/r")
        self.assertIn("feedback daemon", q)
        self.assertIn("is:issue is:open", q)
        self.assertIn("repo:o/r", q)

    def test_AT001_github_explicit_or(self):
        q = pa.compile_search_intent("github", ["feedback", "OR", "daemon"], state="open", repo="o/r")
        self.assertIn("feedback OR daemon", q)

    def test_AT001_gitee_space_join_no_literal_plus(self):
        q = pa.compile_search_intent("gitee", ["feedback", "daemon"], state="open", repo="o/r")
        self.assertEqual(q, "feedback daemon")
        self.assertNotIn("+", q)
        self.assertNotIn("repo:", q)

    def test_AT001_gitee_explicit_or(self):
        q = pa.compile_search_intent("gitee", ["feedback", "OR", "daemon"], state="open", repo="o/r")
        self.assertEqual(q, "feedback daemon")


class BroadSearchTests(unittest.TestCase):
    def setUp(self):
        self._platforms = pa.configured_platforms
        self._handler_for = pa._handler_for
        self._safe = pa._safe

    def tearDown(self):
        pa.configured_platforms = self._platforms
        pa._handler_for = self._handler_for
        pa._safe = self._safe

    def test_AT002_unified_results_dedup_and_unknown(self):
        class H:
            def __init__(self, name, hits, fail=False):
                self.name = name
                self.hits = hits
                self.fail = fail
            def search_issues(self, keywords, state="open"):
                return None if self.fail else self.hits

        pa.configured_platforms = lambda: ["gitee", "github"]
        pa._handler_for = lambda name: {
            "gitee": H("gitee", [
                {"number": "IL1", "title": "[RAW-20261208T063451Z] feat: a", "url": "u1",
                 "state": "open", "labels": ["kind/raw"]},
                {"number": "IL2", "title": "unrelated", "url": "u2", "state": "open", "labels": []},
            ]),
            "github": H("github", [
                {"number": "42", "title": "[RAW-20261208T063451Z] feat: a", "url": "u3",
                 "state": "OPEN", "labels": []},
            ], fail=True),
        }.get(name)
        out = pa.search_all_platform_open_issue(["feedback", "daemon"])
        self.assertEqual(out["platforms"]["gitee"], "ok")
        self.assertEqual(out["platforms"]["github"], "unknown")
        # dedup by identity: gitee IL1 + github 42 share the same RAW key
        self.assertEqual(len(out["results"]), 2)
        self.assertEqual(out["results"][0]["platform"], "gitee")
        self.assertEqual(out["results"][0]["matched_keywords"], ["feedback", "daemon"])

    def test_AT002_no_hit_is_ok_not_unknown(self):
        class H:
            name = "gitee"
            def search_issues(self, keywords, state="open"):
                return []
        pa.configured_platforms = lambda: ["gitee"]
        pa._handler_for = lambda name: H()
        out = pa.search_all_platform_open_issue(["nothing"])
        self.assertEqual(out["platforms"]["gitee"], "ok")
        self.assertEqual(out["results"], [])


if __name__ == "__main__":
    unittest.main(verbosity=2)
