#!/usr/bin/env python3
"""Contract tests for absorbed-pending-close deadlock fix (raw-20261208T112238Z).

RED on baseline: no `--absorbed-pending-close` gate flag, no lane helper,
pr-create Step 0b has no narrow allowance. GREEN after implementation.
"""
from __future__ import annotations

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import windows_test_support as wbs  # noqa: F401 (bash helper required on Windows)

ROOT = Path(__file__).resolve().parents[5]
GATE = ROOT / "docs/system/workspace/scripts/lifecycle/raw-reconciliation-gate.py"
COMMON = ROOT / "docs/system/workspace/scripts/worktree/worktree-common.sh"
PRCREATE = ROOT / "docs/system/workspace/scripts/worktree/pr-create-guarded"


class AbsorbedPendingCloseTests(unittest.TestCase):
    def make_raw(self, proj: Path, phase="absorbed", children=True, committed=False):
        d = proj / "docs/B1-docs/raw-20260101T000000Z"
        d.mkdir(parents=True, exist_ok=True)
        body = (
            "---\nschema_version: '1'\n"
            f"phase_state: {phase}\n"
            "absorbed_into: I-20260101T000000Z-A\n"
            + ("promoted_children:\n  - I-20260101T000000Z-A\n" if children else "promoted_children: []\n")
            + "platform_state: open\ncompleted_at: '2026-01-01T00:00:00Z'\n---\n\n# Title\n"
        )
        (d / "issue.md").write_text(body, encoding="utf-8")
        (d / "brainstorms.md").write_text(
            "## 0. 设计意图审计\n二元决策: continue\n证据: https://example.com\n", encoding="utf-8"
        )
        (d / "candidates.md").write_text("# candidates\n", encoding="utf-8")
        return d

    def test_gate_supports_flag(self):
        r = subprocess.run(
            [sys.executable, str(GATE), "--help"], capture_output=True, text=True, errors="replace", timeout=60
        )
        self.assertIn("--absorbed-pending-close", r.stdout + r.stderr, "gate must expose narrow allowance flag")

    def test_lane_helper_exists(self):
        text = COMMON.read_text(encoding="utf-8")
        self.assertIn("freely_wt_raw_absorbed_pending_close_lane", text)

    def test_prcreate_has_narrow_allowance(self):
        text = PRCREATE.read_text(encoding="utf-8")
        # pr-create delegates the flag to the shared helper (single source of
        # truth) and logs the sync-debt allowance explicitly.
        self.assertIn("freely_wt_raw_absorbed_pending_close_lane", text,
                      "pr-create must consult the narrow allowance lane")
        self.assertIn("absorbed pending platform close", text, "pr-create must log sync-debt allowance")

    def test_flag_skips_local_divergence_only(self):
        """With flag, an absorbed/diverged local is allowed but platform facts still fail."""
        with tempfile.TemporaryDirectory() as td:
            proj = Path(td)
            self.make_raw(proj)
            # no platform_ids -> platform facts (no_configured_platforms) should still block
            r = subprocess.run(
                [sys.executable, str(GATE), "--project", str(proj), "--raw-key", "20260101T000000Z",
                 "--require-local", "--absorbed-pending-close"],
                capture_output=True, text=True, errors="replace", timeout=60,
            )
            # flag skips ONLY local dimension; configured-platforms absence still blocks
            self.assertNotEqual(r.returncode, 0, "platform configuration failure must not be waived")


if __name__ == "__main__":
    unittest.main()
