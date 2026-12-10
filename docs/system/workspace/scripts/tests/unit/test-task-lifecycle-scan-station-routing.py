#!/usr/bin/env python3
"""Unit test: _detect_station routes 1_* subcategories correctly.

Covers raw-20261210T105100Z — 1c_platform_only must map to B1_proposed
(instead of falling through to "收口"), alongside 1a_fresh/1b_reopen.
"""
import importlib.util
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[6]
SCAN = ROOT / "docs" / "system" / "workspace" / "scripts" / "runtime" / "task-lifecycle-scan.py"
LIFECYCLE = SCAN.parent.parent / "lifecycle"
if str(LIFECYCLE) not in sys.path:
    sys.path.insert(0, str(LIFECYCLE))
RUNTIME = str(SCAN.parent)
if RUNTIME not in sys.path:
    sys.path.insert(0, RUNTIME)

spec = importlib.util.spec_from_file_location("tscan", str(SCAN))
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)

detect = mod._detect_station


def test_1c_platform_only_routes_to_b1_proposed():
    item = {"subcategory": "1c_platform_only", "key": "20261210T000000Z"}
    assert detect(item, {}, {}) == "B1_proposed", detect(item, {}, {})


def test_1a_fresh_routes_to_b1_proposed():
    item = {"subcategory": "1a_fresh", "key": "20261210T000000Z"}
    assert detect(item, {}, {}) == "B1_proposed"


def test_2b_worktree_not_cleaned_routes_to_shoukou():
    item = {"subcategory": "2b_worktree_not_cleaned", "key": "20261210T000000Z"}
    assert detect(item, {}, {}) == "收口"


if __name__ == "__main__":
    test_1c_platform_only_routes_to_b1_proposed()
    test_1a_fresh_routes_to_b1_proposed()
    test_2b_worktree_not_cleaned_routes_to_shoukou()
    print("all station-routing assertions passed")