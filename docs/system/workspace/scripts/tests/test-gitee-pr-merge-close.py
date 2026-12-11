#!/usr/bin/env python3
"""Regression: gitee PR merge/close are real v5 API writes, not silent skipped.

raw-20261211T141830Z: GiteeHandler.merge_pr/close_pr returned
{"status":"skipped","error":"...not yet implemented"} so the primary-platform
PR stayed open forever after merge. Now they call PUT/PATCH /pulls/{n}.
"""
import importlib.util
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[5]
PA_PATH = ROOT / "docs/system/workspace/scripts/sync/platform-adapter.py"
_spec = importlib.util.spec_from_file_location("platform_adapter", PA_PATH)
pa = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(pa)


class FakeWrite:
    def __init__(self, ok=True, result=None):
        self.ok = ok
        self.result = result if result is not None else {"state": "closed"}
        self.receipt = {"transport": "rest"}


class GiteePRWriteTests(unittest.TestCase):
    def setUp(self):
        self.handler = pa.GiteeHandler()
        self.handler._repo = lambda: "zhaoquan/freely"
        self.calls = []

    def _stub(self, ok=True):
        def fake(method, path, payload=None, timeout=None):
            self.calls.append((method, path, payload))
            if not ok:
                raise RuntimeError("Gitee API 404: not found")
            return (200, {"state": "closed"})
        self.handler._api = fake

    def test_merge_pr_uses_put_pulls_merge_not_skipped(self):
        self._stub()
        result = self.handler.merge_pr("123")
        self.assertEqual(result["status"], "merged")
        self.assertNotEqual(result.get("error"), "gitee PR merge via API not yet implemented")
        method, endpoint, payload = self.calls[0]
        self.assertEqual(method, "PUT")
        self.assertEqual(endpoint, "/pulls/123/merge")
        self.assertEqual(payload, {"merge_method": "squash"})

    def test_close_pr_uses_patch_pulls_not_skipped(self):
        self._stub()
        result = self.handler.close_pr("123")
        self.assertEqual(result["status"], "closed")
        method, endpoint, payload = self.calls[0]
        self.assertEqual(method, "PATCH")
        self.assertEqual(endpoint, "/pulls/123")
        self.assertEqual(payload, {"state": "closed"})

    def test_write_failure_is_error_not_silent_success(self):
        self._stub(ok=False)
        self.assertEqual(self.handler.close_pr("999")["status"], "error")
        self.assertEqual(self.handler.merge_pr("999")["status"], "error")

    def test_no_repo_is_error(self):
        self.handler._repo = lambda: ""
        self.assertEqual(self.handler.close_pr("1")["status"], "error")
        self.assertEqual(self.handler.merge_pr("1")["status"], "error")


if __name__ == "__main__":
    unittest.main()
