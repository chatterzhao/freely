#!/usr/bin/env python3
"""Contract tests for raw-20261208T105104Z: gitee search must not send state=all.

Gitee v5 GET /search/issues rejects state=all with HTTP 400, which made
GiteeHandler.search_raw_issue return {} and blocked wt-create --source platform.

Desired contract:
  * two server-side reads: state=open and state=closed (never all);
  * results merged and filtered by canonical identity title;
  * any read failure -> None (unknown), never a fabricated absence;
  * two confirmed empty reads -> {"matches": []}.
"""
import importlib.util
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[5]
PA_PATH = ROOT / "docs/system/workspace/scripts/sync/platform-adapter.py"
_spec = importlib.util.spec_from_file_location("platform_adapter_state_fix", PA_PATH)
pa = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(pa)

RAW_KEY = "20261208T105104Z"
IDENTITY_TITLE = f"[RAW-{RAW_KEY}] fix: gitee search state=all 修复"


class FakeResult:
    def __init__(self, payload=None, *, returncode=0, stdout=None, stderr=""):
        self.returncode = returncode
        self.stdout = stdout if stdout is not None else json.dumps(
            payload if payload is not None else []
        )
        self.stderr = stderr


class GiteeSearchStateTests(unittest.TestCase):
    def setUp(self):
        self.handler = pa.GiteeHandler()
        self.handler._repo = lambda: "zhaoquan/freely"
        self.calls = []

    def _queue(self, *results):
        it = iter(results)

        def fake(*args):
            self.calls.append(args)
            return next(it)

        self.handler._run = fake

    def _issue(self, number, title, state="open"):
        return {"number": number, "title": title,
                "html_url": f"https://gitee.com/zhaoquan/freely/issues/{number}",
                "state": state}

    def test_AT001_uses_open_and_closed_not_all(self):
        """AT-001: exactly two reads, state in {open, closed}, never all."""
        self._queue(FakeResult([self._issue("IL1", IDENTITY_TITLE)]),
                    FakeResult([]))
        self.handler.search_raw_issue(RAW_KEY)
        states = [c[c.index("--state") + 1] for c in self.calls]
        self.assertEqual(len(self.calls), 2, f"expected 2 reads, got {self.calls}")
        self.assertEqual(states, ["open", "closed"], states)
        self.assertNotIn("all", states)

    def test_AT002_read_failure_is_unknown_not_absence(self):
        """AT-002: a failed read must yield None, never {'matches': []}."""
        self._queue(FakeResult([]), FakeResult(returncode=1, stdout=""))
        result = self.handler.search_raw_issue(RAW_KEY)
        self.assertIsNone(result, "read failure must stay unknown (None)")

    def test_AT003_closed_identity_issue_is_merged(self):
        """AT-003: identity-title issue from closed search is merged."""
        self._queue(FakeResult([]),
                    FakeResult([self._issue("IL2", IDENTITY_TITLE, state="closed")]))
        found = self.handler.search_raw_issue(RAW_KEY)
        matches = (found or {}).get("matches") or []
        self.assertEqual([m["issue_number"] for m in matches], ["IL2"])
        self.assertEqual(len(self.calls), 2)

    def test_AT003_confirmed_empty_is_empty_matches(self):
        self._queue(FakeResult([]), FakeResult([]))
        self.assertEqual(self.handler.search_raw_issue(RAW_KEY), {"matches": []})

    def test_AT003_body_reference_not_identity(self):
        self._queue(
            FakeResult([self._issue("IL3", f"mentions raw-{RAW_KEY} in body")]),
            FakeResult([]),
        )
        found = self.handler.search_raw_issue(RAW_KEY)
        self.assertEqual((found or {}).get("matches"), [])


if __name__ == "__main__":
    unittest.main(verbosity=2)
