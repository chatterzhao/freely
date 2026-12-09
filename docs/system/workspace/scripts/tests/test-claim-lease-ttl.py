#!/usr/bin/env python3
"""Regression: doing claims carry a lease (TTL + heartbeat) and expire safely."""
import importlib.util
import json
import os
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[5]
MOD = ROOT / "docs/system/workspace/scripts/sync/platform-adapter.py"
spec = importlib.util.spec_from_file_location("pa", MOD)
pa = importlib.util.module_from_spec(spec)
spec.loader.exec_module(pa)


def _now_iso(delta_minutes=0):
    return (datetime.now(timezone.utc) + timedelta(minutes=delta_minutes)).isoformat()


class ClaimLeaseTests(unittest.TestCase):
    def setUp(self):
        self.td = tempfile.TemporaryDirectory(prefix="freely-lease-")
        self.root = Path(self.td.name)
        (self.root / ".freely/doing-claims").mkdir(parents=True)
        self.env = mock.patch.dict(os.environ, {"FREELY_PROJECT_ROOT": str(self.root),
                                                "CODEBUDDY_SESSION_ID": "session-B"})
        self.env.start()
        self.key = "20261208T134959Z"

    def tearDown(self):
        self.env.stop()
        self.td.cleanup()

    def test_write_ownership_records_lease_fields(self):
        rec = pa.write_local_ownership(self.key, session="session-A", device="device-A")
        self.assertIn("harness", rec)
        self.assertIn("heartbeat_at", rec)
        self.assertIn("lease_expires_at", rec)
        self.assertGreater(rec["lease_expires_at"], rec["heartbeat_at"])

    def test_claim_is_expired(self):
        fresh = {"heartbeat_at": _now_iso(0), "updated_at": _now_iso(0)}
        stale = {"heartbeat_at": _now_iso(-120), "updated_at": _now_iso(-120)}
        self.assertFalse(pa.claim_is_expired(fresh))
        self.assertTrue(pa.claim_is_expired(stale))

    def test_expired_foreign_claim_can_be_taken_over(self):
        (self.root / ".freely/doing-claims" / (self.key + ".json")).write_text(
            json.dumps({"raw_key": self.key, "session": "session-A", "device": "device-A",
                        "heartbeat_at": _now_iso(-120), "updated_at": _now_iso(-120)}),
            encoding="utf-8")
        status = {"holders": [], "local": pa.read_local_ownership(self.key)}
        with mock.patch.object(pa, "doing_status", return_value=status), \
             mock.patch.object(pa, "claim_doing",
                               return_value={"acquired": True, "holders": []}):
            result, rc = pa.wt_claim_decision(self.key)
        self.assertEqual(rc, 0, result)
        self.assertIn(result["decision"], ("acquired", "takeover"))

    def test_fresh_foreign_claim_still_blocks(self):
        (self.root / ".freely/doing-claims" / (self.key + ".json")).write_text(
            json.dumps({"raw_key": self.key, "session": "session-A",
                        "heartbeat_at": _now_iso(0), "updated_at": _now_iso(0)}),
            encoding="utf-8")
        status = {"holders": [], "local": pa.read_local_ownership(self.key)}
        with mock.patch.object(pa, "doing_status", return_value=status):
            result, rc = pa.wt_claim_decision(self.key)
        self.assertEqual(rc, 3, result)


if __name__ == "__main__":
    unittest.main()
