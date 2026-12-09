#!/usr/bin/env python3
"""Contract tests for raw-20261208T110554Z: platform state projection.

The local replica projection must use `platform_state` (the platform mirror
field), falling back to `phase_state` only for legacy docs. Using phase_state
as the platform state made an absorbed raw with an OPEN platform replica look
permanently divergent, deadlocking pr-create against the closeout gate.
"""
import importlib.util
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[5]
GATE = ROOT / "docs/system/workspace/scripts/lifecycle/raw-reconciliation-gate.py"
_spec = importlib.util.spec_from_file_location("raw_reconciliation_gate_under_test", GATE)
mod = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(mod)

KEY = "20261208T110554Z"


def write_raw(tmp: Path, *, phase="absorbed", platform_state="open") -> Path:
    d = tmp / f"raw-{KEY}"
    d.mkdir(parents=True, exist_ok=True)
    lines = ["---", "schema_version: '1'", f"local_id: raw-{KEY}", f"phase_state: {phase}"]
    if platform_state is not None:
        lines.append(f"platform_state: {platform_state}")
    lines += ["---", "", f"# fix: raw state projection {KEY}", "", "body", ""]
    p = d / "issue.md"
    p.write_text("\n".join(lines), encoding="utf-8")
    return p


class RawStateProjectionTests(unittest.TestCase):
    def test_AT001_platform_state_used_for_projection(self):
        with tempfile.TemporaryDirectory() as td:
            p = write_raw(Path(td), platform_state="open")
            rec = mod._local_record(p, KEY)
            self.assertEqual(rec["state"], "open",
                             "platform_state must drive the platform state projection")

    def test_AT001_legacy_falls_back_to_phase_state(self):
        with tempfile.TemporaryDirectory() as td:
            p = write_raw(Path(td), platform_state=None)
            rec = mod._local_record(p, KEY)
            self.assertEqual(rec["state"], "absorbed")

    def test_AT002_absorbed_open_is_not_divergent(self):
        with tempfile.TemporaryDirectory() as td:
            p = write_raw(Path(td), phase="absorbed", platform_state="open")
            local = mod._local_record(p, KEY)
            replica = {
                "status": "ok",
                "raw_key": KEY,
                "title": f"fix: raw state projection {KEY}",
                "body": "body",
                "state": "open",
                "labels": [],
                "comments": [],
            }
            out = mod.reconcile(raw_key=KEY, configured_platforms=("github",),
                                replicas={"github": replica}, local=local,
                                allow_degraded=False)
            self.assertTrue(out["ok"], out)
            self.assertEqual(out["decision"], "allow")

    def test_AT003_platform_fact_still_blocks(self):
        with tempfile.TemporaryDirectory() as td:
            p = write_raw(Path(td), phase="absorbed", platform_state="open")
            local = mod._local_record(p, KEY)
            replica = {
                "status": "ok", "raw_key": KEY,
                "title": f"fix: raw state projection {KEY}",
                "body": "body", "state": "closed", "labels": [], "comments": [],
            }
            out = mod.reconcile(raw_key=KEY, configured_platforms=("github",),
                                replicas={"github": replica}, local=local,
                                allow_degraded=False)
            self.assertFalse(out["ok"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
