#!/usr/bin/env python3
"""Regression test for raw-20261201T064305Z: phase_state / canonical table rows
are frontmatter projections, so a platform-body rebuild (absorbed) versus a stale
local table (proposed / none) must NOT report `content_diverged`.

True lifecycle divergence is still caught via the separate `state` field
(open vs closed), which is asserted as a safety guard.

Sub-cases:
  at-001  phase_state table row drift does not change fingerprint
  at-002  canonical table row drift does not change fingerprint
  at-003  true state divergence still detected + reconcile ok on stale rows

Usage: python3 test-raw-reconciliation-projection-rows.py [at-001|at-002|at-003] [--source-dir DIR]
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
    spec = importlib.util.spec_from_file_location("raw_reconciliation_proj", path)
    module = importlib.util.module_from_spec(spec)
    assert spec and spec.loader
    spec.loader.exec_module(module)
    return module


def record(key: str, body: str, state: str = "closed") -> dict:
    return {
        "raw_key": f"raw-{key}",
        "title": "fix: projection rows must not split replicas",
        "body": body,
        "state": state,
        "labels": ["kind/raw", "severity/p2"],
        "comments": [],
        "status": "ok",
    }


BODY = """workflow_kind: fix ## fix: projection rows | Field | Value | |-------|-------| | local_id | `raw-20261201T064305Z` | | kind | `raw` | | phase_state | `{phase}` | | canonical | `{canonical}` | | created | 2026-12-01T06:43:05Z | | updated | {updated} | --- > governance note. ## 现象 body text."""
KEY = "20261201T064305Z"
CANON_A = "docs/B2-docs/gate/wt-close-msys-path/raw-20261201T042749Z/issues/I-20261201T042749Z-A.md"
CANON_B = "docs/B2-docs/other/raw-20261201T042749Z/issues/I-20261201T042749Z-A.md"
UPDATED = "2026-12-01T07:00:00Z"


def at001(mod) -> int:
    absorbed = mod.canonical_projection(record(KEY, BODY.format(phase="absorbed", canonical=CANON_A, updated=UPDATED)))
    proposed = mod.canonical_projection(record(KEY, BODY.format(phase="proposed", canonical="none", updated=UPDATED)))
    check("phase_state projection row does not split replicas",
          absorbed["fingerprint"] == proposed["fingerprint"],
          f"{absorbed['fingerprint'][:12]} vs {proposed['fingerprint'][:12]}")
    return 0 if FAIL == 0 else 1


def at002(mod) -> int:
    a = mod.canonical_projection(record(KEY, BODY.format(phase="absorbed", canonical=CANON_A, updated=UPDATED)))
    b = mod.canonical_projection(record(KEY, BODY.format(phase="absorbed", canonical=CANON_B, updated=UPDATED)))
    check("canonical projection row does not split replicas", a["fingerprint"] == b["fingerprint"])
    return 0 if FAIL == 0 else 1


def at003(mod) -> int:
    p_open = mod.canonical_projection(record(KEY, BODY.format(phase="proposed", canonical="none", updated=UPDATED), state="open"))
    p_closed = mod.canonical_projection(record(KEY, BODY.format(phase="absorbed", canonical=CANON_A, updated=UPDATED), state="closed"))
    check("true state divergence (open vs closed) still detected", p_open["fingerprint"] != p_closed["fingerprint"])
    replicas = {
        "github": record(KEY, BODY.format(phase="absorbed", canonical=CANON_A, updated=UPDATED)),
        "gitee": record(KEY, BODY.format(phase="absorbed", canonical=CANON_A, updated=UPDATED)),
    }
    local = record(KEY, BODY.format(phase="proposed", canonical="none", updated=UPDATED))
    receipt = mod.reconcile(raw_key=KEY, configured_platforms=["github", "gitee"], replicas=replicas, local=local)
    check("reconcile ok despite stale local projection rows", receipt.get("ok") is True,
          str(receipt.get("diagnostics"))[:160])
    return 0 if FAIL == 0 else 1


CASES = {"at-001": at001, "at-002": at002, "at-003": at003}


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
    for n in ("at-001", "at-002", "at-003"):
        FAIL = 0
        rc |= CASES[n](mod)
    print(f"SUMMARY: {OK} ok, {FAIL} failed")
    return 0 if rc == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())