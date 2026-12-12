#!/usr/bin/env python3
"""PR gate decision for pr-merge-guarded (raw-20261210T135411Z).

The platform-neutral `platform-adapter pr-open-check` CLI uses:
  exit 0 -> an OPEN PR was found
  exit 2 -> no OPEN PR (confirmed)
  exit 1 -> platform read failed (UNKNOWN, never absence)

Previously the merge gate collapsed exit 1 into "no open PR found" and
blocked a verified merge whenever the intake platform was unreachable. This
helper makes the decision explicit and testable:
  pass          -> proceed
  block_no_pr   -> fail (confirmed absence)
  debt_continue -> record sync debt and proceed (unknown, not absence)
"""
from __future__ import annotations

import argparse


def decide(exit_code: int, found: bool = False) -> str:
    if exit_code == 0 and found:
        return "pass"
    if exit_code == 2:
        return "block_no_pr"
    if exit_code == 1:
        return "debt_continue"
    # Defensive: any unexpected adapter result is unknown, not a confirmed
    # absence. Keep it fail-open-with-debt (never fabricate "no PR").
    return "debt_continue"


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--exit", dest="exit_code", type=int, required=True)
    ap.add_argument("--found", action="store_true")
    args = ap.parse_args()
    print(decide(args.exit_code, args.found))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
