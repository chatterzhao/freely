#!/usr/bin/env python3
"""AT-001 — raw-20261206T055410Z.

The RED probe in test-runtime-tdd-evidence.py exists to prove one thing: the
unit runner can go red when a test fails. It must NOT pay for the entire unit
corpus to prove that. `run.sh` already supports a prefix filter
(`bash run.sh <prefix>`), so the probe should inject a single `t-zz-probe.sh`
and run only it.

This test pins the contract without re-running the slow corpus itself (that
would reproduce the very problem it guards against on slow hosts):
  1. STATIC — the RED probe invocation passes a filter, so it cannot silently
              regress to running all 44 tests.
  2. STATIC — the fail-closed assertion stays; the runner keeps its prefix
              filter so the narrower probe is actually possible.

No assertion from test-runtime-tdd-evidence.py is weakened here; this test only
guards the performance contract that made that test unusable on slow hosts.
"""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parents[4]
TDD_EVIDENCE = PROJECT / "docs/system/workspace/scripts/tests/test-runtime-tdd-evidence.py"
UNIT_RUNNER = PROJECT / "docs/system/workspace/scripts/tests/unit/run.sh"

OK = 0
BAD = 0


def expect(cond: bool, label: str) -> None:
    global OK, BAD
    if cond:
        OK += 1
        print(f"  [ok] {label}")
    else:
        BAD += 1
        print(f"  [FAIL] {label}")


def main() -> int:
    print(f"AT-001 source: {TDD_EVIDENCE}")
    tdd = TDD_EVIDENCE.read_text(errors="replace") if TDD_EVIDENCE.is_file() else ""
    runner = UNIT_RUNNER.read_text(errors="replace") if UNIT_RUNNER.is_file() else ""

    print("=== STATIC: unit runner supports a prefix filter ===")
    expect(UNIT_RUNNER.is_file(), "unit runner exists")
    expect("bash run.sh lock" in runner or "filter" in runner,
           "unit runner documents/implements a prefix filter")
    expect('"$name" != t-"$filter"*' in runner,
           "prefix filter is applied to test selection")

    print("=== STATIC: RED probe uses the filter, not the whole corpus ===")
    expect(TDD_EVIDENCE.is_file(), "test-runtime-tdd-evidence.py exists")
    marker = 'probe_dir / "run.sh"'
    at = tdd.find(marker)
    expect(at != -1, "RED probe invokes probe_dir/run.sh")
    if at != -1:
        # The call spans two physical lines; look far enough past the marker
        # to catch the filter argument at the end of the subprocess.run args.
        window = tdd[at:at + 400]
        expect("zz-probe" in window,
               "RED probe passes a 'zz-probe' filter (does not run all 44 tests)")

    print("=== STATIC: fail-closed assertion is intact ===")
    expect('probe.returncode != 0' in tdd
           and '"probe fails on purpose" in probe.stdout' in tdd,
           "fail-closed assertion (rc!=0 + failure marker) is intact")

    print(f"SUMMARY: {OK} ok, {BAD} failed")
    return 0 if BAD == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
