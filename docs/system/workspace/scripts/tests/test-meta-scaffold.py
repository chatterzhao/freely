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
import raw_metadata_contract as rmc  # noqa: E402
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

    # 1b. linked skeleton is the only supported I-* metadata generator.
    linked = ms.scaffold_linked(
        issue_id="I-20270101T000000Z-B",
        title="linked example",
        milestone="M-20270101T000000Z-A",
        raw_key="20270101T000000Z",
        pre_tests_path="docs/B2-docs/example/raw-20270101T000000Z/verification/pre-tests.md",
        verification_dir="docs/B2-docs/example/raw-20270101T000000Z/code-reviews",
    )
    lfm = yaml.safe_load(linked.split("---", 2)[1])
    expect(lfm["schema_version"] == "1" and lfm["kind"] == "linked",
           "linked skeleton has schema_version '1' and kind linked")
    expect(lfm["phase_state"] == "in_b2_ibm", "linked skeleton defaults to in_b2_ibm")
    expect(lfm["source_candidate"].endswith("#C-20270101T000000Z-B"),
           "linked skeleton derives the candidate anchor")
    expect(lfm["tasks_path"] == "docs/B2-docs/example/raw-20270101T000000Z/verification/tasks.md",
           "linked skeleton emits a forward-slash tasks_path")
    # raw-20261210T050124Z: the acceptance section must link the reachable
    # pre_tests_path truth source, not a bare relative path that resolves
    # against the issues/ directory (and therefore 404s).
    expect("见 `docs/B2-docs/example/raw-20270101T000000Z/verification/pre-tests.md`" in linked,
           "linked acceptance section references pre_tests_path")
    expect("见 `verification/pre-tests.md`" not in linked,
           "linked acceptance section does not use bare relative pre-tests path")
    expect(ms.LEGAL_PHASE["linked"] == rmc.LINKED_PHASES,
           "meta and contract share one linked phase set")
    expect("dropped" in ms.LEGAL_PHASE["linked"], "linked phase set includes dropped")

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

        # 7. linked skeleton is accepted; dropped without closeout_note is not.
        linked_doc = root / "linked.md"
        linked_doc.write_text(linked, encoding="utf-8")
        expect(ms.check_doc(linked_doc, root) == [], "fresh linked skeleton has zero drift")
        dropped = linked.replace("phase_state: in_b2_ibm", "phase_state: dropped", 1)
        linked_doc.write_text(dropped, encoding="utf-8")
        expect(any("closeout_note" in p for p in ms.check_doc(linked_doc, root)),
               "dropped linked issue without closeout_note is rejected")
        with_note = dropped.replace(
            "platform_state: open", "platform_state: open\ncloseout_note: superseded by canonical", 1)
        linked_doc.write_text(with_note, encoding="utf-8")
        expect(ms.check_doc(linked_doc, root) == [],
               "dropped linked issue with closeout_note passes")

    print(f"SUMMARY: {OK} ok, {BAD} failed")
    return 0 if BAD == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
