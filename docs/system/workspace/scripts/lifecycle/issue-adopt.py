#!/usr/bin/env python3
"""Adopt a platform issue that has no raw-<key> into the B1 lifecycle.

raw-20261205T063823Z: user-created GitHub/Gitee issues have no raw identity,
so the scan used to skip them entirely. This module mints a raw-key at
*discovery time*, canonicalises the platform title, materialises the local
B1 issue document, and leaves a comment on the platform. All platform writes
go through sync/platform-adapter.py (the single platform API owner).
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

_SCRIPTS = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(_SCRIPTS / "sync"))


def _load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def mint_raw_key(now: datetime | None = None) -> str:
    """Mint a discovery-time raw key (YYYYMMDDTHHMMSSZ)."""
    now = now or datetime.now(timezone.utc)
    return now.strftime("%Y%m%dT%H%M%SZ")


def has_raw_identity(title: str) -> bool:
    return bool(re.search(r"\[(?:RAW|I)-[^\]]+\]", str(title or ""), re.IGNORECASE))


def adopt_external_issue(project: Path, platform: str, issue_id: str,
                         raw_key: str | None = None) -> dict:
    """Adopt one external platform issue; return a receipt.

    Fails closed: unknown/missing issue, already-adopted title, or a platform
    write failure produce no local document (no half-adoption).
    """
    project = Path(project).resolve()
    adapter = _load("platform_adapter_adopt", _SCRIPTS / "sync" / "platform-adapter.py")
    contract = _load("raw_title_contract_adopt", _SCRIPTS / "sync" / "raw_title_contract.py")

    handler = adapter._handler_for(platform)
    if handler is None:
        return {"status": "error", "reason": "platform_unavailable", "platform": platform, "issue_id": issue_id}
    fetched = handler.fetch_issue(str(issue_id))
    if not isinstance(fetched, dict) or not fetched.get("title"):
        return {"status": "error", "reason": "issue_unreadable", "platform": platform, "issue_id": issue_id}
    title = str(fetched["title"])
    if has_raw_identity(title):
        return {"status": "error", "reason": "already_has_identity", "platform": platform, "issue_id": issue_id}

    key = str(raw_key or mint_raw_key())
    human_title = f"[RAW-{key}] {title}"
    canonical = contract.canonical_raw_title(key, human_title)
    new_title = handler.update_issue(str(issue_id), title=canonical)
    if not isinstance(new_title, dict) or new_title.get("status") not in ("updated", "ok", "success"):
        return {"status": "error", "reason": "platform_title_write_failed",
                "platform": platform, "issue_id": issue_id, "detail": new_title}

    body = str(fetched.get("body", "") or "")
    now = datetime.now(timezone.utc)
    ts = now.strftime("%Y-%m-%dT%H:%M:%SZ")
    doc = project / "docs/B1-docs" / f"raw-{key}" / "issue.md"
    doc.parent.mkdir(parents=True, exist_ok=True)
    frontmatter = "\n".join([
        "---",
        "schema_version: '1'",
        f"local_id: raw-{key}",
        "kind: raw",
        "phase_state: proposed",
        "absorbed_into: ''",
        "platform_ids:",
        f"  {platform}:",
        f"    issue_id: '{issue_id}'",
        f"    url: {fetched.get('html_url', fetched.get('url', ''))}",
        "    synced_at: ''",
        f"primary_platform: {platform}",
        "canonical_issue_path: ''",
        "last_synced_comment_at: {}",
        "hash: ''",
        f"created_at: '{ts}'",
        f"updated_at: '{ts}'",
        "intake_id: ''",
        "author: platform",
        f"channel: {platform}",
        "session_refs: []",
        "platform_state: open",
        "promoted_children: []",
        "source_candidate: ''",
        "completed_at: ''",
        "closeout_note: ''",
        "severity: P2",
        "---",
        "",
        f"# {canonical}",
        "",
        body,
        "",
    ])
    doc.write_text(frontmatter, encoding="utf-8")
    handler.add_comment(str(issue_id),
                        f"收养为 raw-{key}，已进入 B1 生命周期：{doc.relative_to(project)}")
    return {"status": "adopted", "raw_key": key, "platform": platform,
            "issue_id": str(issue_id), "title": canonical,
            "issue_path": str(doc.relative_to(project))}


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description="adopt an external platform issue into B1")
    p.add_argument("platform", help="registered platform name (adapter handler registry)")
    p.add_argument("issue_id", help="platform issue id/number")
    p.add_argument("--project", default="", help="project root")
    p.add_argument("--raw-key", default="", help="explicit raw key (default: mint now)")
    a = p.parse_args(argv)
    project = Path(a.project or Path.cwd()).resolve()
    receipt = adopt_external_issue(project, a.platform, a.issue_id, a.raw_key or None)
    print(json.dumps(receipt, ensure_ascii=False, indent=2))
    return 0 if receipt.get("status") == "adopted" else 1


if __name__ == "__main__":
    raise SystemExit(main())
