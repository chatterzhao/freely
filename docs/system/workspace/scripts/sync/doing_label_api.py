#!/usr/bin/env python3
"""Unified `doing` label API with timestamps and takeover refresh.

raw-20261211T073616Z. The legacy adapter only answered `doing: bool`; a
stale label could never be distinguished from a freshly taken one, so two
sessions could both believe they owned a task.

This module adds three capabilities without changing the existing claim
lease semantics:

  * `doing_label_events` — pure derivation of `has_doing` + labeled/removed
    timestamps from a platform's label-event stream;
  * `doing_label_time` — platform-agnostic reader (gitee operate_logs,
    github timeline) that fails CLOSED: an unreadable platform is `degraded`,
    never reported as "no doing";
  * `takeover` — remove then re-add the label so the platform timestamp is
    refreshed, with an audit record. Repeated add alone is idempotent on both
    platforms and would leave the old timestamp, which is the bug being fixed.

`doing_since` is the producer for `merge_lane.classify_pr(doing_since=...)`.
"""
from __future__ import annotations

import json
import os
import time
from pathlib import Path
from typing import Any, Callable

DOING_LABEL = "doing"


def _norm(events: Any) -> list[dict]:
    if not isinstance(events, list):
        return []
    return [e for e in events if isinstance(e, dict)]


def doing_label_events(events: Any, label: str = DOING_LABEL) -> dict:
    """Pure: derive label state and latest timestamps from label events.

    Events are ``{"action": "labeled"|"unlabeled", "label": str, "at": iso}``.
    The latest event wins, so a remove after the last add means no doing.
    Timestamps are compared as strings (ISO-8601 UTC sorts lexicographically).
    """
    want = str(label).lower()
    adds: list[str] = []
    removes: list[str] = []
    for event in _norm(events):
        if str(event.get("label", "")).lower() != want:
            continue
        action = str(event.get("action", "")).lower()
        at = str(event.get("at", ""))
        if not at:
            continue
        if action == "labeled":
            adds.append(at)
        elif action in ("unlabeled", "removed"):
            removes.append(at)
    labeled_at = max(adds) if adds else None
    removed_at = max(removes) if removes else None
    has_doing = bool(adds) and (removed_at is None or labeled_at > removed_at)
    return {
        "has_doing": has_doing,
        "labeled_at": labeled_at,
        "removed_at": removed_at,
        "source": "platform_events",
    }


def gitee_operate_log_events(logs: Any) -> list[dict]:
    """Normalize Gitee `/operate_logs` entries into label events."""
    out: list[dict] = []
    for entry in _norm(logs):
        action = str(entry.get("action", "")).lower()
        label = entry.get("label") or ""
        if isinstance(label, dict):
            label = label.get("name", "")
        if "label" in action:
            out.append({
                "action": "labeled" if "un" not in action and "remove" not in action else "unlabeled",
                "label": str(label),
                "at": str(entry.get("created_at") or entry.get("at") or ""),
            })
    return out


def github_timeline_events(events: Any) -> list[dict]:
    """Normalize GitHub timeline events into label events."""
    out: list[dict] = []
    for entry in _norm(events):
        name = str(entry.get("event", "")).lower()
        if name not in ("labeled", "unlabeled"):
            continue
        label = entry.get("label") or ""
        if isinstance(label, dict):
            label = label.get("name", "")
        out.append({
            "action": name,
            "label": str(label),
            "at": str(entry.get("created_at") or ""),
        })
    return out


def degraded_result(reason: str) -> dict:
    """Fail-closed reading result: never claim absence on a read failure."""
    return {
        "has_doing": None,
        "labeled_at": None,
        "removed_at": None,
        "source": "unavailable",
        "degraded": True,
        "reason": str(reason)[:200],
    }


def read_doing_time(
    platform: str,
    number: str,
    *,
    target: str = "issue",
    events: Any = None,
    reader: Callable[[str, str, str], Any] | None = None,
) -> dict:
    """Read doing-label timestamps for an issue or PR.

    With ``events`` supplied, the call is pure (no network) and used by tests.
    Otherwise ``reader(platform, target, number)`` must return raw platform
    log entries; any exception is converted to a degraded result.
    """
    if events is not None:
        normalized = (gitee_operate_log_events if platform == "gitee"
                      else github_timeline_events)(events)
        return doing_label_events(normalized)
    if reader is None:
        return degraded_result("no_reader")
    try:
        raw = reader(platform, target, str(number))
    except Exception as exc:  # transport/read failure => debt, not absence
        return degraded_result(str(exc))
    if not isinstance(raw, dict) or not raw.get("ok"):
        return degraded_result((raw or {}).get("error", "read_failed") if isinstance(raw, dict) else "read_failed")
    normalized = (gitee_operate_log_events if platform == "gitee"
                  else github_timeline_events)(raw.get("events"))
    return doing_label_events(normalized)


def audit_takeover(raw_key: str, payload: dict, project: str | Path | None = None) -> Path:
    """Append a takeover audit record; returns the audit file path."""
    root = Path(project or os.environ.get("FREELY_PROJECT_ROOT") or os.getcwd())
    path = root / ".freely" / "run" / "doing-label-api-audit.jsonl"
    path.parent.mkdir(parents=True, exist_ok=True)
    record = {
        "raw_key": raw_key,
        "action": "takeover",
        "at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        **payload,
    }
    with path.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(record, ensure_ascii=False, sort_keys=True) + "\n")
    return path


def takeover_plan(before: dict) -> dict:
    """Pure: takeover must remove-then-add to refresh the platform clock."""
    return {
        "steps": ["release", "claim"],
        "previous_labeled_at": before.get("labeled_at"),
        "reason": "platform add is idempotent; remove is required to refresh timestamp",
    }


def doing_since(status: dict, times: dict[str, dict]) -> str | None:
    """Producer for merge_lane.classify_pr: newest doing timestamp or None.

    ``times`` maps platform -> read_doing_time result. Degraded platforms are
    skipped (never treated as an empty/old label); a degraded result means the
    caller must not make a takeover decision.
    """
    stamps: list[str] = []
    for platform, observation in (status.get("platforms") or {}).items():
        if not observation.get("doing"):
            continue
        info = times.get(platform) or {}
        if info.get("degraded"):
            continue
        at = info.get("labeled_at")
        if at:
            stamps.append(str(at))
    return max(stamps) if stamps else None
