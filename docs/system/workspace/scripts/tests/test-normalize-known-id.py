#!/usr/bin/env python3
"""Regression: title normalization uses known ids instead of full listing."""
import importlib.util
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[5]
NORM = ROOT / "docs/system/workspace/scripts/runtime/raw_title_normalize.py"
spec = importlib.util.spec_from_file_location("norm", NORM)
norm = importlib.util.module_from_spec(spec); spec.loader.exec_module(norm)


class FakeAdapter:
    def __init__(self):
        self.full_list_called = False
        self.known_called = []
    def list_open_issue_records(self):
        self.full_list_called = True
        return {}
    def fetch_known_replica_records(self, raw_key):
        self.known_called.append(raw_key)
        return {}


class NormalizeKnownIdTests(unittest.TestCase):
    def test_raw_key_uses_known_ids(self):
        a = FakeAdapter()
        norm.normalize_open_raw_titles("/tmp", adapter_module=a, raw_key="20261207T212131Z")
        self.assertEqual(a.known_called, ["20261207T212131Z"])
        self.assertFalse(a.full_list_called, "full enumeration must be skipped with known raw_key")

    def test_no_raw_key_uses_full_list(self):
        a = FakeAdapter()
        norm.normalize_open_raw_titles("/tmp", adapter_module=a, raw_key="")
        self.assertTrue(a.full_list_called)


if __name__ == "__main__": unittest.main()
