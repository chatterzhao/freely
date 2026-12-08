#!/usr/bin/env python3
"""Regression: GitHub CLI reads must request machine-readable output.

raw-20261208T105122Z: with FORCE_COLOR/CLICOLOR_FORCE set, `gh --json`
emits ANSI escapes and json.loads fails, which used to be swallowed as None
("transport unavailable"). The adapter must force plain output at the
subprocess boundary.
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

TARGET_KEY = "20261208T105122Z"
TARGET_TITLE = f"[RAW-{TARGET_KEY}] fix: target"


class FakeResult:
    def __init__(self, payload, returncode=0):
        self.returncode = returncode
        self.stdout = json.dumps(payload)
        self.stderr = ""


class GithubPlainOutputTests(unittest.TestCase):
    def setUp(self):
        self.handler = pa.GitHubHandler()
        self.handler._repo = lambda: "chatterzhao/freely"
        self.captured = []

    def _run_text(self, args, **kwargs):
        self.captured.append((args, kwargs))
        return FakeResult([{"number": "5034", "title": TARGET_TITLE,
                            "url": "https://github.com/chatterzhao/freely/issues/5034"}])

    def test_gh_search_disables_color_env(self):
        original = pa.run_text
        pa.run_text = self._run_text
        try:
            found = self.handler.search_raw_issue(TARGET_KEY)
        finally:
            pa.run_text = original
        self.assertIsInstance(found, dict, "search must not degrade to None")
        self.assertEqual(found.get("issue_number"), "5034")
        self.assertTrue(self.captured, "gh must be called")
        env = self.captured[0][1].get("env") or {}
        self.assertEqual(env.get("NO_COLOR"), "1")
        self.assertEqual(env.get("CLICOLOR"), "0")
        self.assertEqual(env.get("CLICOLOR_FORCE"), "0")
        self.assertEqual(env.get("GH_FORCE_TTY"), "0")

    def _run_text_dict(self, args, **kwargs):
        self.captured.append((args, kwargs))
        return FakeResult({"title": TARGET_TITLE, "body": "", "createdAt": "",
                           "updatedAt": "", "labels": [], "state": "OPEN",
                           "comments": []})

    def test_gh_fetch_issue_disables_color_env(self):
        original = pa.run_text
        pa.run_text = self._run_text_dict
        try:
            data = self.handler.fetch_issue("5034")
        finally:
            pa.run_text = original
        self.assertEqual(data.get("title"), TARGET_TITLE)
        self.assertTrue(self.captured, "gh issue view must be called")
        env = self.captured[0][1].get("env") or {}
        self.assertEqual(env.get("NO_COLOR"), "1")
        self.assertEqual(env.get("CLICOLOR_FORCE"), "0")

    def test_gh_rest_fallback_disables_color_env(self):
        original = pa.run_text
        pa.run_text = self._run_text
        try:
            self.handler._search_raw_issue_via_rest(TARGET_KEY, "chatterzhao/freely")
        finally:
            pa.run_text = original
        self.assertTrue(self.captured, "REST fallback must call gh api")
        env = self.captured[0][1].get("env") or {}
        self.assertEqual(env.get("NO_COLOR"), "1")
        self.assertEqual(env.get("CLICOLOR_FORCE"), "0")


    def test_run_text_wrapper_injects_plain_env_for_gh(self):
        original = pa._run_text_raw
        captured = {}

        def fake(args, **kwargs):
            captured["args"] = args
            captured["kwargs"] = kwargs
            return FakeResult([])

        pa._run_text_raw = fake
        try:
            pa.run_text(["gh", "issue", "list"], capture_output=True, text=True)
        finally:
            pa._run_text_raw = original
        env = captured["kwargs"].get("env") or {}
        self.assertEqual(env.get("NO_COLOR"), "1")
        self.assertEqual(env.get("CLICOLOR_FORCE"), "0")

    def test_github_credential_write_env_disables_color(self):
        gc_path = ROOT / "docs/system/workspace/scripts/sync/github_credential.py"
        spec = importlib.util.spec_from_file_location("github_credential", gc_path)
        gc = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(gc)
        env = gc._env_for(gc.Candidate(source="test", env={}))
        self.assertEqual(env.get("NO_COLOR"), "1")
        self.assertEqual(env.get("CLICOLOR_FORCE"), "0")


if __name__ == "__main__":
    unittest.main()
