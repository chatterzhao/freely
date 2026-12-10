#!/usr/bin/env python3
"""AT for raw-20261210T112340Z: platform-adapter search-all robustness.

Usage:
  python3 test-platform-adapter-search-all.py [--only at001|at002|at003]
"""
import argparse
import importlib.util
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[5]
MODULE = ROOT / "docs/system/workspace/scripts/sync/platform-adapter.py"


def load_module():
    spec = importlib.util.spec_from_file_location("platform_adapter_under_test", MODULE)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def at001() -> bool:
    """Error dict from _safe must be reported as unknown, not crash."""
    mod = load_module()
    original_platforms = mod.configured_platforms
    original_handler = mod._handler_for

    class Stub:
        def search_issues(self, query, state):
            return {"status": "error", "error": "boom"}

    try:
        mod.configured_platforms = lambda: ["stub"]
        mod._handler_for = lambda name: Stub()
        result = mod.search_all_platform_open_issue(["keyword"])
        ok = result["platforms"]["stub"] == "unknown" and result["results"] == []
        print(f"[{'ok' if ok else 'FAIL'}] AT001 error-dict platform marked unknown, no crash")
        return ok
    except Exception as exc:  # noqa: BLE001
        print(f"[FAIL] AT001 raised {type(exc).__name__}: {exc}")
        return False
    finally:
        mod.configured_platforms = original_platforms
        mod._handler_for = original_handler


def at002() -> bool:
    """Normal dict entries must be normalized (no regression)."""
    mod = load_module()
    original_platforms = mod.configured_platforms
    original_handler = mod._handler_for

    class Stub:
        def search_issues(self, query, state):
            return [{"number": "42", "title": "[RAW-X] demo", "url": "u", "state": "open", "labels": ["kind/raw"]}]

    try:
        mod.configured_platforms = lambda: ["stub"]
        mod._handler_for = lambda name: Stub()
        result = mod.search_all_platform_open_issue(["keyword"])
        ok = (result["platforms"]["stub"] == "ok" and len(result["results"]) == 1
              and result["results"][0]["issue_id"] == "42")
        print(f"[{'ok' if ok else 'FAIL'}] AT002 normal dict result normalized")
        return ok
    except Exception as exc:  # noqa: BLE001
        print(f"[FAIL] AT002 raised {type(exc).__name__}: {exc}")
        return False
    finally:
        mod.configured_platforms = original_platforms
        mod._handler_for = original_handler


def at003() -> bool:
    """shutil must be importable by platform-adapter (GitHub handler detection)."""
    mod = load_module()
    ok = hasattr(mod, "shutil")
    print(f"[{'ok' if ok else 'FAIL'}] AT003 platform-adapter has shutil import")
    return ok


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", choices=["at001", "at002", "at003"])
    args = ap.parse_args()
    tests = {"at001": at001, "at002": at002, "at003": at003}
    selected = [args.only] if args.only else list(tests)
    passed = 0
    for name in selected:
        if tests[name]():
            passed += 1
    total = len(selected)
    print(f"SUMMARY: {passed} ok, {total - passed} failed")
    return 0 if passed == total else 1


if __name__ == "__main__":
    sys.exit(main())
