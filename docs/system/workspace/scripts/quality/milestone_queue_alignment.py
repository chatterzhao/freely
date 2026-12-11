#!/usr/bin/env python3
"""Milestone committed/completed queue alignment detector.

Single source of truth for the queue model (raw-20261210T050048Z):
  * An entry in `committed_issues` with `status: completed` is a *completion
    index* record (historical留痕), not an active commitment.
  * An entry in `completed_issues` is a completion index record.
  * An entry in `committed_issues` without `status: completed` is an active
    commitment.
Phase truth is read from I-* frontmatter `phase_state:` first, with the legacy
body line `- phase_state:` as a fallback.

Used by governance-check, governance-merge-gate and the RED/GREEN tests.
"""
import pathlib
import re
import sys
from typing import Dict, List, Optional, Tuple

_ITEM_RE = re.compile(r"^\d+\.\s+`(I-[^`]+)`\s*$")
_QUEUE_RE = re.compile(r"^###\s+(candidate_issues|committed_issues|completed_issues)\s*$")
_MILESTONE_RE = re.compile(r"^##\s+(M-[A-Za-z0-9-]+)\s*$")
_PHASE_FRONT_RE = re.compile(r"^phase_state:\s*`?([^`\n]+)`?\s*$", re.MULTILINE)
_PHASE_BODY_RE = re.compile(r"^\s*-\s*phase_state:\s*`?([^`\n]+)`?\s*$", re.MULTILINE)
_ACTIVE_PHASES = {
    "in_ibm", "done_ibm", "in_dev", "blocked_dev", "in_verification",
    "todo_ibm", "in_b2_ibm", "done_b2_ibm",
}
DEFAULT_BASELINE = "docs/system/workspace/hooks/milestone-queue-drift-baseline.md"


def _scalar(text: str, key: str) -> str:
    m = re.search(rf"^\s*-\s*{key}:\s*`?'?([^`'\n]+)`?'?\s*$", text, re.MULTILINE)
    return m.group(1).strip() if m else ""


def read_phase(text: str) -> str:
    """Frontmatter phase_state wins; legacy body line is fallback."""
    fm = text.split("---", 2)
    if len(fm) >= 3:
        m = _PHASE_FRONT_RE.search(fm[1])
        if m:
            return m.group(1).strip()
    m = _PHASE_BODY_RE.search(text)
    return m.group(1).strip() if m else ""


def parse_milestones(text: str) -> Dict[str, List[dict]]:
    entries: Dict[str, List[dict]] = {}
    milestone = queue = ""
    item = None
    for raw in text.splitlines():
        line = raw.strip()
        m = _MILESTONE_RE.match(line)
        if m:
            milestone, queue, item = m.group(1), "", None
            continue
        m = _QUEUE_RE.match(line)
        if m:
            queue, item = m.group(1), None
            continue
        m = _ITEM_RE.match(line)
        if m and milestone and queue in {"committed_issues", "completed_issues"}:
            item = {"issue_id": m.group(1), "milestone": milestone, "queue": queue}
            continue
        if not item:
            continue
        for key in ("issue_path", "status", "completed_at", "milestone"):
            m = re.match(rf"^\s*-\s*{key}:\s*(.+?)\s*$", raw)
            if m:
                value = m.group(1).strip().strip("`").strip("'").strip('"').strip()
                item[key] = value
                break
        if "issue_path" in item:
            entries.setdefault(item["issue_path"], []).append(dict(item))
    return entries


def _load_baseline(root: pathlib.Path, baseline: Optional[str]) -> set:
    if baseline == "none":
        return set()
    path = root / (baseline or DEFAULT_BASELINE)
    if not path.is_file():
        return set()
    ids = set()
    for line in path.read_text(encoding="utf-8").splitlines():
        s = line.strip()
        if s.startswith("#"):
            continue
        if s.startswith("I-") or s.startswith("docs/"):
            ids.add(s.split()[0])
    return ids


def check(root: pathlib.Path, baseline: Optional[str] = None) -> List[str]:
    root = pathlib.Path(root)
    baselined = _load_baseline(root, baseline)
    path = root / "docs/milestones.md"
    if not path.is_file():
        return ["[FAIL] docs/milestones.md missing"]
    entries = parse_milestones(path.read_text(encoding="utf-8"))
    errors: List[str] = []
    for issue_path, items in sorted(entries.items()):
        issue_file = root / issue_path
        if not issue_file.is_file():
            errors.append(f"[FAIL] docs/milestones.md references missing issue_path {issue_path}")
            continue
        phase = read_phase(issue_file.read_text(encoding="utf-8"))
        if not phase:
            errors.append(f"[FAIL] {issue_path} is referenced from docs/milestones.md but is missing phase_state")
            continue
        if phase not in _ACTIVE_PHASES and phase != "completed":
            continue  # unknown/terminal phases are out of scope for this check
        active = [e for e in items if e["queue"] == "committed_issues"
                  and e.get("status", "") != "completed"]
        completed = [e for e in items if e["queue"] == "completed_issues"
                     or (e["queue"] == "committed_issues" and e.get("status", "") == "completed")]
        issue_id = items[0].get("issue_id", issue_path)
        if phase == "completed":
            if not completed:
                errors.append(
                    f"[FAIL] {issue_id} in {issue_path} has phase_state 'completed' but no "
                    "completion index (completed_issues or committed entry with status: completed)."
                )
            if active:
                errors.append(
                    f"[FAIL] {issue_id} in {issue_path} has phase_state 'completed' but is "
                    "still in active committed_issues (missing status: completed)."
                )
        else:
            if not active:
                errors.append(
                    f"[FAIL] {issue_id} in {issue_path} has phase_state '{phase}' but has no "
                    "active committed_issues entry."
                )
            if completed:
                errors.append(
                    f"[FAIL] {issue_id} in {issue_path} has phase_state '{phase}' but is already "
                    "in the completion index."
                )
    if baselined:
        filtered = []
        for error in errors:
            m = re.match(r"^\[FAIL\] (I-[^\s]+) ", error)
            if m and m.group(1) in baselined:
                continue
            pm = re.match(r"^\[FAIL\] docs/milestones.md references missing issue_path (\S+)", error)
            if pm and pm.group(1) in baselined:
                continue
            filtered.append(error)
        errors = filtered
    return errors


def main() -> int:
    root = pathlib.Path(".")
    baseline = None
    args = sys.argv[1:]
    if args:
        root = pathlib.Path(args[0])
    if "--baseline" in args:
        baseline = args[args.index("--baseline") + 1]
    errors = check(root, baseline)
    if errors:
        print("\n".join(errors))
        return 1
    print("milestone queue alignment: OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
