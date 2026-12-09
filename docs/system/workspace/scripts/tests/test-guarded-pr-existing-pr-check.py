#!/usr/bin/env python3
"""RED/GREEN tests for raw-key based existing-PR guard (raw-20261209T023737Z).

Covers:
  - pr_lifecycle.assess_existing_prs  (ownership via commit ancestry)
  - pr_lifecycle.render_existing_pr_guidance  (guidance text, same source as decision)
  - platform_adapter.extract_raw_key
  - platform_adapter.existing_pr_gate (read failure => unknown/fail-closed; others => block)
"""
import importlib.util
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[5]
LIFECYCLE = ROOT / "docs/system/workspace/scripts/sync/pr_lifecycle.py"
ADAPTER = ROOT / "docs/system/workspace/scripts/sync/platform-adapter.py"


def load_lifecycle():
    spec = importlib.util.spec_from_file_location("pr_lifecycle", LIFECYCLE)
    module = importlib.util.module_from_spec(spec)
    sys.modules["pr_lifecycle"] = module
    spec.loader.exec_module(module)
    return module


def load_adapter():
    # guarded_pr_update / existing_pr_gate do `from pr_lifecycle import ...`;
    # make the sibling module importable by name.
    sync_dir = str(LIFECYCLE.parent)
    if sync_dir not in sys.path:
        sys.path.insert(0, sync_dir)
    load_lifecycle()
    spec = importlib.util.spec_from_file_location("platform_adapter", ADAPTER)
    module = importlib.util.module_from_spec(spec)
    sys.modules["platform_adapter"] = module
    spec.loader.exec_module(module)
    return module


OTHERS_PR = {
    "platform": "gitee",
    "number": "100",
    "state": "open",
    "head_ref": "fix/raw-20261209T023737Z-someone-else-slug",
    "head_sha": "abc123def456",
    "url": "https://gitee.com/zhaoquan/freely/pulls/100",
    "merged": False,
}


class TestAssessExistingPrs(unittest.TestCase):
    def setUp(self):
        self.lc = load_lifecycle()

    def test_others_block(self):
        """AT-001: a foreign (non-ancestor) PR with same raw key blocks."""
        self.assertTrue(hasattr(self.lc, "assess_existing_prs"))
        res = self.lc.assess_existing_prs("localhead", [OTHERS_PR], lambda a, b: False)
        self.assertEqual(res["decision"], "block")
        self.assertEqual(len(res["others"]), 1)
        self.assertEqual(res["others"][0]["number"], "100")
        guidance = self.lc.render_existing_pr_guidance("20261209T023737Z", res["others"])
        self.assertIn("100", guidance)
        self.assertIn("abc123def456", guidance)
        self.assertIn("wt-close", guidance)
        self.assertIn("feedback", guidance)

    def test_diverged_guidance(self):
        """AT-002: guidance carries both disposal branches (same source as decision)."""
        guidance = self.lc.render_existing_pr_guidance("20261209T023737Z", [OTHERS_PR])
        self.assertIn("discard-unmerged", guidance)
        self.assertIn("feedback --kind fix", guidance)
        self.assertIn("raw-20261209T023737Z", guidance)

    def test_ownership(self):
        """AT-003: ancestor PR => mine/proceed; non-ancestor => others/block."""
        mine = self.lc.assess_existing_prs("localhead", [OTHERS_PR], lambda a, b: True)
        self.assertEqual(mine["decision"], "proceed")
        self.assertEqual(len(mine["mine"]), 1)
        self.assertEqual(len(mine["others"]), 0)

        others = self.lc.assess_existing_prs("localhead", [OTHERS_PR], lambda a, b: False)
        self.assertEqual(others["decision"], "block")
        self.assertEqual(len(others["others"]), 1)

        empty = self.lc.assess_existing_prs("localhead", [], lambda a, b: False)
        self.assertEqual(empty["decision"], "proceed")


class TestExistingPrGate(unittest.TestCase):
    def setUp(self):
        self.ad = load_adapter()

    def test_extract_raw_key(self):
        self.assertEqual(
            self.ad.extract_raw_key("fix/raw-20261209T023737Z-pr-existing-pr-key-guard"),
            "20261209T023737Z",
        )
        self.assertEqual(self.ad.extract_raw_key("feature/raw-20260101T000000Z-x"), "20260101T000000Z")
        self.assertIsNone(self.ad.extract_raw_key("develop"))

    def test_read_failure(self):
        """AT-004: platform read failure => unknown/fail-closed, never 'no PR'."""
        def fake_finder(raw_key, platforms):
            return {"ok": False, "error": "gitee: network down", "matches": [],
                    "platform_health": {"gitee": {"ok": False, "error": "network down"}}}

        res = self.ad.existing_pr_gate(
            "fix/raw-20261209T023737Z-x", "localhead", ["gitee"],
            is_ancestor=lambda a, b: False, finder=fake_finder,
        )
        self.assertEqual(res["decision"], "unknown")
        self.assertNotEqual(res["decision"], "proceed")
        self.assertIn("network down", str(res.get("error", "")))

    def test_others_block_via_gate(self):
        def fake_finder(raw_key, platforms):
            return {"ok": True, "error": "", "matches": [OTHERS_PR], "platform_health": {}}

        res = self.ad.existing_pr_gate(
            "fix/raw-20261209T023737Z-x", "localhead", ["gitee"],
            is_ancestor=lambda a, b: False, finder=fake_finder,
        )
        self.assertEqual(res["decision"], "block")
        self.assertIn("discard-unmerged", res.get("guidance", ""))

    def test_no_match_proceed(self):
        def fake_finder(raw_key, platforms):
            return {"ok": True, "error": "", "matches": [], "platform_health": {}}

        res = self.ad.existing_pr_gate(
            "fix/raw-20261209T023737Z-x", "localhead", ["gitee"],
            is_ancestor=lambda a, b: False, finder=fake_finder,
        )
        self.assertEqual(res["decision"], "proceed")


if __name__ == "__main__":
    unittest.main(verbosity=2)
