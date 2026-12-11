#!/usr/bin/env python3
"""Single owner for the platform projection of an issue document.

Both platform-create paths used to build this projection independently:

* ``bin/issue-sync`` derived labels in shell (``_labels``) and assembled the
  body with an ``awk`` "strip" that only deleted the ``---`` markers, so the
  YAML keys were published *unfenced* as body text;
* ``bin/freely feedback`` hard-coded ``kind/raw,phase/proposed,severity/Pn``
  and pushed its own frontmatter block.

Two entry points, two bodies, two label lists. A third entry point would have
forked them again. Everything now goes through :func:`strip_frontmatter`,
:func:`platform_body` and :func:`labels_for`.

Why the body keeps a frontmatter fence: the platform issue is the durable copy
of a raw issue. ``platform-adapter.pull_raw_issue()`` re-materializes the local
``issue.md`` from it and reads ``schema_version`` to pick the strict branch, so
dropping the block would silently downgrade every materialized raw to the
legacy metadata branch.

CLI (used by the shell callers so no shell code re-implements the shape)::

    issue_create_contract.py body   --file <issue.md> --local-id <id> --title <t>
    issue_create_contract.py labels --file <issue.md>
    issue_create_contract.py labels --kind raw --phase proposed --severity P1
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

import yaml

# Timestamps are contract strings, not datetime objects: the same document must
# project identically before and after a write (see frontmatter_contract_cli).
yaml.SafeLoader.yaml_implicit_resolvers.pop("tag:yaml.org,2002:timestamp", None)

VALID_SEVERITIES = ("P0", "P1", "P2")
DEFAULT_SEVERITY = "P2"
# A platform issue should stay readable; the local document keeps the full text.
BODY_MAX_LINES = 80

_WORKFLOW_KIND = re.compile(r"^workflow_kind:\s*(\S+)\s*$", re.MULTILINE)
_COMMENT_HEADING = re.compile(r"^#{3,4}\s+(?:comment|resolution)-", re.IGNORECASE)
# Invisible machine channel (#raw-20261205T074157Z). Platform renderers hide HTML
# comments, so the durable copy stays parseable without dumping YAML into the
# human-visible body.
_META_COMMENT = re.compile(r"<!--\s*freely-raw-meta:\s*(\{.*?\})\s*-->", re.DOTALL)
_WORKFLOW_COMMENT = re.compile(r"<!--\s*workflow_kind:\s*(\S+?)\s*-->")


def strip_frontmatter(text: str) -> tuple[dict, str]:
    """Split ``---`` frontmatter from the Markdown body.

    Returns ``(metadata, body)``. A document without frontmatter yields an
    empty mapping and the original text.
    """
    parts = text.split("---", 2)
    if len(parts) >= 3 and parts[0].strip() == "":
        metadata = yaml.safe_load(parts[1]) or {}
        if isinstance(metadata, dict):
            return metadata, parts[2]
    return {}, text


def split_workflow_kind(markdown_body: str) -> tuple[str, str]:
    """Separate the ``workflow_kind: fix|feature`` marker from the human body."""
    match = _WORKFLOW_KIND.search(markdown_body)
    if not match:
        return "", markdown_body.lstrip("\n")
    remaining = (markdown_body[:match.start()] + markdown_body[match.end():]).lstrip("\n")
    return match.group(1), remaining


def normalize_severity(severity: object) -> str:
    value = str(severity or "").strip()
    return value if value in VALID_SEVERITIES else DEFAULT_SEVERITY


def labels_for(kind: object = "", phase: object = "", severity: object = "") -> str:
    """The one label list for a platform issue: kind, phase, severity."""
    labels = f"kind/{kind or 'unknown'}"
    phase_value = str(phase or "").strip()
    if phase_value and phase_value != "None":
        labels += f",phase/{phase_value}"
    labels += f",severity/{normalize_severity(severity)}"
    return labels


def _governance(local_id: str) -> list[str]:
    key = local_id[4:] if local_id.startswith("raw-") else local_id
    return [
        f"> **Freely 治理**：这是 raw issue `{local_id}`。实现前请用 "
        f"`wt-create --raw-key {key}` 创建专属工位，确保代码修改在包含此 "
        "raw-key 的分支上进行。",
        "",
    ]


def drop_comment_channel(markdown_body: str) -> list[str]:
    """Remove the local comment channel from the body projection.

    Comment blocks (``### comment-<ts>``) are synced as real platform comments,
    so republishing them inside the body doubles them. The old shell projection
    only deleted the ``## Comments`` heading and shipped the block text anyway.
    """
    kept: list[str] = []
    skipping = False
    for line in markdown_body.splitlines():
        stripped = line.strip()
        if stripped == "## Comments" or _COMMENT_HEADING.match(stripped):
            skipping = True
            continue
        # A comment body may itself start with `##`/`###` headings. Ending the
        # skip there published the comment text inside the body, so the body
        # projection could never agree with the local projection (#4653).
        # Blocks therefore run until the next comment marker or the end, which
        # is exactly how raw_reconciliation._COMMENT_BLOCK cuts them.
        if skipping:
            continue
        kept.append(line)
    return kept


def strip_local_h1(markdown_body: str) -> str:
    """Drop the document's own H1 from the platform projection.

    A raw document carries a real ``# <title>`` H1 so the replica gate can read
    the local title, but the platform body already declares that title as
    ``## <title>`` plus the metadata table. Re-emitting the H1 duplicated the
    header in every pushed body; because the gate strips the local H1 before
    comparing, a healthy raw could then never match its platform copies
    (#4653).
    """
    lines = str(markdown_body or "").splitlines()
    for index, line in enumerate(lines):
        if not line.strip():
            continue
        if line.startswith("# "):
            rest = lines[index + 1:]
            while rest and not rest[0].strip():
                rest.pop(0)
            return "\n".join(rest)
        return markdown_body
    return markdown_body


def strip_repeated_header(markdown_body: str, title: str) -> str:
    """Drop a previously generated header from a materialised document.

    A document pulled back from a platform copy already carries ``## <title>``,
    the metadata table, the ``---`` rule and the governance note. Emitting them
    again on the next ``issue-sync update`` doubled the header, and the replica
    gate then reported ``content_diverged`` against every platform copy
    (#4653). Projection has to be idempotent: same input meaning -> same body.
    """
    lines = str(markdown_body or "").splitlines()
    index = 0
    while index < len(lines) and not lines[index].strip():
        index += 1
    if index >= len(lines) or lines[index].strip() != f"## {title.strip()}":
        return markdown_body
    if not any(line.strip() == "| Field | Value |" for line in lines[index:index + 14]):
        return markdown_body
    cursor = index
    while cursor < len(lines) and not lines[cursor].strip().startswith("---"):
        cursor += 1
    if cursor < len(lines):
        cursor += 1  # the horizontal rule that closes the metadata table
    while cursor < len(lines) and not lines[cursor].strip():
        cursor += 1
    if cursor < len(lines) and lines[cursor].lstrip().startswith("> **Freely 治理**"):
        cursor += 1
        while cursor < len(lines) and not lines[cursor].strip():
            cursor += 1
    return "\n".join(lines[cursor:]).lstrip("\n")


def parse_machine_metadata(markdown_body: str) -> tuple[dict, str, str]:
    """Split machine metadata from the human body.

    Recognises the current invisible ``<!-- freely-raw-meta: {json} -->`` block
    and falls back to legacy ``---`` YAML frontmatter. Returns
    ``(metadata, workflow_kind, human_body)`` so every writer/reader shares one
    parser (raw-20261205T074157Z).
    """
    text = str(markdown_body or "").lstrip("\n")
    metadata: dict = {}
    meta_match = _META_COMMENT.match(text)
    if meta_match:
        try:
            loaded = json.loads(meta_match.group(1))
            metadata = loaded if isinstance(loaded, dict) else {}
        except (ValueError, TypeError):
            metadata = {}
        text = text[meta_match.end():]
    else:
        parts = text.split("---", 2)
        if len(parts) >= 3 and parts[0].strip() == "":
            loaded = yaml.safe_load(parts[1]) or {}
            if isinstance(loaded, dict):
                metadata = loaded
                text = parts[2]
    text = text.lstrip("\n")
    workflow_match = _WORKFLOW_COMMENT.match(text)
    if workflow_match:
        workflow_kind = workflow_match.group(1)
        text = text[workflow_match.end():]
    else:
        workflow_kind, text = split_workflow_kind(text)
    return metadata, workflow_kind, text.lstrip("\n")


def strip_machine_header(markdown_body: str) -> str:
    """Drop a previously generated machine header/governance from a body.

    A document pulled back from a platform copy carries the invisible machine
    comments and the trailing governance line. Re-projecting it must not stack
    another copy (projection has to be idempotent) — raw-20261205T074157Z.
    """
    text = str(markdown_body or "").lstrip("\n")
    changed = True
    while changed:
        changed = False
        for pattern in (_META_COMMENT, _WORKFLOW_COMMENT):
            match = pattern.match(text)
            if match:
                text = text[match.end():].lstrip("\n")
                changed = True
    lines = text.rstrip().splitlines()
    kept = [line for line in lines if not line.lstrip().startswith("> **Freely 治理**")]
    while kept and not kept[-1].strip():
        kept.pop()
    while kept and not kept[0].strip():
        kept.pop(0)
    return "\n".join(kept)


def platform_body(
    local_id: str,
    title: str,
    metadata: dict,
    markdown_body: str,
    max_lines: int = BODY_MAX_LINES,
) -> str:
    """Render the human-readable platform body for ``local_id``.

    The durable machine copy rides in an invisible ``<!-- freely-raw-meta -->``
    comment so ``pull_raw_issue`` can still re-materialize strict metadata while
    readers see only real content (raw-20261205T074157Z).
    """
    kind = str(metadata.get("kind") or "unknown")
    workflow_kind, human_body = split_workflow_kind(markdown_body)
    human_body = strip_local_h1(human_body)
    human_body = strip_machine_header(human_body)
    human_body = strip_repeated_header(human_body, title)

    lines: list[str] = []
    if metadata:
        payload = json.dumps(metadata, ensure_ascii=False, sort_keys=False)
        lines.append(f"<!-- freely-raw-meta: {payload} -->")
    if workflow_kind:
        lines.append(f"<!-- workflow_kind: {workflow_kind} -->")
    if lines:
        lines.append("")

    body_lines = drop_comment_channel(human_body)
    while body_lines and not body_lines[0].strip():
        body_lines.pop(0)
    while body_lines and not body_lines[-1].strip():
        body_lines.pop()
    dropped = len(body_lines) - max_lines
    if dropped > 0:
        # raw-20261210T102534Z: never silently drop the tail of a raw body
        # (usually the fix plan / repro / links). rc stays 0 so existing
        # callers keep working, but the operator gets a loud signal.
        print(
            f"[issue_create_contract] WARNING: body truncated from {len(body_lines)} "
            f"to {max_lines} lines ({dropped} line(s) dropped); "
            f"full body kept in local issue.md",
            file=sys.stderr,
        )
    lines += body_lines[:max_lines]

    if kind == "raw":
        key = local_id[4:] if local_id.startswith("raw-") else local_id
        lines += [
            "",
            f"> **Freely 治理**：这是 raw issue `{local_id}`。实现前请用 "
            f"`wt-create --raw-key {key}` 创建专属工位，确保代码修改在包含此 "
            "raw-key 的分支上进行。",
        ]
    return "\n".join(lines).rstrip("\n") + "\n"


def _read(path: Path) -> tuple[dict, str]:
    return strip_frontmatter(path.read_text(encoding="utf-8"))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="issue create contract")
    sub = parser.add_subparsers(dest="cmd", required=True)

    body = sub.add_parser("body", help="render the platform body")
    body.add_argument("--file", required=True)
    body.add_argument("--local-id", required=True)
    body.add_argument("--title", required=True)
    body.add_argument("--max-lines", type=int, default=BODY_MAX_LINES)

    labels = sub.add_parser("labels", help="render the platform label list")
    labels.add_argument("--file")
    labels.add_argument("--kind", default="")
    labels.add_argument("--phase", default="")
    labels.add_argument("--severity", default="")

    args = parser.parse_args(argv)

    if args.cmd == "labels":
        kind, phase, severity = args.kind, args.phase, args.severity
        if args.file:
            metadata, _ = _read(Path(args.file))
            kind = kind or metadata.get("kind", "")
            phase = phase or metadata.get("phase_state", "")
            severity = severity or metadata.get("severity", "")
        print(labels_for(kind, phase, severity))
        return 0

    metadata, markdown = _read(Path(args.file))
    sys.stdout.write(platform_body(args.local_id, args.title, metadata, markdown, args.max_lines))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
