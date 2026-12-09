#!/usr/bin/env python3
"""Contract tests for the Gitee issue-label primitive (raw-20261208T061941Z).

Gitee v5 exposes dedicated atomic label endpoints. This module pins the wire
contract of `gitee-issue.py label` and the JSON-body capability of the shared
`api_request` transport:

  * add     -> POST   /repos/{o}/{r}/issues/{n}/labels   body = ["a","b"]
  * replace -> PUT    /repos/{o}/{r}/issues/{n}/labels   body = ["a","b"]
  * remove  -> DELETE /repos/{o}/{r}/issues/{n}/labels/{name}  (comma batch)
  * list    -> GET    /repos/{o}/{r}/issues/{n}/labels

  * token travels ONLY in the Bearer header, never in the URL
  * `label` is a first-class subcommand (global --repo normalization works)
  * existing list/get/create/update/comment subcommands do not regress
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


gi = _load("gitee_issue_label_under_test", SCRIPTS / "runtime" / "gitee-issue.py")


class FakeResponse:
    status = 200

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False

    def read(self):
        return b"{}"


class LabelsArgs(argparse.Namespace):
    """Minimal namespace matching what build_parser produces for `label`."""


class GiteeIssueLabelCliTests(unittest.TestCase):
    def setUp(self):
        self._saved_detect = gi.detect_repo
        self._saved_api = gi.api_request
        self.calls = []
        gi.detect_repo = lambda explicit: explicit or "zhaoquan/freely"
        gi.api_request = lambda **kwargs: self.calls.append(kwargs) or []

    def tearDown(self):
        gi.detect_repo = self._saved_detect
        gi.api_request = self._saved_api

    def args(self, action, number="IL1", labels=None):
        return LabelsArgs(repo=None, action=action, number=number, labels=labels)

    def test_add_posts_json_array_to_atomic_endpoint(self):
        gi.cmd_label(self.args("add", labels="feat,bug"))
        self.assertEqual(len(self.calls), 1)
        call = self.calls[0]
        self.assertEqual(call["method"], "POST")
        self.assertEqual(call["path"], "/repos/zhaoquan/freely/issues/IL1/labels")
        self.assertEqual(call["json_body"], ["feat", "bug"])
        self.assertTrue(call["auth_required"])

    def test_replace_puts_json_array_to_atomic_endpoint(self):
        gi.cmd_label(self.args("replace", labels="kind/raw"))
        call = self.calls[0]
        self.assertEqual(call["method"], "PUT")
        self.assertEqual(call["path"], "/repos/zhaoquan/freely/issues/IL1/labels")
        self.assertEqual(call["json_body"], ["kind/raw"])

    def test_remove_deletes_single_label_with_encoded_slash(self):
        gi.cmd_label(self.args("remove", labels="kind/raw"))
        call = self.calls[0]
        self.assertEqual(call["method"], "DELETE")
        self.assertEqual(
            call["path"], "/repos/zhaoquan/freely/issues/IL1/labels/kind%2Fraw"
        )

    def test_remove_deletes_comma_separated_batch(self):
        gi.cmd_label(self.args("remove", labels="feat,bug"))
        call = self.calls[0]
        self.assertEqual(call["method"], "DELETE")
        self.assertTrue(call["path"].endswith("/labels/feat,bug"))

    def test_list_gets_labels_collection(self):
        gi.cmd_label(self.args("list"))
        call = self.calls[0]
        self.assertEqual(call["method"], "GET")
        self.assertEqual(call["path"], "/repos/zhaoquan/freely/issues/IL1/labels")

    def test_add_and_replace_require_labels(self):
        with self.assertRaises(SystemExit):
            gi.cmd_label(self.args("add", labels=None))
        with self.assertRaises(SystemExit):
            gi.cmd_label(self.args("replace", labels=None))

    def test_parser_exposes_label_with_global_repo_normalization(self):
        parser = gi.build_parser()
        argv = gi.normalize_global_repo_arg(
            ["label", "add", "IL1", "--labels", "feat", "--repo", "o/r"]
        )
        args = parser.parse_args(argv)
        self.assertEqual(args.command, "label")
        self.assertEqual(args.action, "add")
        self.assertEqual(args.number, "IL1")
        self.assertEqual(args.labels, "feat")
        self.assertEqual(args.repo, "o/r")

    def test_existing_subcommands_do_not_regress(self):
        parser = gi.build_parser()
        for argv, expected in (
            (["list", "--state", "all"], "list"),
            (["get", "IL1"], "get"),
            (["create", "--title", "t"], "create"),
            (["update", "IL1", "--labels", "a"], "update"),
            (["comment", "IL1", "--body", "x"], "comment"),
            (["delete-comment", "1"], "delete-comment"),
            (["close", "IL1"], "close"),
            (["reopen", "IL1"], "reopen"),
            (["delete-branch", "b"], "delete-branch"),
            (["search", "--q", "kw"], "search"),
        ):
            args = parser.parse_args(gi.normalize_global_repo_arg(argv))
            self.assertEqual(args.command, expected, argv)


class GiteeApiRequestJsonBodyTests(unittest.TestCase):
    """The shared transport's Bearer + JSON-body contract."""

    def setUp(self):
        self._saved_access = gi.access_token
        self._saved_urlopen = gi.urllib.request.urlopen
        self._saved_timeout_env = gi.os.environ.get("GITEE_API_TIMEOUT_SECS")
        gi.access_token = lambda required: "tok"
        self.captured = {}

        def fake_urlopen(request, timeout=None):
            self.captured["request"] = request
            self.captured["timeout"] = timeout
            return FakeResponse()

        gi.urllib.request.urlopen = fake_urlopen

    def tearDown(self):
        gi.access_token = self._saved_access
        gi.urllib.request.urlopen = self._saved_urlopen
        if self._saved_timeout_env is None:
            gi.os.environ.pop("GITEE_API_TIMEOUT_SECS", None)
        else:
            gi.os.environ["GITEE_API_TIMEOUT_SECS"] = self._saved_timeout_env

    def test_json_body_uses_json_content_type_and_bearer_header(self):
        gi.api_request(
            method="POST",
            path="/repos/o/r/issues/IL1/labels",
            json_body=["feat", "bug"],
            auth_required=True,
        )
        request = self.captured["request"]
        self.assertEqual(request.get_method(), "POST")
        self.assertEqual(request.get_header("Authorization"), "Bearer tok")
        self.assertEqual(request.get_header("Content-type"), "application/json")
        self.assertEqual(json.loads(request.data.decode("utf-8")), ["feat", "bug"])
        self.assertNotIn("access_token", request.full_url)

    def test_json_body_honours_configurable_timeout(self):
        gi.os.environ["GITEE_API_TIMEOUT_SECS"] = "3.25"
        gi.api_request(
            method="PUT",
            path="/repos/o/r/issues/IL1/labels",
            json_body=["a"],
            auth_required=True,
        )
        self.assertEqual(self.captured["timeout"], 3.25)

    def test_form_body_callers_still_work(self):
        gi.api_request(
            method="POST",
            path="/repos/o/r/issues",
            body={"repo": "r", "title": "t"},
            auth_required=True,
        )
        request = self.captured["request"]
        self.assertEqual(request.get_header("Content-type"), "application/x-www-form-urlencoded")
        self.assertIn(b"title=t", request.data)


if __name__ == "__main__":
    unittest.main(verbosity=2)
