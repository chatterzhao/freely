#!/usr/bin/env python3
"""AT-001 — raw-20261202T125255Z.

Skeleton generation emits gate-satisfying frontmatter/sections/fields; drift
check detects the exact mistakes hand-authoring caused (frontmatter/body-table
mismatch, illegal kind/phase, missing IDN fields); sync repairs from the
frontmatter truth source.
"""
from __future__ import annotations

import os
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "lifecycle"))
sys.path.insert(0, str(HERE.parent / "sync"))
import meta_scaffold as ms  # noqa: E402
import yaml  # noqa: E402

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
    # 1. raw skeleton validates against the canonical contract.
    skel = ms.scaffold_raw(key="20270101T000000Z", title="example fix")
    parts = skel.split("---", 2)
    fm = yaml.safe_load(parts[1])
    expect(fm["kind"] == "raw" and fm["phase_state"] == "proposed",
           "raw skeleton has canonical kind/phase")
    expect(all(f in skel for f in ("## 现象", "## 根因", "## 影响", "## 修复方案")),
           "raw skeleton has all required sections")
    expect("| phase_state | `proposed` |" in skel and "| canonical | `none` |" in skel,
           "raw skeleton body projection matches frontmatter")

    # 2. IDN skeleton has all gate-checked fields under the required section.
    idn = ms.scaffold_idn("I-20270101T000000Z-A")
    expect("## Implementation Decision Note" in idn, "IDN skeleton has required section")
    expect(all(f"- {f}:" in idn for f in ms.IDN_FIELDS),
           "IDN skeleton has all 5 gate-checked fields")

    # 3. pretests skeleton has acceptance fields.
    pt = ms.scaffold_pretests("I-20270101T000000Z-A", ["AT-001", "AT-002"])
    expect("- id: AT-001" in pt and "- id: AT-002" in pt, "pretests skeleton has AT items")
    expect(all(f"- {f}:" in pt for f in ms.PRETEST_FIELDS), "pretests skeleton has required fields")

    with tempfile.TemporaryDirectory(prefix="freely-meta-") as td:
        root = Path(td)
        doc = root / "issue.md"
        doc.write_text(skel, encoding="utf-8")
        expect(ms.check_doc(doc, root) == [], "fresh skeleton has zero drift")

        # 4. hand-edited frontmatter without body-table sync -> drift detected.
        text = doc.read_text(encoding="utf-8").replace(
            "phase_state: proposed", "phase_state: absorbed", 1
        )
        doc.write_text(text, encoding="utf-8")
        problems = ms.check_doc(doc, root)
        expect(any("phase_state" in p and "!=" in p for p in problems),
               "frontmatter/body-table drift detected")

        # 5. sync repairs from frontmatter truth, one key.
        expect(ms.repair_projection(doc) == 1, "sync repaired projection table")
        expect(ms.check_doc(doc, root) == [], "post-sync has zero drift")
        expect("| phase_state | `absorbed` |" in doc.read_text(encoding="utf-8"),
               "synced table reflects frontmatter truth")

        # 6. illegal kind / phase detected.
        bad = doc.read_text(encoding="utf-8").replace("kind: raw", "kind: issue", 1)
        doc.write_text(bad, encoding="utf-8")
        expect(any("illegal kind" in p for p in ms.check_doc(doc, root)),
               "illegal kind detected")

    print(f"SUMMARY: {OK} ok, {BAD} failed")
    return 0 if BAD == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
