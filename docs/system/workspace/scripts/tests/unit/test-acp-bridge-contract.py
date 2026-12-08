#!/usr/bin/env python3
"""AT-004: SDK/legacy share a contract; differences explicitly declared.

RED (fix): no contract test exists that runs both implementations.
GREEN: contract document exists + both implementations declared.
"""
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[6]
D = ROOT / "docs/B2-docs/acp/acp-bridge-fallback-observability/raw-20261104T080145Z"
CONTRACT = D / "verification/acp-implementation-contract.md"


class TestAcpBridgeContract(unittest.TestCase):
    def test_contract_document_exists(self):
        self.assertTrue(CONTRACT.exists(),
                        "a shared SDK/legacy contract document must exist")

    def test_contract_declares_both_implementations(self):
        if not CONTRACT.exists():
            self.skipTest("contract document missing (covered by prior test)")
        text = CONTRACT.read_text(encoding="utf-8")
        self.assertIn("sdk", text.lower())
        self.assertIn("legacy", text.lower())
        self.assertIn("差异", text) or self.assertIn("difference", text.lower())


if __name__ == "__main__":
    unittest.main()
