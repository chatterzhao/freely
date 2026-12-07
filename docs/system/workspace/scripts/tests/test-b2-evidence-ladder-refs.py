#!/usr/bin/env python3
"""Regression test: the three canonical B2 reference documents must point at an
EXISTING testing evidence ladder PRD, and the target must keep the five-level
ladder vocabulary (raw-20261129T084727Z).

AT-001: the `Refer to <path>` line in each of the three files resolves to an
existing file (no longer the missing testing-evidence-ladder path).
AT-002: the canonical target PRD still lists the five evidence-level names.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path


def find_root(start: Path) -> Path:
    for anc in [start] + list(start.parents):
        if (anc / ".git").exists():
            return anc
    return start


ROOT = find_root(Path(__file__).resolve())
REFS = [
    "docs/system/workspace/skills/freely-doc-B2_IBM-execution/references/issue-materialization-checklist.md",
    "docs/system/workspace/skills/freely-doc-B2_IBM-execution/references/prd-quality-bar.md",
    "docs/system/workspace/skills/freely-doc-B2_IBM-execution/references/ibm-completion-gate.md",
]
CANONICAL = "docs/B2-docs/ibm/red-green/raw-20260325T033300Z/prd.md"
FIVE_LEVELS = [
    "Script regression",
    "Integration",
    "End-to-end scenario",
    "Application-native real-environment",
    "Protected-env post-merge acceptance",
]
# Only the ladder reference matters; ignore {epic-name}/{story-name} template literals.
REFER_RE = re.compile(r"Refer to\s+`(docs/B2-docs/[^`]+prd\.md)`", re.MULTILINE)


def at001() -> int:
    missing: list[str] = []
    for rel in REFS:
        p = ROOT / rel
        text = p.read_text(encoding="utf-8", errors="replace") if p.is_file() else ""
        for link in REFER_RE.findall(text):
            if not (ROOT / link).is_file():
                missing.append(f"{rel} -> {link}")
    if missing:
        print("FAIL at-001: referenced path does not exist")
        for m in missing:
            print(f"  - {m}")
        return 1
    print("PASS at-001: all B2 ladder references resolve")
    return 0


def at002() -> int:
    p = ROOT / CANONICAL
    text = p.read_text(encoding="utf-8", errors="replace") if p.is_file() else ""
    absent = [name for name in FIVE_LEVELS if name not in text]
    if absent:
        print(f"FAIL at-002: target PRD missing levels {absent}")
        return 1
    print("PASS at-002: target PRD preserves five-level ladder")
    return 0


CASES = {"at-001": at001, "at-002": at002}


def main() -> int:
    if len(sys.argv) > 1:
        fn = CASES.get(sys.argv[1])
        if fn is None:
            print(f"unknown case: {sys.argv[1]}", file=sys.stderr)
            return 2
        return fn()
    rc = 0
    for n in ("at-001", "at-002"):
        rc |= CASES[n]()
    return 0 if rc == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())