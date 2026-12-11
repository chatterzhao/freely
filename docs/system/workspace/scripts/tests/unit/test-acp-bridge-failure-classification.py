#!/usr/bin/env python3
"""AT-002: SDK unavailable -> fallback allowed; SDK call failure -> loud error.

RED (fix): current acp-bridge.py catches ImportError and falls back silently;
it does NOT distinguish call-time failures with an error code.
GREEN: call failures propagate with explicit error code, no silent fallback.
"""
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[6]
RUNTIME = ROOT / "docs/system/workspace/scripts/runtime"
BRIDGE = RUNTIME / "acp-bridge.py"
# raw-20261211T100443Z: failure classification helpers moved to this module
# so acp-bridge.py stays under its 1000-line budget.
HELPERS = RUNTIME / "acp_failclosed.py"


class TestAcpBridgeFailureClassification(unittest.TestCase):
    def source(self):
        return BRIDGE.read_text(encoding="utf-8") + HELPERS.read_text(encoding="utf-8")

    def test_distinguishes_unavailable_from_call_failure(self):
        source = self.source()
        # Must have an explicit notion of call failure distinct from ImportError.
        self.assertIn("call_failure", source,
                      "must classify SDK call failure separately from unavailability")
        self.assertIn("unavailable", source,
                      "must classify SDK unavailability separately")

    def test_call_failure_has_error_code(self):
        source = self.source()
        self.assertIn("error_code", source,
                      "SDK call failure must carry an explicit error code")
        self.assertNotIn("except ImportError:\n        pass", source,
                         "must not silently swallow failures")


if __name__ == "__main__":
    unittest.main()
