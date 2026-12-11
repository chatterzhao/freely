#!/usr/bin/env python3
"""AT for raw-20261210T050149Z: doing label release on issue close.

Usage: python3 test-doing-release-on-close.py [--only at001|at002|at003]
"""
from __future__ import annotations

import argparse
import importlib.util
import inspect
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[6]
ADAPTER = ROOT / "docs/system/workspace/scripts/sync/platform-adapter.py"


def _load():
    spec = importlib.util.spec_from_file_location("pa_under_test", ADAPTER)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def at001() -> bool:
    """close_issue success path releases doing and covers no-claim case."""
    m = _load()
    src = inspect.getsource(m.close_issue)
    ok = "release_doing" in src
    print(("[ok] AT001 close_issue releases doing" if ok else
           "[FAIL] AT001 close_issue has no release_doing call"))
    return ok


def at002() -> bool:
    """Gitee remove_label normalizes 404 / Labels not found to unlabelled."""
    m = _load()
    h = m.GiteeHandler()
    h._repo = lambda: "zhaoquan/freely"  # type: ignore[method-assign]

    class R:
        returncode = 1
        stdout = ""
        stderr = 'HTTP 404: {"message":"Labels not found"}'

    h._run = lambda *a, **k: R()  # type: ignore[method-assign]
    result = h.remove_label("IL1TEST", "doing")
    ok = isinstance(result, dict) and result.get("status") == "unlabelled"
    print(f"[{'ok' if ok else 'FAIL'}] AT002 gitee 404 normalized -> {result}")
    return ok


def at003() -> bool:
    """No local claim + for_close => release is authorized (not blocked)."""
    m = _load()
    original_read = m.read_local_ownership
    original_platforms = m.configured_platforms
    try:
        m.read_local_ownership = lambda _k: None
        m.configured_platforms = lambda: []
        result = m.release_doing("20261210T050149Z", for_close=True, reason="close-authorized")
        ok = isinstance(result, dict) and not result.get("blocked")
        print(f"[{'ok' if ok else 'FAIL'}] AT003 no-claim for_close release {result}")
        return bool(ok)
    finally:
        m.read_local_ownership = original_read
        m.configured_platforms = original_platforms


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", choices=["at001", "at002", "at003"])
    args = ap.parse_args()
    tests = {"at001": at001, "at002": at002, "at003": at003}
    selected = [args.only] if args.only else list(tests)
    passed = 0
    for name in selected:
        try:
            if tests[name]():
                passed += 1
        except Exception as exc:  # noqa: BLE001
            print(f"[FAIL] {name} raised {type(exc).__name__}: {exc}")
    total = len(selected)
    print(f"SUMMARY: {passed} ok, {total - passed} failed")
    return 0 if passed == total else 1


if __name__ == "__main__":
    sys.exit(main())
