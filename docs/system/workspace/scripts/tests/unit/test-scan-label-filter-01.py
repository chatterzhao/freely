#!/usr/bin/env python3
"""Function-level tests for the doing-label scan filter (raw-20261209T104345Z).

RED on the baseline: the adapter has no `issue_label_names` and the scan has
no `filter_open_issues_by_label`. GREEN: labels are normalized and the default
candidate set excludes doing-labeled issues while explicit --label overrides.
"""
import importlib.util
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[6]
SCAN = ROOT / "docs/system/workspace/scripts/runtime/task-lifecycle-scan.py"
PA = ROOT / "docs/system/workspace/scripts/sync/platform-adapter.py"


def _load(path: Path, name: str):
    parent = path.parent
    for p in (str(parent), str(parent.parent / "sync"), str(parent.parent / "lifecycle")):
        if p not in sys.path:
            sys.path.insert(0, p)
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    assert spec and spec.loader
    spec.loader.exec_module(mod)
    return mod


class TestScanLabelFilter(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pa = _load(PA, "platform_adapter_label_test")
        cls.scan = _load(SCAN, "task_lifecycle_scan_label_test")

    def test_label_names_normalized(self):
        self.assertEqual(
            self.pa.issue_label_names([{"name": "Doing"}, "KIND/RAW", {"name": ""}]),
            ["doing", "kind/raw"],
        )

    def test_records_carry_labels(self):
        rec = self.pa.open_issue_record("gitee", {"title": "t", "state": "open", "labels": ["doing"]})
        self.assertEqual(rec["labels"], ["doing"])
        rec = self.pa.open_issue_record("github", {"title": "t", "state": "OPEN", "labels": [{"name": "kind/raw"}]})
        self.assertEqual(rec["labels"], ["kind/raw"])

    def test_default_excludes_doing(self):
        issues = {
            "1": {"labels": [{"name": "doing"}]},
            "2": {"labels": ["kind/raw"]},
            "3": {},
        }
        self.assertEqual(set(self.scan.filter_open_issues_by_label(issues)), {"2", "3"})

    def test_explicit_doing_includes_doing(self):
        issues = {"1": {"labels": ["doing"]}, "2": {"labels": ["other"]}}
        self.assertEqual(set(self.scan.filter_open_issues_by_label(issues, "doing")), {"1"})

    def test_explicit_label_no_implicit_doing_exclusion(self):
        issues = {"1": {"labels": ["doing", "kind/raw"]}, "2": {"labels": ["kind/raw"]}}
        self.assertEqual(set(self.scan.filter_open_issues_by_label(issues, "kind/raw")), {"1", "2"})


if __name__ == "__main__":
    unittest.main()
