#!/usr/bin/env python3
"""`freely feedback relabel` — reclassify severity/kind on an existing raw issue.

raw-20261210T102705Z. Before this, `feedback edit` only touched title/body, so a
raw issue's severity/kind could not be changed after creation through any
supported `freely` command: the only way was to hand-edit platform labels (which
desync the `<!-- freely-raw-meta -->` snapshot) or to run the internal
`platform-adapter.py pull` three-step dance.

This module owns the whole write path so the `freely` monolith only needs a thin
`relabel)` dispatch (see AGENTS.md: do not grow the monolith).

Semantics (kept identical to `feedback create`):
  * severity  -> raw frontmatter `severity` field + `severity/Pn` platform label
  * kind      -> body `<!-- workflow_kind: fix|feature -->` marker (the platform
                 `kind/*` label stays `kind/raw`, exactly as create does)

Conflict policy (reuses platform-adapter.severity_from_replicas): two different
*explicit* severity labels across platforms is a hard conflict -> fail closed,
never guess one.
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import os
import re
import sys
from pathlib import Path

_HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(_HERE))

VALID_SEVERITIES = ("P0", "P1", "P2")
VALID_KINDS = ("fix", "feature")


class RelabelError(Exception):
    """A user-facing refusal (bad args, conflict, unreadable platform)."""


def _load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, str(path))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _adapter():
    return _load_module("relabel_platform_adapter", _HERE / "platform-adapter.py")


def _contract():
    return _load_module("relabel_issue_create_contract", _HERE / "issue_create_contract.py")


def normalize_severity(value: str) -> str:
    v = str(value or "").strip().upper()
    if v not in VALID_SEVERITIES:
        raise RelabelError(f"invalid severity {value!r}; expected one of {'/'.join(VALID_SEVERITIES)}")
    return v


def normalize_kind(value: str) -> str:
    v = str(value or "").strip().lower()
    if v not in VALID_KINDS:
        raise RelabelError(f"invalid kind {value!r}; expected one of {'/'.join(VALID_KINDS)}")
    return v


def _local_issue_path(project: Path, raw_key: str) -> Path:
    return project / "docs" / "B1-docs" / f"raw-{raw_key}" / "issue.md"


def _read_local(project: Path, raw_key: str) -> dict | None:
    path = _local_issue_path(project, raw_key)
    if not path.is_file():
        return None
    text = path.read_text(encoding="utf-8").replace("\r\n", "\n")
    parts = text.split("---\n", 2)
    if len(parts) < 3:
        return None
    import yaml
    metadata = yaml.safe_load(parts[1]) or {}
    body = parts[2]
    wk_match = re.search(r"^workflow_kind:\s*(\S+)\s*$", body, re.MULTILINE)
    workflow_kind = wk_match.group(1) if wk_match else "fix"
    # human body = body minus the workflow_kind marker line
    human = re.sub(r"^workflow_kind:\s*\S+\s*$\n?", "", body, count=1, flags=re.MULTILINE)
    return {
        "path": path,
        "metadata": metadata,
        "workflow_kind": workflow_kind,
        "human_body": human,
        "platform_ids": metadata.get("platform_ids") or {},
    }


def _resolve_platform_ids(adapter, raw_key: str, local: dict | None) -> dict:
    if local and local.get("platform_ids"):
        return local["platform_ids"]
    found = adapter.search_raw_issue(raw_key) or {}
    ids = {}
    for platform, info in found.items():
        if not isinstance(info, dict):
            continue
        num = info.get("issue_number")
        if num not in (None, ""):
            ids[platform] = {"issue_id": str(num)}
    return ids


def _read_replicas(adapter, platform_ids: dict) -> dict:
    """Return {platform: {title, body, labels}} for readable replicas."""
    replicas = {}
    for platform, info in platform_ids.items():
        issue_id = str(info.get("issue_id", "")) if isinstance(info, dict) else str(info or "")
        if not issue_id:
            continue
        try:
            data = adapter.fetch_issue(platform, issue_id) or {}
        except Exception:
            data = {}
        if data:
            replicas[platform] = {
                "issue_id": issue_id,
                "title": str(data.get("title", "") or ""),
                "body": str(data.get("body", "") or ""),
                "labels": list(data.get("labels") or []),
            }
    return replicas


def _check_severity_conflict(adapter, replicas: dict) -> None:
    """Fail closed if the platforms disagree on an explicit severity label."""
    readable = {}
    for platform, info in replicas.items():
        readable[platform] = {"labels": info.get("labels") or []}
    if not readable:
        return
    try:
        adapter.severity_from_replicas(readable)
    except ValueError as exc:
        raise RelabelError(
            f"severity label conflict across platforms ({exc}); "
            "resolve the divergence before relabelling"
        ) from exc


def _rejoin_body(contract, local_id: str, title: str, metadata: dict,
                 workflow_kind: str, human_body: str) -> str:
    markdown = f"workflow_kind: {workflow_kind}\n\n{human_body.lstrip(chr(10))}"
    return contract.platform_body(local_id, title, metadata, markdown)


def relabel(raw_key: str, *, severity: str | None = None, kind: str | None = None,
            project: str | Path | None = None, adapter=None) -> dict:
    """Apply severity and/or kind reclassification. Returns a result dict."""
    if not severity and not kind:
        raise RelabelError("at least one of --severity or --kind is required")

    new_severity = normalize_severity(severity) if severity else None
    new_kind = normalize_kind(kind) if kind else None

    project = Path(project or os.environ.get("FREELY_PROJECT_ROOT") or os.getcwd()).resolve()
    local_id = f"raw-{raw_key}"
    adapter = adapter or _adapter()
    contract = _contract()

    local = _read_local(project, raw_key)
    platform_ids = _resolve_platform_ids(adapter, raw_key, local)
    if not platform_ids:
        raise RelabelError(f"no platform replica found for raw-{raw_key}")

    replicas = _read_replicas(adapter, platform_ids)
    if not replicas:
        raise RelabelError(f"platform replica for raw-{raw_key} is unreadable; cannot relabel safely")
    _check_severity_conflict(adapter, replicas)

    # Establish the current truth: prefer local frontmatter, fall back to a
    # replica body's machine metadata so a platform-only raw can still relabel.
    metadata: dict = {}
    workflow_kind = "fix"
    human_body = ""
    title = ""
    if local:
        metadata = dict(local["metadata"])
        workflow_kind = local["workflow_kind"]
        human_body = local["human_body"]
        title = str(metadata.get("title", "") or "")
    else:
        for info in replicas.values():
            try:
                md, wk, _ = contract.parse_machine_metadata(info["body"])
            except Exception:
                md, wk = {}, ""
            if md:
                metadata = dict(md)
                workflow_kind = wk or "fix"
                title = info["title"]
                break
        if not metadata:
            # minimal but legal metadata derived from the first replica
            info = next(iter(replicas.values()))
            metadata = {"local_id": local_id, "kind": "raw", "phase_state": "proposed"}
            title = info["title"]
        # Recover the human body from the replica (strip machine header + kind)
        _, human_body = contract.split_workflow_kind(replicas[next(iter(replicas))]["body"])

    if new_severity:
        metadata["severity"] = new_severity
    if new_kind:
        workflow_kind = new_kind

    new_body = _rejoin_body(contract, local_id, title, metadata, workflow_kind, human_body)

    # ── platform writes ──
    results: dict[str, dict] = {}
    for platform, info in replicas.items():
        issue_id = info["issue_id"]
        res: dict = {}
        try:
            res["body"] = adapter._safe(adapter._handler_for(platform).update_issue,
                                        issue_id, title, new_body)
        except Exception as exc:  # pragma: no cover - defensive
            res["body"] = {"status": "error", "error": str(exc)[:200]}
        if new_severity:
            handler = adapter._handler_for(platform)
            removed = []
            # Remove any existing severity/* label, then add the new one.
            for label in info.get("labels") or []:
                if str(label).strip().lower().startswith("severity/"):
                    try:
                        adapter._safe(handler.remove_label, issue_id, str(label))
                        removed.append(str(label))
                    except Exception:
                        pass
            try:
                res["label"] = adapter._safe(handler.add_label, issue_id, f"severity/{new_severity}")
            except Exception as exc:  # pragma: no cover - defensive
                res["label"] = {"status": "error", "error": str(exc)[:200]}
            res["removed_labels"] = removed
        results[platform] = res

    # ── local issue.md write-back (only if it exists) ──
    local_updated = False
    if local:
        import yaml
        fm = dict(local["metadata"])
        if new_severity:
            fm["severity"] = new_severity
        fm["updated_at"] = _utcnow()
        path = local["path"]
        original = path.read_text(encoding="utf-8").replace("\r\n", "\n")
        parts = original.split("---\n", 2)
        tail = parts[2]
        if new_kind:
            tail = re.sub(r"^workflow_kind:\s*\S+\s*$", f"workflow_kind: {new_kind}",
                          tail, count=1, flags=re.MULTILINE)
        new_text = "---\n" + yaml.safe_dump(fm, allow_unicode=True, sort_keys=False) + "---\n" + tail
        path.write_text(new_text, encoding="utf-8")
        local_updated = True

    return {
        "raw_key": raw_key,
        "severity": new_severity,
        "kind": new_kind,
        "platforms": sorted(results),
        "results": results,
        "local_updated": local_updated,
    }


def _utcnow() -> str:
    from datetime import datetime, timezone
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(prog="freely feedback relabel")
    parser.add_argument("--raw-key", required=True)
    parser.add_argument("--severity", default="")
    parser.add_argument("--kind", default="")
    parser.add_argument("--project", default="")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)

    raw_key = str(args.raw_key).strip()
    raw_key = raw_key[4:] if raw_key.startswith("raw-") else raw_key
    try:
        result = relabel(raw_key, severity=args.severity or None, kind=args.kind or None,
                         project=args.project or None)
    except RelabelError as exc:
        print(f"[relabel] ERROR: {exc}", file=sys.stderr)
        return 1

    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        bits = []
        if result["severity"]:
            bits.append(f"severity={result['severity']}")
        if result["kind"]:
            bits.append(f"kind={result['kind']}")
        print(f"[relabel] raw-{raw_key}: {' '.join(bits)} → {', '.join(result['platforms'])}")
        print(f"[relabel] local issue.md updated: {result['local_updated']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
