#!/usr/bin/env python3
"""存量 milestone 状态校准 (raw-20261210T051834Z).

按 key 核对本地事实（I-* issue phase_state / platform_state / 完成证据），
把「committed_issues 已标 completed 但缺 completed_issues 索引」的存量漂移
修正为唯一队列模型；--dry-run 只出审计报告，--apply 落盘且幂等。

平台 closedAt 由调用方在报告中标注为可选证据；本工具不伪造平台读取结果。
"""
from __future__ import annotations

import argparse
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[5]
MILESTONES = ROOT / "docs/milestones.md"

BLOCK_RE = re.compile(r"^## (M-[0-9TZ]+-A)\s*$", re.M)
SECTION_RE = re.compile(r"^### (candidate_issues|committed_issues|completed_issues)\s*$", re.M)


def _sections(block: str) -> dict[str, str]:
    matches = list(SECTION_RE.finditer(block))
    out: dict[str, str] = {}
    for i, m in enumerate(matches):
        end = matches[i + 1].start() if i + 1 < len(matches) else len(block)
        out[m.group(1)] = block[m.end():end]
    return out


def _completed_issue_ids(text: str) -> set[str]:
    # Entries are numbered list items: "1. `I-...-A`". Older blocks also use a
    # bare "- " prefix; accept both so repeated runs see their own writeback.
    return set(re.findall(r"^\s*(?:\d+\.\s*|-\s*)?`?(I-[0-9TZ]+-A)`?", text, re.M))


def _committed_completed(text: str) -> list[str]:
    """committed entry lines carrying `status: completed`."""
    result: list[str] = []
    for chunk in re.split(r"(?=^1\. `I-)", text, flags=re.M):
        if "status: completed" not in chunk:
            continue
        m = re.search(r"`(I-[0-9TZ]+-A)`", chunk)
        if m:
            result.append(m.group(1))
    return result


def _local_evidence(issue_id: str) -> tuple[bool, str]:
    hits = list((ROOT / "docs/B2-docs").rglob(f"{issue_id}.md"))
    for p in hits:
        s = p.read_text(encoding="utf-8", errors="replace")
        phase = re.search(r"^phase_state:\s*(\S+)", s, re.M)
        plat = re.search(r"^platform_state:\s*(\S+)", s, re.M)
        if phase and phase.group(1) == "completed" and plat and plat.group(1) == "closed":
            return True, f"{p.relative_to(ROOT)}: phase_state=completed, platform_state=closed"
    if hits:
        return False, f"{hits[0].relative_to(ROOT)}: local evidence incomplete"
    return False, "no local I-* issue doc (platform evidence required; not asserted)"


def analyze(key: str | None = None) -> tuple[str, list[tuple[str, str, str, str]]]:
    text = MILESTONES.read_text(encoding="utf-8")
    marks = list(BLOCK_RE.finditer(text))
    report: list[str] = ["# Milestone calibration report (raw-20261210T051834Z)", ""]
    findings: list[tuple[str, str, str, str]] = []  # milestone, issue, evidence, status
    for i, m in enumerate(marks):
        ms = m.group(1)
        if key and ms != key:
            continue
        end = marks[i + 1].start() if i + 1 < len(marks) else len(text)
        block = text[m.start():end]
        sec = _sections(block)
        committed = _committed_completed(sec.get("committed_issues", ""))
        already = _completed_issue_ids(sec.get("completed_issues", ""))
        for issue_id in committed:
            if issue_id in already:
                continue
            ok, evidence = _local_evidence(issue_id)
            status = "calibratable" if ok else "uncertain"
            findings.append((ms, issue_id, evidence, status))
            report.append(f"- {ms} / {issue_id}: {status} — {evidence}")
    if not findings:
        report.append("- no drift found")
    report.append("")
    report.append(f"total findings: {len(findings)}; calibratable="
                  f"{sum(1 for f in findings if f[3] == 'calibratable')}")
    return "\n".join(report), findings


def apply(findings: list[tuple[str, str, str, str]]) -> int:
    text = MILESTONES.read_text(encoding="utf-8")
    changed = 0
    for ms, issue_id, _evidence, status in findings:
        if status != "calibratable":
            continue
        marks = list(BLOCK_RE.finditer(text))
        for i, m in enumerate(marks):
            if m.group(1) != ms:
                continue
            end = marks[i + 1].start() if i + 1 < len(marks) else len(text)
            block = text[m.start():end]
            sec = _sections(block)
            if issue_id in _completed_issue_ids(sec.get("completed_issues", "")):
                break
            entry = (f"\n1. `{issue_id}`\n- milestone: {ms}\n"
                     "- status: completed\n- phase_state: completed\n")
            if "### completed_issues" in block:
                insert_at = m.start() + block.index("### completed_issues") + len("### completed_issues")
                text = text[:insert_at] + entry + text[insert_at:]
            else:
                # Older blocks omit the section entirely: append it before the
                # next milestone header (end of this block).
                insert_at = end
                text = text[:insert_at] + "\n### completed_issues" + entry + "\n" + text[insert_at:]
            changed += 1
            break
    if changed:
        MILESTONES.write_text(text, encoding="utf-8")
    return changed


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--apply", action="store_true")
    ap.add_argument("--key", default="")
    ap.add_argument("--report", default="")
    args = ap.parse_args()
    report, findings = analyze(args.key or None)
    print(report)
    if args.report:
        Path(args.report).write_text(report + "\n", encoding="utf-8")
    if args.apply:
        n = apply(findings)
        print(f"applied {n} calibration entry(ies)")
    elif not args.dry_run:
        print("(dry-run by default; pass --apply to write changes)")


if __name__ == "__main__":
    main()
