#!/usr/bin/env python3
"""AT-002: SDK unavailable -> fallback allowed; SDK call failure -> loud error.

RED (fix): current acp-bridge.py catches ImportError and falls back silently;
it does NOT distinguish call-time failures with an error code.
GREEN: call failures propagate with explicit error code, no silent fallback.
"""
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[6]
BRIDGE = ROOT / "docs/system/workspace/scripts/runtime/acp-bridge.py"


class TestAcpBridgeFailureClassification(unittest.TestCase):
    def test_distinguishes_unavailable_from_call_failure(self):
        source = BRIDGE.read_text(encoding="utf-8")
        # Must have an explicit notion of call failure distinct from ImportError.
        self.assertIn("call_failure", source,
                      "must classify SDK call failure separately from unavailability")
        self.assertIn("unavailable", source,
                      "must classify SDK unavailability separately")

    def test_call_failure_has_error_code(self):
        source = BRIDGE.read_text(encoding="utf-8")
        self.assertIn("error_code", source,
                      "SDK call failure must carry an explicit error code")
        self.assertNotIn("except ImportError:\n        pass", source,
                         "must not silently swallow failures")


if __name__ == "__main__":
    unittest.main()
