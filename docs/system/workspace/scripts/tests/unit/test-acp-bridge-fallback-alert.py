#!/usr/bin/env python3
"""AT-003: fallback emits structured alert (reason + fallback_to) + metric.

RED (fix): current acp-bridge.py only prints a plain stderr warn.
GREEN: structured alert with reason/fallback_to + metric counter.
"""
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[6]
BRIDGE = ROOT / "docs/system/workspace/scripts/runtime/acp-bridge.py"


class TestAcpBridgeFallbackAlert(unittest.TestCase):
    def test_structured_alert_fields(self):
        source = BRIDGE.read_text(encoding="utf-8")
        self.assertIn("fallback_to", source,
                      "fallback alert must name the degraded path (fallback_to)")
        self.assertIn("reason", source,
                      "fallback alert must carry a reason")

    def test_metric_counter(self):
        source = BRIDGE.read_text(encoding="utf-8")
        self.assertIn("acp_fallback", source,
                      "fallback must be counted in a metric (acp_fallback)")


if __name__ == "__main__":
    unittest.main()
