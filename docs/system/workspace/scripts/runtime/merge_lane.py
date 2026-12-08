#!/usr/bin/env python3
"""Dedicated pr-merge lane scheduling (raw-20261208T152157Z).

Minimal, gate-preserving core:
  * stop_after() reads [workflow] stop_after from .freely/config.toml
    (default 'full'; 'pr_create' means the worker hands off before pr-merge).
  * find_mergeable_prs() lists OPEN PRs targeting develop that a merge agent
    may pick up. A PR labelled `doing` is skipped unless the label is older
    than the configured takeover timeout, in which case it is reported as
    `takeover_eligible` (the caller must use `wt-adopt-pr --take-over --reason`
    to record the audit trail).

This module never merges and never weakens any pr-merge / promotion gate.
"""
from __future__ import annotations

import datetime as _dt
import os
import sys
from typing import Any

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from freely_config import read_config  # noqa: E402

DEFAULT_STOP_AFTER = "full"
VALID_STOP_AFTER = ("full", "pr_create")
DEFAULT_TAKEOVER_SECS = 3600


def stop_after(project: str) -> str:
    value = str(read_config(project).get("workflow", {}).get("stop_after", DEFAULT_STOP_AFTER) or DEFAULT_STOP_AFTER)
    return value if value in VALID_STOP_AFTER else DEFAULT_STOP_AFTER


def takeover_timeout_secs(project: str) -> int:
    try:
        return max(0, int(read_config(project).get("workflow", {}).get("merge_takeover_secs", DEFAULT_TAKEOVER_SECS)))
    except (TypeError, ValueError):
        return DEFAULT_TAKEOVER_SECS


def classify_pr(*, number: str, head: str, base: str, state: str,
                doing_since: str | None, now: _dt.datetime | None = None,
                timeout_secs: int = DEFAULT_TAKEOVER_SECS) -> dict[str, Any]:
    """Classify one PR for the merge lane. Pure function, no platform I/O."""
    result: dict[str, Any] = {
        "number": str(number), "head": head, "base": base, "state": str(state).upper(),
        "decision": "skip", "reason": "",
    }
    if result["state"] != "OPEN" or base != "develop":
        result["reason"] = "not an open PR targeting develop"
        return result
    if not doing_since:
        result["decision"] = "pickup"
        result["reason"] = "open, no doing claim"
        return result
    age = _label_age_secs(doing_since, now)
    if age >= timeout_secs:
        result["decision"] = "takeover_eligible"
        result["reason"] = f"doing claim older than {timeout_secs}s"
    else:
        result["reason"] = "doing claim active"
    return result


def _label_age_secs(since: str, now: _dt.datetime | None) -> int:
    try:
        ts = _dt.datetime.fromisoformat(since.replace("Z", "+00:00"))
        if ts.tzinfo is None:
            ts = ts.replace(tzinfo=_dt.timezone.utc)
        ref = now or _dt.datetime.now(_dt.timezone.utc)
        if ref.tzinfo is None:
            ref = ref.replace(tzinfo=_dt.timezone.utc)
        return max(0, int((ref - ts).total_seconds()))
    except (ValueError, TypeError):
        return 0


def find_mergeable_prs(prs: list[dict[str, Any]], *, timeout_secs: int = DEFAULT_TAKEOVER_SECS,
                       now: _dt.datetime | None = None) -> list[dict[str, Any]]:
    """Classify a list of PR dicts (number/head/base/state/doing_since)."""
    return [classify_pr(number=str(p.get("number", "")), head=str(p.get("head", "")),
                        base=str(p.get("base", "")), state=str(p.get("state", "")),
                        doing_since=p.get("doing_since"), now=now, timeout_secs=timeout_secs)
            for p in prs]


if __name__ == "__main__":
    import json
    project = sys.argv[1] if len(sys.argv) > 1 else os.getcwd()
    print(json.dumps({"stop_after": stop_after(project),
                      "takeover_timeout_secs": takeover_timeout_secs(project)}, indent=2))
