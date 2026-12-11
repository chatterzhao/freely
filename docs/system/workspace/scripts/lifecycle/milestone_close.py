#!/usr/bin/env python3
"""Deterministic milestone closeout for a completed I-* issue.

Validates:
  1. I-* frontmatter `phase_state: completed`
  2. I-* frontmatter `platform_state: closed`
  3. issue_path is present in the `develop` tree (merged)

Then atomically writes back to docs/milestones.md:
  * committed_issues entry: `status: completed` + `completed_at`
  * completed_issues entry (created if absent)

Fail-closed: any validation failure exits non-zero and leaves the file untouched.
"""
import datetime
import os
import pathlib
import re
import subprocess
import sys
import tempfile
from typing import List, Optional, Tuple

_ITEM_RE = re.compile(r"^(\d+)\.\s+`(I-[^`]+)`\s*$")
_QUEUE_RE = re.compile(r"^###\s+(committed_issues|completed_issues)\s*$")
_MILESTONE_RE = re.compile(r"^##\s+(M-[A-Za-z0-9-]+)\s*$")


def _frontmatter(text: str) -> str:
    parts = text.split("---", 2)
    return parts[1] if len(parts) >= 3 else ""


def _front_value(fm: str, key: str) -> str:
    m = re.search(rf"^{key}:\s*`?'?([^`'\n]+)`?'?\s*$", fm, re.MULTILINE)
    return m.group(1).strip() if m else ""


def _git_has_in_develop(root: pathlib.Path, rel: str) -> bool:
    try:
        subprocess.run(["git", "-C", str(root), "cat-file", "-e", f"develop:{rel}"],
                       check=True, capture_output=True)
        return True
    except (subprocess.CalledProcessError, OSError):
        return False


def _entry_lines(lines: List[str], start: int) -> Tuple[int, int]:
    """Return [start, end) of one numbered issue entry's metadata block."""
    end = start + 1
    while end < len(lines):
        s = lines[end].strip()
        if _ITEM_RE.match(s) or s.startswith("###") or s.startswith("## "):
            break
        if s == "- issue_path:" or s == "":
            end += 1
            continue
        end += 1
    return start, end


def _set_meta(block: List[str], key: str, value: str) -> List[str]:
    for i, line in enumerate(block):
        if re.match(rf"^\s*-\s*{key}:\s*", line):
            block[i] = f"- {key}: {value}"
            return block
    # insert after the numbered item line
    block.insert(1, f"- {key}: {value}")
    return block


def close_issue(root: pathlib.Path, issue_id: str, now: Optional[str] = None) -> Tuple[bool, str]:
    root = pathlib.Path(root)
    milestones = root / "docs/milestones.md"
    if not milestones.is_file():
        return False, "docs/milestones.md missing"
    text = milestones.read_text(encoding="utf-8")
    # Locate issue_path + milestone from the committed/completed entry.
    issue_path = milestone = ""
    current_milestone = ""
    for line in text.splitlines():
        m = _MILESTONE_RE.match(line.strip())
        if m:
            current_milestone = m.group(1)
        m = _ITEM_RE.match(line.strip())
        if m and m.group(2) == issue_id and current_milestone:
            # find issue_path within next few lines
            idx = None
            for i, ln in enumerate(text.splitlines()):
                if ln.strip() == line.strip():
                    idx = i
                    break
            if idx is not None:
                for ln in text.splitlines()[idx + 1: idx + 12]:
                    s = ln.strip()
                    if s.startswith("###") or s.startswith("## "):
                        break
                    pm = re.match(r"^-\s*issue_path:\s*(.+?)\s*$", s)
                    if pm:
                        issue_path = pm.group(1).strip().strip("`").strip("'").strip('"')
                        milestone = current_milestone
                        break
            if issue_path:
                break
    if not issue_path or not milestone:
        return False, f"{issue_id}: no milestones.md entry with issue_path found"

    issue_file = root / issue_path
    if not issue_file.is_file():
        return False, f"{issue_id}: missing issue file {issue_path}"
    fm = _frontmatter(issue_file.read_text(encoding="utf-8"))
    phase = _front_value(fm, "phase_state")
    platform_state = _front_value(fm, "platform_state")
    if phase != "completed":
        return False, f"{issue_id}: phase_state={phase!r}, expected completed"
    if platform_state != "closed":
        return False, f"{issue_id}: platform_state={platform_state!r}, expected closed"
    if not _git_has_in_develop(root, issue_path):
        return False, f"{issue_id}: {issue_path} not present in develop tree"

    stamp = now or datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    lines = text.splitlines()
    # Update the committed_issues entry inside the owning milestone.
    in_milestone = in_queue = False
    updated = False
    i = 0
    while i < len(lines):
        s = lines[i].strip()
        mm = _MILESTONE_RE.match(s)
        if mm:
            in_milestone = mm.group(1) == milestone
            in_queue = False
            i += 1
            continue
        mq = _QUEUE_RE.match(s)
        if mq and in_milestone:
            in_queue = mq.group(1) == "committed_issues"
            i += 1
            continue
        mi = _ITEM_RE.match(s)
        if mi and in_queue and mi.group(2) == issue_id:
            start, end = _entry_lines(lines, i)
            block = _set_meta(list(lines[start:end]), "status", "completed")
            block = _set_meta(block, "completed_at", f"'{stamp}'")
            lines[start:end] = block
            updated = True
            i = start + len(block)
            continue
        i += 1
    if not updated:
        return False, f"{issue_id}: committed_issues entry not found under {milestone}"

    # Ensure a completed_issues entry exists *under the owning milestone*.
    text2 = "\n".join(lines) + "\n"
    lines2 = text2.splitlines()
    ms = me = None
    for i, ln in enumerate(lines2):
        if ln.strip() == f"## {milestone}":
            ms = i
            me = len(lines2)
            for j in range(i + 1, len(lines2)):
                if lines2[j].strip().startswith("## "):
                    me = j
                    break
            break
    if ms is None:
        return False, f"{issue_id}: milestone section {milestone} lost after rewrite"
    completed_head = None
    has_entry = False
    for i in range(ms, me):
        s = lines2[i].strip()
        q = _QUEUE_RE.match(s)
        if q and q.group(1) == "completed_issues":
            completed_head = i
        item = _ITEM_RE.match(s)
        if item and item.group(2) == issue_id and completed_head is not None:
            has_entry = True
    if not has_entry:
        entry = [
            f"1. `{issue_id}`",
            f"- milestone: {milestone}",
            "- status: completed",
            f"- completed_at: '{stamp}'",
            f"- issue_path: {issue_path}",
        ]
        if completed_head is None:
            insert_at = me
            while insert_at > ms and not lines2[insert_at - 1].strip():
                insert_at -= 1
            lines2[insert_at:insert_at] = ["", "### completed_issues"] + entry
        else:
            insert_at = completed_head + 1
            j = insert_at
            while j < me:
                if _ITEM_RE.match(lines2[j].strip()):
                    insert_at = j + 1
                    while insert_at < me and lines2[insert_at].strip().startswith("- "):
                        insert_at += 1
                    break
                j += 1
            lines2[insert_at:insert_at] = entry
        text2 = "\n".join(lines2) + "\n"

    fd, tmp = tempfile.mkstemp(prefix="milestones-close-", dir=str(root), text=True)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            fh.write(text2)
        os.replace(tmp, milestones)
    finally:
        if os.path.exists(tmp):
            os.unlink(tmp)
    return True, f"{issue_id}: closed into {milestone} at {stamp}"


def main() -> int:
    if len(sys.argv) < 3:
        print("usage: milestone_close.py <project-root> <issue-id> [--now ISO8601]", file=sys.stderr)
        return 2
    root = pathlib.Path(sys.argv[1])
    issue_id = sys.argv[2]
    now = None
    if "--now" in sys.argv:
        now = sys.argv[sys.argv.index("--now") + 1]
    ok, msg = close_issue(root, issue_id, now)
    print(msg)
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
