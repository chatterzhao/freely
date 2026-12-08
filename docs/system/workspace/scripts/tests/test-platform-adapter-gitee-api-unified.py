#!/usr/bin/env python3
"""Adapter contract tests for unified Gitee v5 API usage (raw-20261208T061941Z).

Pins four behaviours:

  1. `GiteeHandler._api` (PR transport) uses the shared Bearer-header +
     configurable-timeout policy from `gitee-issue.py:request_timeout_secs()`
     instead of a token-in-URL + hardcoded 20s.
  2. `add_label`/`remove_label` use the atomic `label` subcommand, never the
     read-then-full-update race.
  3. `ensure_pr` / `list_open_issues` / `list_open_issue_records` enumeration
     reads use a short, configurable timeout and fail fast (no retries).
  4. The documented capability gap (`merge_pr`/`close_pr` remain `skipped`)
     and existing get/list/create semantics are unchanged.
"""
import importlib.util
import json
import os
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[5]
SCRIPTS = ROOT / "docs" / "system" / "workspace" / "scripts"
PA_PATH = SCRIPTS / "sync" / "platform-adapter.py"
_spec = importlib.util.spec_from_file_location("platform_adapter_api_unified", PA_PATH)
pa = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(pa)


class FakeResponse:
    status = 200

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False

    def read(self):
        return b"{}"


class FakeResult:
    def __init__(self, payload=None, *, returncode=0, stdout=None, stderr=""):
        self.returncode = returncode
        self.stdout = stdout if stdout is not None else json.dumps(
            payload if payload is not None else []
        )
        self.stderr = stderr


class GiteeApiTransportTests(unittest.TestCase):
    def setUp(self):
        self.handler = pa.GiteeHandler()
        self.handler._repo = lambda: "zhaoquan/freely"
        self._saved_value = pa.freely_env_value
        self._saved_urlopen = pa.urllib.request.urlopen
        self._saved_timeout_env = os.environ.get("GITEE_API_TIMEOUT_SECS")
        pa.freely_env_value = lambda *a, **k: "tok"
        self.captured = {}

        def fake_urlopen(request, timeout=None):
            self.captured["request"] = request
            self.captured["timeout"] = timeout
            return FakeResponse()

        pa.urllib.request.urlopen = fake_urlopen

    def tearDown(self):
        pa.freely_env_value = self._saved_value
        pa.urllib.request.urlopen = self._saved_urlopen
        if self._saved_timeout_env is None:
            os.environ.pop("GITEE_API_TIMEOUT_SECS", None)
        else:
            os.environ["GITEE_API_TIMEOUT_SECS"] = self._saved_timeout_env

    def test_api_sends_bearer_header_not_token_in_url(self):
        self.handler._api("GET", "/pulls", {"state": "open"})
        request = self.captured["request"]
        self.assertNotIn("access_token", request.full_url)
        self.assertEqual(request.get_header("Authorization"), "Bearer tok")
        self.assertIn("state=open", request.full_url)

    def test_api_uses_configurable_request_timeout(self):
        os.environ["GITEE_API_TIMEOUT_SECS"] = "4.5"
        self.handler._api("GET", "/pulls", {"state": "open"})
        self.assertEqual(self.captured["timeout"], 4.5)

    def test_api_defaults_to_shared_primitive_timeout(self):
        os.environ.pop("GITEE_API_TIMEOUT_SECS", None)
        self.handler._api("GET", "/pulls", {})
        # The shared primitive (gitee-issue.py) default is 15.0, not the old
        # hardcoded 20s inside _api.
        self.assertEqual(self.captured["timeout"], 15.0)

    def test_api_post_keeps_token_out_of_body_and_url(self):
        self.handler._api("POST", "/pulls", {"head": "b", "base": "develop"})
        request = self.captured["request"]
        self.assertNotIn("access_token", request.full_url)
        self.assertNotIn(b"access_token", request.data)
        self.assertEqual(request.get_header("Authorization"), "Bearer tok")


class GiteeAtomicLabelTests(unittest.TestCase):
    def setUp(self):
        self.handler = pa.GiteeHandler()
        self.handler._repo = lambda: "zhaoquan/freely"
        self.calls = []

    def fake_run(self, payload=None, *, returncode=0):
        def run(*args, **kwargs):
            self.calls.append((args, kwargs))
            return FakeResult(payload=payload, returncode=returncode)

        return run

    def test_add_label_uses_atomic_label_subcommand_only(self):
        self.handler._run = self.fake_run()
        result = self.handler.add_label("IL1", "feat")
        commands = [c[0][0] for c in self.calls]
        self.assertEqual(commands, ["label"], "must be a single atomic write")
        self.assertEqual(self.calls[0][0], ("label", "add", "IL1", "--labels", "feat"))
        self.assertNotIn("get", commands)
        self.assertNotIn("update", commands)
        self.assertEqual(result["status"], "labelled")

    def test_remove_label_uses_atomic_label_subcommand_only(self):
        self.handler._run = self.fake_run()
        result = self.handler.remove_label("IL1", "feat")
        commands = [c[0][0] for c in self.calls]
        self.assertEqual(commands, ["label"])
        self.assertEqual(self.calls[0][0], ("label", "remove", "IL1", "--labels", "feat"))
        self.assertNotIn("update", commands)
        self.assertEqual(result["status"], "unlabelled")

    def test_add_label_reports_error_on_failed_write(self):
        self.handler._run = self.fake_run(returncode=1)
        result = self.handler.add_label("IL1", "feat")
        self.assertEqual(result["status"], "error")
        self.assertEqual(len(self.calls), 1, "no fallback read-modify-write")


class GiteeEnumerationDegradationTests(unittest.TestCase):
    def setUp(self):
        self.handler = pa.GiteeHandler()
        self.handler._repo = lambda: "zhaoquan/freely"
        self.calls = []
        self._saved_enum_env = os.environ.get("GITEE_ENUM_TIMEOUT_SECS")

    def tearDown(self):
        if self._saved_enum_env is None:
            os.environ.pop("GITEE_ENUM_TIMEOUT_SECS", None)
        else:
            os.environ["GITEE_ENUM_TIMEOUT_SECS"] = self._saved_enum_env

    def _recording_run(self, payload, *, returncode=0):
        def run(*args, **kwargs):
            self.calls.append((args, kwargs))
            return FakeResult(payload=payload, returncode=returncode)

        return run

    def test_list_open_issues_uses_short_timeout(self):
        self.handler._run = self._recording_run([])
        self.handler.list_open_issues()
        self.assertEqual(len(self.calls), 1)
        args, kwargs = self.calls[0]
        self.assertEqual(args[0], "list")
        timeout = kwargs.get("timeout")
        self.assertIsNotNone(timeout, "enumeration read must be time-bounded")
        self.assertLessEqual(timeout, 5.0, "enumeration timeout must be short")

    def test_list_open_issues_timeout_is_configurable(self):
        os.environ["GITEE_ENUM_TIMEOUT_SECS"] = "2.0"
        self.handler._run = self._recording_run([])
        self.handler.list_open_issues()
        self.assertEqual(self.calls[0][1].get("timeout"), 2.0)

    def test_list_open_issues_fail_closed_on_read_error(self):
        self.handler._run = self._recording_run([], returncode=1)
        self.assertEqual(self.handler.list_open_issues(), {})
        self.assertEqual(len(self.calls), 1, "no retry on enumeration failure")

    def test_list_open_issue_records_fail_fast(self):
        self.handler._run = self._recording_run([], returncode=1)
        records = self.handler.list_open_issue_records()
        self.assertEqual(records, {})
        self.assertEqual(len(self.calls), 1, "first page failure aborts, no 20-page loop")
        self.assertFalse(self.handler.read_health["ok"])
        self.assertTrue(self.handler.read_health["partial"])

    def test_list_open_issue_records_stops_at_short_page_with_timeout(self):
        self.handler._run = self._recording_run([
            {"number": "IL1", "title": "t", "state": "open"}
        ])
        records = self.handler.list_open_issue_records()
        self.assertEqual(len(records), 1)
        self.assertEqual(len(self.calls), 1)
        self.assertLessEqual(self.calls[0][1].get("timeout"), 5.0)
        self.assertTrue(self.handler.read_health["ok"])

    def test_ensure_pr_uses_short_enumeration_timeout(self):
        enum_calls = []

        def fake_api(method, path, payload=None, timeout=None):
            enum_calls.append((method, path, timeout))
            return 200, []

        self.handler._api = fake_api
        self.handler.create_pr = lambda *a, **k: {"status": "created"}
        self.handler.ensure_pr("feature/x", "develop", "t", "b")
        get_calls = [c for c in enum_calls if c[0] == "GET"]
        self.assertEqual(len(get_calls), 1)
        self.assertLessEqual(get_calls[0][2], 5.0, "PR enumeration must be time-bounded")

    def test_ensure_pr_does_not_create_pr_on_enumeration_failure(self):
        created = []

        def fail_api(method, path, payload=None, timeout=None):
            if method == "GET":
                raise RuntimeError("Gitee API 500: timeout")
            return 200, {}

        self.handler._api = fail_api
        self.handler.create_pr = lambda *a, **k: created.append(a) or {"status": "created"}
        result = self.handler.ensure_pr("feature/x", "develop", "t", "b")
        self.assertEqual(result["status"], "error")
        self.assertEqual(created, [], "read failure must NOT create a duplicate PR")


class GiteeDocumentedGapTests(unittest.TestCase):
    def test_merge_and_close_pr_remain_documented_gaps(self):
        # raw-20261208T061941Z expectation 6: v5 exposes PUT /pulls/{n}/merge,
        # but the raw explicitly requires a documented conclusion, not an
        # unguarded implementation. Pin the current contract so any future
        # change is deliberate.
        handler = pa.GiteeHandler()
        self.assertEqual(handler.merge_pr("1")["status"], "skipped")
        self.assertEqual(handler.close_pr("1")["status"], "skipped")


if __name__ == "__main__":
    unittest.main(verbosity=2)
