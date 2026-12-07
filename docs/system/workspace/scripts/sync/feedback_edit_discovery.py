#!/usr/bin/env python3
"""Discover platform issue ids for `freely feedback edit`.

The shell layer feeds the read-only `platform-adapter.py search` JSON on stdin.
This module owns JSON parsing and the minimal temporary issue.md frontmatter,
so bash never has to inline Python code containing braces (which bash expands
and word-splits differently from zsh). No platform writes happen here.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import yaml


def build_platform_ids(payload: dict) -> dict:
    """Return {platform: {'issue_id': str}} for platforms with a discovered id."""
    ids = {}
    for platform, info in payload.items():
        if not isinstance(info, dict):
            continue
        issue_number = info.get("issue_number")
        if issue_number not in (None, ""):
            ids[platform] = {"issue_id": str(issue_number)}
    return ids


def platform_discovery_errors(payload: dict) -> list[str]:
    """Return actionable per-platform errors; empty means discovery succeeded."""
    if not isinstance(payload, dict):
        return ["invalid search payload: expected a JSON object"]
    if not payload:
        return ["no platform replica found"]

    errors = []
    for platform, info in payload.items():
        if not isinstance(info, dict):
            errors.append(f"{platform}: invalid search record")
            continue
        if info.get("issue_number") in (None, ""):
            errors.append(f"{platform}: missing issue_number")
    return errors


def render_feedback_edit_issue(local_id: str, platform_ids: dict) -> str:
    """Render the minimal temp issue.md consumed by the existing edit path."""
    frontmatter = {
        "schema_version": "1",
        "local_id": local_id,
        "kind": "raw",
        "platform_ids": platform_ids,
    }
    body = (
        "---\n"
        + yaml.safe_dump(frontmatter, sort_keys=False, allow_unicode=True)
        + "---\n\nworkflow_kind: raw\n\n"
    )
    return body


def read_feedback_edit_issue(path: str) -> dict:
    """Read platform_ids/kind from a temp issue.md without shell-side YAML."""
    content = Path(path).read_text(encoding="utf-8").replace("\r\n", "\n")
    parts = content.split("---\n", 2)
    if len(parts) < 2:
        raise ValueError("no frontmatter")
    fm = yaml.safe_load(parts[1]) or {}
    return {"platform_ids": fm.get("platform_ids", {}), "kind": fm.get("kind", "raw")}


def main(argv: list[str]) -> int:
    if len(argv) > 1 and argv[1] == "--read-frontmatter":
        path = argv[2] if len(argv) > 2 else ""
        try:
            result = read_feedback_edit_issue(path)
        except (OSError, UnicodeDecodeError, ValueError, yaml.YAMLError) as exc:
            print(f"feedback_edit_discovery: cannot read issue frontmatter: {exc}", file=sys.stderr)
            return 1
        sys.stdout.buffer.write(json.dumps(result, ensure_ascii=False).encode("utf-8"))
        return 0

    local_id = argv[1] if len(argv) > 1 else ""
    if not local_id.startswith("raw-"):
        print("feedback_edit_discovery: local_id must start with 'raw-'", file=sys.stderr)
        return 1

    try:
        # Decode explicitly: Windows consoles may use a non-UTF-8 locale, and
        # platform titles are Unicode. Reading text mode would corrupt them.
        payload = json.loads(sys.stdin.buffer.read().decode("utf-8"))
    except (json.JSONDecodeError, UnicodeDecodeError) as exc:
        print(f"feedback_edit_discovery: invalid search payload: {exc}", file=sys.stderr)
        return 1

    errors = platform_discovery_errors(payload)
    if errors:
        print(f"feedback_edit_discovery: no platform replica found for {local_id}", file=sys.stderr)
        for error in errors:
            print(f"  - {error}", file=sys.stderr)
        return 1

    # Write bytes so Windows never translates LF into CRLF; the shell layer
    # splits frontmatter on the literal "---\n" marker.
    text = render_feedback_edit_issue(local_id, build_platform_ids(payload))
    sys.stdout.buffer.write(text.encode("utf-8"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
