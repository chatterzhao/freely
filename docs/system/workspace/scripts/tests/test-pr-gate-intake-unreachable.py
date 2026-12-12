#!/usr/bin/env python3
"""AT-001/002: PR gate must not treat an unreadable platform as "no PR".

raw-20261210T135411Z: with gitee primary and github intake unreachable,
`platform-adapter pr-open-check` correctly reports UNKNOWN (exit 1), but the
merge gate collapsed that into "no open PR found" and blocked a fully verified
merge. This test pins the explicit decision contract and the fail-closed
adapter behaviour it relies on.
"""
from __future__ import annotations

import importlib.util
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[5]
DEC = ROOT / "docs/system/workspace/scripts/worktree/pr_gate_decision.py"
ADAPTER = ROOT / "docs/system/workspace/scripts/sync/platform-adapter.py"


def _load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


dec = _load("pr_gate_decision_under_test", DEC)
pa = _load("platform_adapter_under_test", ADAPTER)


class PrGateIntakeUnreachableTest(unittest.TestCase):
    def test_01_decision_contract(self) -> None:
        """AT-001: exit 1 is debt-continue, exit 2 is the only hard block."""
        self.assertEqual(dec.decide(0, True), "pass")
        self.assertEqual(dec.decide(2, False), "block_no_pr")
        self.assertEqual(dec.decide(1, False), "debt_continue")
        self.assertEqual(dec.decide(3, False), "debt_continue")

    def test_02_adapter_reports_unknown_not_absence(self) -> None:
        """AT-002: a failing lister never becomes 'no PR'."""
        def failing(platform):
            raise RuntimeError("intake timeout")

        result = pa.pr_open_check("fix/raw-20261210T135411Z-x",
                                  platforms=["github", "gitee"], lister=failing)
        self.assertFalse(result["found"])
        self.assertTrue(result["error"], "read failure must be reported as debt")
        self.assertFalse(result["health"]["github"]["ok"])
        self.assertFalse(result["health"]["gitee"]["ok"])

    def test_03_readable_primary_wins_even_if_intake_fails(self) -> None:
        """AT-003: gitee OPEN PR is found while github is unreadable."""
        def mixed(platform):
            if platform == "github":
                raise RuntimeError("intake timeout")
            return [{"head_ref": "fix/raw-20261210T135411Z-x", "state": "OPEN",
                     "number": "335", "url": "https://gitee.com/zhaoquan/freely/pulls/335"}]

        result = pa.pr_open_check("fix/raw-20261210T135411Z-x",
                                  platforms=["gitee", "github"], lister=mixed)
        self.assertTrue(result["found"])
        self.assertEqual(result["matches"][0]["platform"], "gitee")
        self.assertEqual(result["matches"][0]["number"], "335")


if __name__ == "__main__":
    unittest.main(verbosity=2)
