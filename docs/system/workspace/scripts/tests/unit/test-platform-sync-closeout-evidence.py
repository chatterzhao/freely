#!/usr/bin/env python3
"""Fix RED/GREEN: the 3 dropped raw B1 records must carry closeout-gate evidence.

raw-20261211T155247Z: `raw_closeout_gate.py` fail-closes platform close when a
B1 brainstorms §0 lacks a binary decision line or an evidence token. The three
already-dropped raw records had the decision but no URL/证伪 token, so scan kept
reporting them as `platform_close`.

Usage: python3 <this> [--root <repo-root>]
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

KEYS = ("20260725T072209Z", "20260807T120649Z", "20261103T063348Z")
DECISION_TOKENS = ("Decision:", "二元决策", "决策:")
EVIDENCE_TOKENS = ("http://", "https://", "(was #", "证伪")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default="")
    args = ap.parse_args()
    root = Path(args.root).resolve() if args.root else Path(__file__).resolve().parents[6]
    ok = 0
    failed = 0
    for key in KEYS:
        path = root / "docs" / "B1-docs" / f"raw-{key}" / "brainstorms.md"
        if not path.is_file():
            print(f"FAIL {key}: missing {path}")
            failed += 1
            continue
        text = path.read_text(encoding="utf-8", errors="replace")
        section = text.split("## 0. 设计意图审计", 1)
        if len(section) < 2:
            print(f"FAIL {key}: missing §0 设计意图审计")
            failed += 1
            continue
        body = section[1]
        has_decision = any(tok in body for tok in DECISION_TOKENS)
        has_evidence = any(tok in body for tok in EVIDENCE_TOKENS)
        if has_decision and has_evidence:
            print(f"ok   {key}: decision + evidence token present")
            ok += 1
        else:
            print(f"FAIL {key}: decision={has_decision} evidence={has_evidence}")
            failed += 1
    print(f"SUMMARY: {ok} ok, {failed} failed")
    return 0 if failed == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
