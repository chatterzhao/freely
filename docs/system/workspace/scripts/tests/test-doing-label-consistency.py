#!/usr/bin/env python3
"""Regression: doing is a claim label, not a replica-comparison dimension."""
import importlib.util
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[5]
MOD = ROOT / "docs/system/workspace/scripts/lifecycle/raw_reconciliation.py"
spec = importlib.util.spec_from_file_location("raw_reconciliation", MOD)
mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)


class ClaimLabelTests(unittest.TestCase):
    def test_doing_excluded_from_projection(self):
        record = {
            "raw_key": "20261207T070858Z",
            "title": "[RAW-20261207T070858Z] fix: x",
            "body": "## 现象\nbody",
            "state": "OPEN",
            "labels": ["doing", "kind/raw", "severity/p2"],
            "comments": [],
        }
        p = mod.canonical_projection(record)
        self.assertNotIn("doing", p["labels"], p["labels"])
        self.assertIn("kind/raw", p["labels"])

    def test_other_labels_still_compared(self):
        a = {"raw_key": "K", "title": "t", "body": "b", "state": "OPEN", "labels": ["kind/raw", "severity/p2"], "comments": []}
        b = dict(a, labels=["kind/raw", "severity/p1"])
        self.assertNotEqual(mod.canonical_projection(a)["fingerprint"],
                            mod.canonical_projection(b)["fingerprint"])


if __name__ == "__main__": unittest.main()
