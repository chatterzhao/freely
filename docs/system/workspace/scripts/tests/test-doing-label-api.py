#!/usr/bin/env python3
"""AT-001..004: unified doing label API (raw-20261211T073616Z).

RED baseline: no platform-agnostic doing label time API existed; `doing_status`
only returned a bool, takeover could not refresh the platform clock, and no
`doing_since` producer existed for merge_lane.classify_pr.

All cases use injected event streams / readers, so no network or credentials
are required.
"""
from __future__ import annotations

import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[5]
API = ROOT / "docs/system/workspace/scripts/sync/doing_label_api.py"
spec = importlib.util.spec_from_file_location("doing_label_api_under_test", API)
api = importlib.util.module_from_spec(spec)
spec.loader.exec_module(api)


class DoingLabelApiTest(unittest.TestCase):
    def test_01_label_events_and_normalization(self) -> None:
        """AT-001: latest label event wins; both platform formats normalize."""
        events = [
            {"action": "labeled", "label": "doing", "at": "2026-12-11T07:00:00Z"},
            {"action": "unlabeled", "label": "doing", "at": "2026-12-11T08:00:00Z"},
            {"action": "labeled", "label": "doing", "at": "2026-12-11T09:00:00Z"},
        ]
        result = api.doing_label_events(events)
        self.assertTrue(result["has_doing"])
        self.assertEqual(result["labeled_at"], "2026-12-11T09:00:00Z")
        self.assertEqual(result["removed_at"], "2026-12-11T08:00:00Z")

        gitee = api.gitee_operate_log_events([
            {"action": "label", "label": {"name": "doing"}, "created_at": "2026-12-11T07:30:00Z"},
        ])
        self.assertEqual(gitee, [{"action": "labeled", "label": "doing", "at": "2026-12-11T07:30:00Z"}])
        github = api.github_timeline_events([
            {"event": "unlabeled", "label": {"name": "doing"}, "created_at": "2026-12-11T08:30:00Z"},
            {"event": "commented", "body": "noise"},
        ])
        self.assertEqual(len(github), 1)
        self.assertEqual(github[0]["action"], "unlabeled")

    def test_02_read_time_fail_closed_and_target_parity(self) -> None:
        """AT-002: unreadable platform is degraded (never absence); issue/PR share the API."""
        events = [{"event": "labeled", "label": {"name": "doing"}, "created_at": "2026-12-11T07:36:18Z"}]
        issue = api.read_doing_time("github", "5394", target="issue", events=events)
        pr = api.read_doing_time("github", "391", target="pr", events=events)
        self.assertTrue(issue["has_doing"])
        self.assertTrue(pr["has_doing"])
        self.assertEqual(issue["labeled_at"], pr["labeled_at"])

        def _boom(*_args, **_kwargs):
            raise RuntimeError("transport down")

        degraded = api.read_doing_time("gitee", "IL256Y", reader=_boom)
        self.assertTrue(degraded["degraded"])
        self.assertIsNone(degraded["has_doing"])
        self.assertIn("transport down", degraded["reason"])

    def test_03_takeover_refreshes_clock(self) -> None:
        """AT-003: takeover removes then re-adds and writes an auditable record."""
        before = api.doing_label_events([
            {"action": "labeled", "label": "doing", "at": "2026-12-11T07:36:18Z"},
        ])
        plan = api.takeover_plan(before)
        self.assertEqual(plan["steps"], ["release", "claim"])
        self.assertEqual(plan["previous_labeled_at"], "2026-12-11T07:36:18Z")
        self.assertIn("idempotent", plan["reason"])

        with tempfile.TemporaryDirectory(prefix="freely-doing-audit-") as tmp:
            path = api.audit_takeover("20261211T073616Z", {
                "platform": "gitee", "target": "issue", "number": "IL256Y", "reason": "takeover",
            }, project=tmp)
            record = json.loads(path.read_text(encoding="utf-8").strip())
        self.assertEqual(record["action"], "takeover")
        self.assertEqual(record["raw_key"], "20261211T073616Z")

    def test_04_doing_since_producer(self) -> None:
        """AT-004: newest doing timestamp feeds merge_lane; degraded is skipped."""
        status = {"platforms": {
            "gitee": {"doing": True},
            "github": {"doing": True},
        }}
        times = {
            "gitee": {"has_doing": True, "labeled_at": "2026-12-11T07:36:18Z", "degraded": False},
            "github": {"has_doing": True, "labeled_at": "2026-12-11T09:00:00Z", "degraded": False},
        }
        self.assertEqual(api.doing_since(status, times), "2026-12-11T09:00:00Z")
        times["github"]["degraded"] = True
        self.assertEqual(api.doing_since(status, times), "2026-12-11T07:36:18Z")


if __name__ == "__main__":
    unittest.main(verbosity=2)
