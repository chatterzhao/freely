#!/usr/bin/env python3
"""AT for raw-20261210T082743Z: requirements.txt in package allowlist."""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[6]
ALLOWLIST = ROOT / "docs/system/workspace/package-allowlist.txt"


def at001() -> bool:
    lines = [l.strip() for l in ALLOWLIST.read_text().splitlines() if l.strip() and not l.strip().startswith("#")]
    ok = "requirements.txt" in lines
    print(("[ok] AT001 requirements.txt present in allowlist" if ok else
           "[FAIL] AT001 requirements.txt missing from package allowlist"))
    return ok


def at002() -> bool:
    """Packaging consumes the allowlist verbatim: entry must be a root-relative file path."""
    lines = [l.strip() for l in ALLOWLIST.read_text().splitlines() if l.strip() and not l.strip().startswith("#")]
    ok = "requirements.txt" in lines and (ROOT / "requirements.txt").is_file()
    print(f"[{'ok' if ok else 'FAIL'}] AT002 packaged manifest resolves {ok}")
    return ok


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", choices=["at001", "at002"])
    args = ap.parse_args()
    tests = {"at001": at001, "at002": at002}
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
