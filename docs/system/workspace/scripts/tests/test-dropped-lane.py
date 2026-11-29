#!/usr/bin/env python3
"""AT-001 / AT-002 — dropped docs-only closeout lane (raw-20261129T064402Z).

Design intent:
  * `dropped_lane.py` is the single source of truth for the lane verdict.
    `phase_gate.py` must keep exporting the same `GOVERNANCE_DOC_PREFIXES`
    name so `tests/unit/t-phase-gate-01.sh` can still compare it against
    `governance-merge-gate`'s literal whitelist.
  * The replica reconciliation gate must learn one explicit switch,
    `--dropped-docs-only`.  Under it the LOCAL dimension is not compared:
    a dropped closeout document is judgment evidence, not a platform mirror
    (it has no H1 and its body deliberately differs from the original issue).
    Platform-to-platform facts stay fail-closed.
  * The lane flag must be observable in the receipt — a read-only gate may
    not silently change its own criteria.

RED  : `dropped_lane` does not exist; the gate rejects `--dropped-docs-only`.
GREEN: four quadrants classified; three frontmatter spellings parsed; the
       gate accepts the switch and the receipt records lane=... .
"""
from __future__ import annotations

import importlib.util
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[5]
LIFECYCLE = ROOT / "docs/system/workspace/scripts/lifecycle"
LANE_MODULE = LIFECYCLE / "dropped_lane.py"
GATE = LIFECYCLE / "raw-reconciliation-gate.py"
RECON_MODULE = LIFECYCLE / "raw_reconciliation.py"


def load(path: Path, name: str):
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise ImportError(f"cannot load {path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class LaneClassifyTests(unittest.TestCase):
    """AT-001 — four quadrants and frontmatter spellings."""

    def setUp(self):
        self.lane = load(LANE_MODULE, "dropped_lane")

    def test_absorbed_is_allowed_for_any_paths(self):
        lane, message = self.lane.classify("absorbed", ["bin/freely"])
        self.assertEqual(lane, "absorbed")
        self.assertIn("absorbed", message)

    def test_dropped_with_governance_docs_only_is_closeout_lane(self):
        lane, message = self.lane.classify(
            "dropped", ["docs/B1-docs/raw-1/issue.md", "docs/milestones.md"])
        self.assertEqual(lane, "dropped-docs-only")
        self.assertIn("dropped", message)

    def test_dropped_with_code_path_is_denied_and_names_the_file(self):
        lane, message = self.lane.classify(
            "dropped", ["docs/B1-docs/raw-1/issue.md", "bin/freely"])
        self.assertEqual(lane, "deny")
        self.assertIn("bin/freely", message)

    def test_dropped_without_changes_is_denied(self):
        lane, _ = self.lane.classify("dropped", [])
        self.assertEqual(lane, "deny")

    def test_proposed_is_denied(self):
        lane, _ = self.lane.classify("proposed", ["docs/B1-docs/raw-1/issue.md"])
        self.assertEqual(lane, "deny")

    def test_phase_state_parses_three_frontmatter_spellings(self):
        with tempfile.TemporaryDirectory() as td:
            for raw, want in (
                ("phase_state: dropped\n", "dropped"),
                ("phase_state: 'dropped'\n", "dropped"),
                ('phase_state: "dropped"\n', "dropped"),
                ("phase_state:   dropped   \n", "dropped"),
            ):
                issue = Path(td) / "issue.md"
                issue.write_text(f"---\nlocal_id: raw-1\n{raw}---\n\nbody\n",
                                 encoding="utf-8")
                self.assertEqual(self.lane.read_phase_state(issue), want, raw.strip())

    def test_phase_state_missing_returns_empty(self):
        with tempfile.TemporaryDirectory() as td:
            issue = Path(td) / "issue.md"
            issue.write_text("---\nlocal_id: raw-1\n---\n\nbody\n", encoding="utf-8")
            self.assertEqual(self.lane.read_phase_state(issue), "")
            self.assertEqual(self.lane.read_phase_state(Path(td) / "nope.md"), "")

    def test_governance_prefixes_are_exported_for_phase_gate(self):
        """phase_gate must be able to re-export the same tuple."""
        gate = load(ROOT / "docs/system/workspace/scripts/worktree/phase_gate.py",
                    "phase_gate_for_prefixes")
        self.assertEqual(tuple(gate.GOVERNANCE_DOC_PREFIXES),
                         tuple(self.lane.GOVERNANCE_DOC_PREFIXES))


class ReconciliationLaneTests(unittest.TestCase):
    """AT-002 — the gate learns one explicit local-skipping switch."""

    def setUp(self):
        self.gate = load(GATE, "raw_reconciliation_gate")
        self.recon = load(RECON_MODULE, "raw_reconciliation_for_lane")

    def test_local_checks_enabled_only_without_lane(self):
        self.assertTrue(self.gate.local_checks_enabled(True, False))
        self.assertFalse(self.gate.local_checks_enabled(True, True))
        self.assertFalse(self.gate.local_checks_enabled(False, False))

    def test_gate_cli_advertises_the_lane_switch(self):
        result = subprocess.run([sys.executable, str(GATE), "--help"],
                                capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("--dropped-docs-only", result.stdout,
                      "the lane switch must be an explicit, auditable flag")

    def test_lane_skips_local_dimension_but_not_platform_facts(self):
        """local=None is how the gate expresses 'do not compare local'.

        Platform-to-platform divergence must still block — the lane only
        removes the local dimension.
        """
        base = {"raw_key": "raw-20260101T000000Z", "title": "t", "body": "b",
                "state": "CLOSED", "comments": []}
        divergent = {**base, "body": "different body"}
        receipt = self.recon.reconcile(
            raw_key="20260101T000000Z",
            configured_platforms=["github", "gitee"],
            replicas={"github": base, "gitee": divergent},
            local=None,
        )
        self.assertFalse(receipt["ok"])
        codes = {d["code"] for d in receipt["diagnostics"]}
        self.assertIn("content_diverged", codes, "platform facts must still block")
        self.assertNotIn("local", {d.get("scope") for d in receipt["diagnostics"]},
                         "the local dimension must not be observed in lane mode")


if __name__ == "__main__":
    unittest.main(verbosity=2)
