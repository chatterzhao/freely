#!/usr/bin/env python3
"""Replica identity + registration helpers (raw-20261209T083444Z).

Two pure helpers shared by the read-only reconciliation gate and the write-side
`issue-sync update` discovery path so both agree on:

* how a raw replica is identified in a platform title (``[RAW-<key>]`` for a
  ``raw-*`` local id, ``[<id>]`` otherwise), and
* which configured platforms carry an on-platform replica that the local
  ``platform_ids`` did NOT register (``unregistered_replica``) — the silent
  ``skipped`` symptom that used to make a stale/closed replica permanently
  un-refreshable.
"""
from __future__ import annotations

import re


def replica_title_marker(local_id: str) -> str:
    """The stable title marker that identifies this replica on a platform."""
    lid = str(local_id or "").strip()
    if lid.startswith("raw-"):
        return f"[RAW-{lid[4:]}]"
    return f"[{lid}]"


def match_raw_replica_title(title: str, local_id: str) -> bool:
    """True when a platform issue title carries this replica's stable marker."""
    return replica_title_marker(local_id) in str(title or "")


def unregistered_replica_diagnostics(
    configured_platforms, replicas, platform_ids,
) -> list[dict]:
    """Diagnostics for replicas that exist on a platform but are unregistered.

    A platform whose replica reads `ok` but is missing from the document's
    ``platform_ids`` means the local document under-registers that copy: a
    later ``issue-sync update`` would not target it, so its content could drift
    forever (raw-20261209T083444Z). Surface it as a first-class fact instead of
    letting it collapse into "skipped".
    """
    known = platform_ids if isinstance(platform_ids, dict) else {}
    out: list[dict] = []
    for platform in configured_platforms or []:
        replica = (replicas or {}).get(platform)
        if not isinstance(replica, dict):
            continue
        if str(replica.get("status", "")).lower() != "ok":
            continue
        entry = known.get(platform)
        registered_id = ""
        if isinstance(entry, dict):
            registered_id = str(entry.get("issue_id", "") or "")
        elif entry:
            registered_id = str(entry)
        if registered_id:
            continue
        issue_id = str(replica.get("issue_id", "") or "")
        out.append({
            "scope": platform,
            "code": "unregistered_replica",
            "detail": f"platform replica {issue_id or '<unknown>'} exists but is not in local platform_ids",
            "observed_issue_id": issue_id,
            "suggested_command": "freely issue-sync update <raw_key>",
        })
    return out
