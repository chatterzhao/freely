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


def metadata_from_platform_body(body: str) -> tuple[dict, str]:
    """Parse the platform body into (machine_metadata, workflow_kind).

    The platform copy stores strict metadata in an invisible HTML comment and
    the real workflow kind in another (raw-20261205T074157Z format). Reusing
    the shared contract keeps feedback edit faithful to the platform truth;
    the old fallback fabricated a minimal 4-field frontmatter with
    ``workflow_kind: raw``, which silently dropped severity/phase_state/etc.
    and degraded the kind to ``unknown`` on edit (raw-20261207T125145Z).
    """
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import issue_create_contract
    metadata, workflow_kind, _ = issue_create_contract.parse_machine_metadata(body)
    return metadata, workflow_kind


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


def render_feedback_edit_issue(
    local_id: str,
    platform_ids: dict,
    metadata: dict | None = None,
    workflow_kind: str | None = None,
) -> str:
    """Render the temp issue.md consumed by the existing edit path.

    When the caller supplies platform metadata/kind (read back from the real
    platform body), they are preserved verbatim so the edit path's metadata
    retention sees the same fields a local doc would have. Without them we
    keep the historical minimal fallback for backward compatibility.
    """
    frontmatter = dict(metadata or {})
    frontmatter.setdefault("schema_version", "1")
    frontmatter["local_id"] = local_id
    frontmatter["kind"] = "raw"
    frontmatter["platform_ids"] = platform_ids
    body = (
        "---\n"
        + yaml.safe_dump(frontmatter, sort_keys=False, allow_unicode=True)
        + "---\n\nworkflow_kind: "
        + (workflow_kind or "raw")
        + "\n\n"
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


def build_edit_platform_body(issue_path: str, local_id: str, title: str, new_body: str) -> str:
    """Project the edited body through the shared ``platform_body`` contract.

    The temp issue.md uses YAML frontmatter; the platform copy must use the
    invisible HTML-comment machine header (raw-20261205T074157Z format).
    Writing the frontmatter straight to the platform used to overwrite the
    authoritative metadata comments and regress the format — the second half
    of raw-20261207T125145Z. Reusing the single contract keeps create/edit/pull
    projections identical.
    """
    import re
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import issue_create_contract
    content = Path(issue_path).read_text(encoding="utf-8").replace("\r\n", "\n")
    parts = content.split("---\n", 2)
    if len(parts) < 3:
        return new_body
    fm = yaml.safe_load(parts[1]) or {}
    match = re.search(r"^workflow_kind:\s*(\S+)\s*$", parts[2], re.MULTILINE)
    workflow_kind = match.group(1) if match else ""
    markdown = f"workflow_kind: {workflow_kind}\n\n{new_body}" if workflow_kind else new_body
    return issue_create_contract.platform_body(local_id, title, fm, markdown)


def fetch_platform_bodies(platform_ids: dict) -> dict:
    """Read back each replica's full body from the platform (truth source).

    Returns {platform: body_text} for platforms that could be read. A read
    failure is tolerated: the caller falls back to the minimal frontmatter
    rather than blocking the edit, but a successful read preserves full
    machine metadata (raw-20261207T125145Z).
    """
    import importlib.util
    adapter_path = Path(__file__).resolve().parent / "platform-adapter.py"
    spec = importlib.util.spec_from_file_location("platform_adapter", adapter_path)
    adapter = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(adapter)
    bodies = {}
    for platform, info in platform_ids.items():
        issue_id = str(info.get("issue_id", "")) if isinstance(info, dict) else ""
        if not issue_id:
            continue
        try:
            data = adapter.fetch_issue(platform, issue_id) or {}
        except Exception:
            continue
        body = str(data.get("body", "") or "")
        if body:
            bodies[platform] = body
    return bodies


def main(argv: list[str]) -> int:
    if len(argv) > 1 and argv[1] == "--build-platform-body":
        # argv: --build-platform-body <issue_path> <local_id> <title> <new_body>
        path = argv[2] if len(argv) > 2 else ""
        local_id = argv[3] if len(argv) > 3 else ""
        title = argv[4] if len(argv) > 4 else ""
        new_body = argv[5] if len(argv) > 5 else ""
        try:
            body = build_edit_platform_body(path, local_id, title, new_body)
        except (OSError, yaml.YAMLError) as exc:
            print(f"feedback_edit_discovery: cannot build platform body: {exc}", file=sys.stderr)
            return 1
        sys.stdout.buffer.write(body.encode("utf-8"))
        return 0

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

    platform_ids = build_platform_ids(payload)
    # Read back the real platform body so strict machine metadata and the real
    # workflow_kind survive the edit (raw-20261207T125145Z). Fall back to the
    # minimal frontmatter if the platform is unreadable — edit must still work.
    metadata: dict = {}
    workflow_kind = None
    bodies = fetch_platform_bodies(platform_ids)
    for platform, body in bodies.items():
        try:
            md, wk = metadata_from_platform_body(body)
        except Exception:
            continue
        if md:
            metadata = md
            workflow_kind = wk
            break
    # Write bytes so Windows never translates LF into CRLF; the shell layer
    # splits frontmatter on the literal "---\n" marker.
    text = render_feedback_edit_issue(local_id, platform_ids, metadata, workflow_kind)
    sys.stdout.buffer.write(text.encode("utf-8"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
