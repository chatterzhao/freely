#!/usr/bin/env python3
"""CI guard (raw-20261207T095011Z): tests must not spawn a bare `bash`.

On Windows, `subprocess.run(["bash", ...])` resolves to the WSL launcher in
System32 (CreateProcess searches System32 before PATH). The WSL shim prints
UTF-16 noise and fails, so a healthy tree looks broken. Every test that shells
out must use `windows_test_support.bash()` / `bash_args()` / `posix_path()`.

This is a source-level guard: it fails RED on a tree with any bare-bash call
and passes GREEN once all call sites use the helper. No runtime needed.
"""
from __future__ import annotations

import ast
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[5]
TESTS = ROOT / "docs/system/workspace/scripts/tests"
# Match ["bash" / ['bash' optionally with whitespace after the opening bracket.
BARE = re.compile(r"\[\s*['\"]bash['\"]")


def main() -> int:
    offenders: list[str] = []
    for path in sorted(TESTS.rglob("*.py")):
        if path.name in {"windows_test_support.py", "test-no-bare-bash-subprocess.py"}:
            continue
        src = path.read_text(encoding="utf-8", errors="replace")
        for match in BARE.finditer(src):
            line = src.count("\n", 0, match.start()) + 1
            offenders.append(f"{path.relative_to(ROOT)}:{line}")
    if offenders:
        for item in offenders:
            print(f"FAIL bare bash subprocess: {item}")
        print(f"SUMMARY: {len(offenders)} bare-bash call(s) — use windows_test_support")
        return 1
    print(f"ok: no bare bash subprocess in {len(list(TESTS.rglob('*.py')))} test files")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
