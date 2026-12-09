#!/usr/bin/env python3
"""Regression test for raw-20261207T042711Z: raw_reconciliation must strip the
local H1 (and re-materialised header) exactly like issue_create_contract does,
otherwise a feedback-created raw documents' local body never matches its
platform projection and pr-create reports a permanent `local content_diverged`.

AT-001: a local body carrying a `# title` H1 (feedback form) must canonicalise to
        the same fingerprint as a platform body without the H1.
AT-002: a documented human-body change must STILL diverge (guard).

Usage: python3 test-raw-reconcile-h1-strip.py [at-001|at-002] [--source-dir DIR]
"""
from __future__ import annotations

import argparse
import importlib.util
import sys
from pathlib import Path

OK = 0
FAIL = 0


def check(name: str, cond: bool, detail: str = "") -> None:
    global OK, FAIL
    if cond:
        OK += 1
        print(f"ok   {name}")
    else:
        FAIL += 1
        print(f"FAIL {name}" + (f" — {detail}" if detail else ""))


def load_gate(src: Path):
    path = src / "docs/system/workspace/scripts/lifecycle/raw_reconciliation.py"
    spec = importlib.util.spec_from_file_location("raw_reconciliation_h1", path)
    module = importlib.util.module_from_spec(spec)
    assert spec and spec.loader
    spec.loader.exec_module(module)
    return module


def record(key: str, body: str, state: str = "closed") -> dict:
    return {
        "raw_key": f"raw-{key}",
        "title": "fix: h1 strip must not split replicas",
        "body": body,
        "state": state,
        "labels": ["kind/raw", "severity/p2"],
        "comments": [],
        "status": "ok",
    }


# Platform projection: no H1. Local feedback form: carries the H1.
PLATFORM_BODY = """workflow_kind: fix
## fix: h1 strip must not split replicas
| Field | Value |
|-------|-------|
| local_id | `raw-20261207T042711Z` |
| kind | `raw` |
| phase_state | `absorbed` |
| canonical | `none` |
| created | 2026-12-07T04:27:11Z |
| updated | {updated} |
---
> governance note skipped by gate.
## 现象
body text same."""

LOCAL_BODY = """# fix: h1 strip must not split replicas
workflow_kind: fix
## fix: h1 strip must not split replicas
| Field | Value |
|-------|-------|
| local_id | `raw-20261207T042711Z` |
| kind | `raw` |
| phase_state | `absorbed` |
| canonical | `none` |
| created | 2026-12-07T04:27:11Z |
| updated | {updated} |
---
> governance note skipped by gate.
## 现象
body text same."""

KEY = "20261207T042711Z"
UPDATED = "2026-12-07T05:00:00Z"


def at001(mod) -> int:
    plat = mod.canonical_projection(record(KEY, PLATFORM_BODY.format(updated=UPDATED)))
    local = mod.canonical_projection(record(KEY, LOCAL_BODY.format(updated=UPDATED)))
    check("local H1 (feedback form) canonicalises to platform fingerprint",
          plat["fingerprint"] == local["fingerprint"],
          f"{plat['fingerprint'][:12]} vs {local['fingerprint'][:12]}")
    return 0 if FAIL == 0 else 1


def at002(mod) -> int:
    plat = mod.canonical_projection(record(KEY, PLATFORM_BODY.format(updated=UPDATED)))
    changed = mod.canonical_projection(record(KEY, PLATFORM_BODY.format(updated=UPDATED).replace("body text same.", "body text changed.")))
    check("human body change still diverges", plat["fingerprint"] != changed["fingerprint"])
    return 0 if FAIL == 0 else 1


CASES = {"at-001": at001, "at-002": at002}


def main() -> int:
    global OK, FAIL
    ap = argparse.ArgumentParser()
    ap.add_argument("case", nargs="?", default="")
    ap.add_argument("--source-dir", default="")
    args = ap.parse_args()
    src = Path(args.source_dir).resolve() if args.source_dir else Path(__file__).resolve().parents[5]
    mod = load_gate(src)
    if args.case:
        fn = CASES.get(args.case)
        if fn is None:
            print(f"unknown case: {args.case}", file=sys.stderr)
            return 2
        return fn(mod)
    rc = 0
    for n in ("at-001", "at-002"):
        FAIL = 0
        rc |= CASES[n](mod)
    print(f"SUMMARY: {OK} ok, {FAIL} failed")
    return 0 if rc == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())