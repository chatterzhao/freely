#!/usr/bin/env python3
"""raw-20261211T163827Z / 163835Z: stable local doing labels.

Local doing labels live in `.freely/state/doing-local.json`, which is NOT
rewritten by task-source-scan (unlike the manager scan snapshot). Each label
carries raw_key / marked_at / holder / reason / source. Scan output merges
these labels READ-ONLY; a label does not change until explicitly unmarked.

This fixes two dogfood gaps:
  - no official CLI to mark a task "doing" with a stable timestamp -> agent
    hand-wrote non-standard JSON fields that vanished on the next scan;
  - no stable place for the "marked_at" that drives the >1h steal policy.
"""
from __future__ import annotations

import argparse
import datetime as _dt
import json
import os
import sys
from pathlib import Path

STALE_SECONDS_DEFAULT = 3600  # 1 hour


def state_path(project: Path) -> Path:
    return project / ".freely" / "state" / "doing-local.json"


def _load(project: Path) -> dict:
    p = state_path(project)
    try:
        data = json.loads(p.read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else {}
    except (OSError, ValueError):
        return {}


def _save(project: Path, data: dict) -> None:
    p = state_path(project)
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
    os.replace(tmp, p)


def _now_iso() -> str:
    return _dt.datetime.now(_dt.timezone.utc).isoformat()


def mark(project: Path, raw_key: str, holder: str, reason: str,
         source: str = "scan-local") -> dict:
    data = _load(project)
    rec = {
        "raw_key": raw_key,
        "marked_at": _now_iso(),
        "holder": holder or os.environ.get("FREELY_SESSION_ID", ""),
        "reason": reason or "",
        "source": source,
    }
    labels = data.setdefault("labels", {})
    labels[raw_key] = rec
    _save(project, data)
    return rec


def unmark(project: Path, raw_key: str) -> bool:
    data = _load(project)
    labels = data.get("labels") or {}
    existed = raw_key in labels
    if existed:
        labels.pop(raw_key, None)
        _save(project, data)
    return existed


def get(project: Path, raw_key: str) -> dict | None:
    return (_load(project).get("labels") or {}).get(raw_key)


def is_stale(rec: dict | None, now: _dt.datetime | None = None,
             stale_seconds: int | None = None) -> bool:
    """True when the label's marked_at is older than the stale window."""
    if not rec:
        return False
    try:
        ttl = stale_seconds if stale_seconds is not None else int(
            os.environ.get("FREELY_DOING_STALE_SECONDS", str(STALE_SECONDS_DEFAULT)))
        marked = _dt.datetime.fromisoformat(str(rec["marked_at"]))
        if marked.tzinfo is None:
            marked = marked.replace(tzinfo=_dt.timezone.utc)
        now = now or _dt.datetime.now(_dt.timezone.utc)
        return (now - marked).total_seconds() >= ttl
    except (KeyError, ValueError, TypeError):
        return False


def merge_into_scan(project: Path, scan_payload: dict) -> dict:
    """READ-ONLY: annotate scan batches with local doing labels.

    Never writes the label state and never removes/updates batches. Adds a
    `local_doing` field to each batch whose key has a label, so task selection
    can exclude labelled items without re-scanning.
    """
    labels = _load(project).get("labels") or {}
    for batch in scan_payload.get("batches", []) or []:
        key = batch.get("key")
        rec = labels.get(key)
        if rec:
            batch["local_doing"] = {
                "marked_at": rec.get("marked_at", ""),
                "holder": rec.get("holder", ""),
                "reason": rec.get("reason", ""),
                "stale": is_stale(rec),
            }
    return scan_payload


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("action", choices=["mark", "unmark", "get", "stale"])
    ap.add_argument("raw_key")
    ap.add_argument("--project", default=os.getcwd())
    ap.add_argument("--holder", default="")
    ap.add_argument("--reason", default="")
    ap.add_argument("--source", default="scan-local")
    a = ap.parse_args()
    project = Path(a.project).resolve()
    if a.action == "mark":
        print(json.dumps(mark(project, a.raw_key, a.holder, a.reason, a.source), ensure_ascii=False))
    elif a.action == "unmark":
        print(json.dumps({"raw_key": a.raw_key, "removed": unmark(project, a.raw_key)}, ensure_ascii=False))
    elif a.action == "get":
        print(json.dumps(get(project, a.raw_key) or {}, ensure_ascii=False))
    elif a.action == "stale":
        print(json.dumps({"raw_key": a.raw_key, "stale": is_stale(get(project, a.raw_key))}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
