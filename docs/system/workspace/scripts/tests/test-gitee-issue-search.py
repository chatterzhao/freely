#!/usr/bin/env python3
"""Contract tests for the Gitee server-side keyword search primitive.

raw-20261208T060346Z:
  * `gitee-issue.py search` -> GET /search/issues with SEPARATE repo/state params,
    bare-list parsing, STDOUT pure JSON.
  * `GiteeHandler.search_issues` -> delegate to `search`, normalized unified fields.
  * `GiteeHandler.search_raw_issue` -> server-side keyword search + identity-title
    validation, NO 20-page enumeration, fail-closed on read failure.
  * no regression to `list` / `get` CLI.
"""
import argparse
import importlib.util
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[5]
SCRIPTS = ROOT / "docs" / "system" / "workspace" / "scripts"
sys.path.insert(0, str(SCRIPTS / "runtime"))
sys.path.insert(0, str(SCRIPTS / "sync"))


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


gi = _load("gitee_issue_search_under_test", SCRIPTS / "runtime" / "gitee-issue.py")
pa = _load("platform_adapter_search_under_test", SCRIPTS / "sync" / "platform-adapter.py")

RAW_KEY = "20261208T060346Z"
TARGET_TITLE = f"[RAW-{RAW_KEY}] feat: server-side keyword search"


class FakeResult:
    def __init__(self, payload=None, *, returncode=0, stdout=None, stderr=""):
        self.returncode = returncode
        self.stdout = stdout if stdout is not None else json.dumps(
            payload if payload is not None else []
        )
        self.stderr = stderr


class GiteeIssueSearchCliTests(unittest.TestCase):
    """The `search` subcommand's wire contract."""

    def setUp(self):
        self._saved_detect = gi.detect_repo
        self._saved_api = gi.api_request
        self.calls = []
        self.payload = []

        gi.detect_repo = lambda explicit: explicit or "zhaoquan/freely"

        def fake_api(**kwargs):
            self.calls.append(kwargs)
            return self.payload

        gi.api_request = fake_api

    def tearDown(self):
        gi.detect_repo = self._saved_detect
        gi.api_request = self._saved_api

    def _args(self, **overrides):
        values = {
            "repo": None,
            "q": "wt-create",
            "state": "open",
            "page": "1",
            "per_page": "20",
            "labels": None,
        }
        values.update(overrides)
        return argparse.Namespace(**values)

    def test_search_calls_search_endpoint_with_separate_repo_and_state(self):
        gi.cmd_search(self._args())
        self.assertEqual(len(self.calls), 1, "search must issue exactly one API read")
        call = self.calls[0]
        self.assertEqual(call["method"], "GET")
        self.assertEqual(call["path"], "/search/issues")
        query = call["query"]
        self.assertEqual(query["repo"], "zhaoquan/freely")
        self.assertEqual(query["state"], "open")
        self.assertEqual(query["q"], "wt-create")
        # repo and state must be separate params, not q qualifiers (#issue evaluation).
        self.assertNotIn("repo:", query["q"])
        self.assertNotIn("is:open", query["q"])

    def test_search_keeps_keyword_and_optional_label_qualifier_in_q(self):
        gi.cmd_search(self._args(q=f"raw-{RAW_KEY}", labels="type:feature"))
        query = self.calls[0]["query"]
        self.assertIn(f"raw-{RAW_KEY}", query["q"])
        self.assertIn("label:", query["q"])
        self.assertNotIn("labels", query)

    def test_search_forwards_pagination_params(self):
        gi.cmd_search(self._args(page="2", per_page="50"))
        query = self.calls[0]["query"]
        self.assertEqual(query["page"], "2")
        self.assertEqual(query["per_page"], "50")

    def test_search_accepts_closed_state(self):
        gi.cmd_search(self._args(state="closed"))
        self.assertEqual(self.calls[0]["query"]["state"], "closed")

    def test_search_passes_through_bare_list(self):
        self.payload = [{"number": 1, "title": "one"}, {"number": 2, "title": "two"}]
        self.assertEqual(gi.cmd_search(self._args()), self.payload)

    def test_search_rejects_wrapped_payload_fail_closed(self):
        # GitHub-style {items,total_count} must NOT be silently unwrapped: a
        # shape change on the server is a read failure, not an empty result.
        self.payload = {"items": [], "total_count": 0}
        with self.assertRaises(SystemExit):
            gi.cmd_search(self._args())

    def test_parser_exposes_search_and_global_repo_normalization(self):
        parser = gi.build_parser()
        argv = gi.normalize_global_repo_arg(
            ["search", "--q", "kw", "--repo", "o/r"]
        )
        args = parser.parse_args(argv)
        self.assertEqual(args.command, "search")
        self.assertEqual(args.q, "kw")
        self.assertEqual(args.repo, "o/r")
        self.assertEqual(args.state, "open")

    def test_list_and_get_contract_does_not_regress(self):
        parser = gi.build_parser()
        list_args = parser.parse_args(
            gi.normalize_global_repo_arg(["--repo", "o/r", "list", "--state", "all"])
        )
        get_args = parser.parse_args(
            gi.normalize_global_repo_arg(["--repo", "o/r", "get", "123"])
        )
        self.assertEqual(list_args.command, "list")
        self.assertEqual(get_args.command, "get")
        self.assertEqual(get_args.number, "123")

        gi.cmd_list(argparse.Namespace(
            repo="o/r", state="open", page=1, per_page=20,
            labels=None, sort=None, direction=None,
        ))
        self.assertEqual(self.calls[-1]["path"], "/repos/o/r/issues")
        self.assertEqual(self.calls[-1]["query"]["state"], "open")


class GiteeHandlerSearchTests(unittest.TestCase):
    """Adapter-level delegation, unified fields and fail-closed semantics."""

    def setUp(self):
        self.handler = pa.GiteeHandler()
        self.handler._repo = lambda: "zhaoquan/freely"
        self.calls = []

    def _run(self, payload=None, *, returncode=0, stdout=None):
        def fake(*args):
            self.calls.append(args)
            return FakeResult(payload=payload, returncode=returncode, stdout=stdout)

        return fake

    def test_search_issues_delegates_once_and_normalizes_fields(self):
        self.handler._run = self._run([{
            "number": "IL1",
            "title": TARGET_TITLE,
            "html_url": "https://gitee.com/zhaoquan/freely/issues/IL1",
            "state": "open",
            "repo": "zhaoquan/freely",
        }])
        result = self.handler.search_issues("wt-create")
        self.assertEqual(len(self.calls), 1)
        self.assertEqual(self.calls[0], ("search", "--q", "wt-create", "--state", "open"))
        self.assertIsInstance(result, list)
        self.assertEqual(len(result), 1)
        item = result[0]
        self.assertEqual(
            set(item), {"number", "title", "url", "state", "repo"},
            "unified result fields must be number/title/url/state/repo",
        )
        self.assertEqual(item["number"], "IL1")
        self.assertEqual(item["title"], TARGET_TITLE)
        self.assertEqual(item["url"], "https://gitee.com/zhaoquan/freely/issues/IL1")
        self.assertEqual(item["state"], "OPEN")
        self.assertEqual(item["repo"], "zhaoquan/freely")

    def test_search_issues_does_not_paginate_unbounded(self):
        # A large server-side result set must be handled in one read; the
        # adapter must never re-enter a 20-page enumeration loop.
        self.handler._run = self._run(
            [{"number": str(i), "title": f"hit {i}", "state": "open"} for i in range(120)]
        )
        result = self.handler.search_issues("common")
        self.assertEqual(len(result), 120)
        self.assertEqual(len(self.calls), 1, "no unbounded page retries")

    def test_search_issues_fail_closed_on_subprocess_error(self):
        self.handler._run = self._run(returncode=1, stdout="")
        self.assertIsNone(self.handler.search_issues("wt-create"))

    def test_search_issues_fail_closed_on_timeout_empty_stdout(self):
        # A timeout/short-read leaves no payload; that is NOT a confirmed no-hit.
        self.handler._run = self._run(returncode=0, stdout="")
        self.assertIsNone(self.handler.search_issues("wt-create"))

    def test_search_issues_fail_closed_on_invalid_json(self):
        self.handler._run = self._run(stdout="not json")
        self.assertIsNone(self.handler.search_issues("wt-create"))

    def test_search_issues_fail_closed_on_wrapped_payload(self):
        self.handler._run = self._run({"items": [], "total_count": 0})
        self.assertIsNone(self.handler.search_issues("wt-create"))

    def test_search_raw_issue_uses_server_search_not_enumeration(self):
        self.handler._run = self._run([
            {"number": "IL1", "title": TARGET_TITLE, "html_url": "u1", "state": "open"},
            # same keyword in body but NOT a canonical identity title
            {"number": "IL2", "title": f"mentions raw-{RAW_KEY} in body", "html_url": "u2", "state": "open"},
        ])
        found = self.handler.search_raw_issue(RAW_KEY)
        self.assertEqual(len(self.calls), 2, "state=all is invalid on Gitee; open + closed reads")
        self.assertTrue(all(c[0] == "search" for c in self.calls))
        self.assertIn(f"raw-{RAW_KEY}", self.calls[0])
        states = [c[c.index("--state") + 1] for c in self.calls]
        self.assertEqual(states, ["open", "closed"])
        self.assertTrue(
            all(call[0] != "list" for call in self.calls),
            "full enumeration via `list` must be removed",
        )
        matches = (found or {}).get("matches") or []
        self.assertEqual(len(matches), 1)
        self.assertEqual(matches[0]["issue_number"], "IL1")
        self.assertEqual(matches[0]["title"], TARGET_TITLE)

    def test_search_raw_issue_fail_closed_is_not_empty_matches(self):
        self.handler._run = self._run(returncode=1, stdout="")
        self.assertIsNone(
            self.handler.search_raw_issue(RAW_KEY),
            "read failure must be unknown (None), not a confirmed no-hit",
        )

    def test_search_raw_issue_confirmed_no_hit_is_empty_matches(self):
        self.handler._run = self._run([])
        found = self.handler.search_raw_issue(RAW_KEY)
        self.assertEqual(found, {"matches": []})
        self.assertEqual(self.calls[0][0], "search")


if __name__ == "__main__":
    unittest.main(verbosity=2)
