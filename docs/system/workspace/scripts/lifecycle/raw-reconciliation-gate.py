#!/usr/bin/env python3
"""Read-only lifecycle gate for a configured raw replica set."""
from __future__ import annotations

import argparse
import importlib.util
import json
import os
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCRIPTS = HERE.parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(SCRIPTS / "sync"))
sys.path.insert(0, str(SCRIPTS / "runtime"))
from issue_create_contract import platform_body
from platform_roles import resolve_roles
from raw_metadata_contract import read_issue
from raw_reconciliation import inline_comment_texts, non_canonical_title_diagnostic, reconcile
from raw_title_contract import find_local_heading
from replica_registry import unregistered_replica_diagnostics


def _load_adapter():
    path = SCRIPTS / "sync" / "platform-adapter.py"
    spec = importlib.util.spec_from_file_location("platform_adapter", path)
    module = importlib.util.module_from_spec(spec)
    assert spec and spec.loader
    spec.loader.exec_module(module)
    return module


def _local_record(path: Path, raw_key: str) -> dict:
    metadata, body = read_issue(path)
    # #4269: only a real Markdown H1 counts. A bare `^#\s+` regex also matched
    # `# -> StateFileError: ...` comments INSIDE python code blocks, which made
    # this gate borrow a code comment as the LOCAL title and drop every line
    # before it — a healthy raw was then reported as content_diverged.
    heading = find_local_heading(body)
    heading_title = heading[0] if heading else ""
    # `bin/issue-sync`'s `_issue_title` prefers a declared `issue_title` over
    # the H1, so the projection below must too or those documents would report
    # a divergence the push path can never produce.
    declared_title = metadata.get("issue_title")
    title = str(declared_title) if declared_title and str(declared_title) != "None" else heading_title
    declared = metadata.get("labels")
    # Labels are platform-side presentation state. A raw document only asserts
    # them when it explicitly declares a `labels` frontmatter field; deriving
    # kind/* for legacy unlabelled raws would invent a fact and diverge from
    # platform copies that predate the label pipeline (#4151 has no labels).
    labels = [str(item) for item in declared] if isinstance(declared, list) else []
    local_id = metadata.get("local_id", raw_key)
    return {
        "raw_key": local_id,
        "title": title,
        # Every writer pushes `issue_create_contract.platform_body()`, which caps
        # the human body at BODY_MAX_LINES. Observing the unprojected markdown
        # instead made any raw longer than that cap permanently content_diverged
        # (raw-20261204T124211Z), so the gate compares what a push would write.
        "body": platform_body(local_id, title, metadata, body),
        # raw-20261208T110554Z: `phase_state` is the lifecycle state
        # (proposed -> absorbed), not the platform mirror state. Using it here
        # made every absorbed raw with an OPEN platform replica look divergent,
        # deadlocking pr-create against the closeout gate's open-PR requirement.
        # Legacy docs without `platform_state` keep the old fallback.
        "state": metadata.get("platform_state") or metadata.get("phase_state", ""),
        "labels": labels,
        # platform_body() drops the comment channel from the body projection, so
        # the inline blocks must be handed over explicitly or the comment
        # dimension collapses to empty.
        "comments": inline_comment_texts(body),
    }


def local_checks_enabled(require_local: bool, dropped_docs_only: bool,
                         absorbed_pending_close: bool = False) -> bool:
    """Whether the LOCAL dimension participates in reconciliation.

    A dropped closeout document is judgment evidence, not a platform mirror:
    it carries no H1 and its body deliberately differs from the original
    issue.  Comparing it field-by-field is a category error (raw-20261129T064402Z),
    so callers pass ``--dropped-docs-only`` to skip that dimension while every
    platform-to-platform fact stays fail-closed.
    """
    # absorbed-pending-close (raw-20261208T112238Z): the local mirror projects
    # `closed` from absorbed while the platform issue is still open (platform
    # close is gated on a PR to develop, which itself needs this gate to pass).
    # Skip ONLY the local dimension; every platform-to-platform fact stays
    # fail-closed. The caller records sync-debt by leaving the platform open.
    return bool(require_local and not dropped_docs_only and not absorbed_pending_close)


def frontmatter_role_observation(metadata: dict, primary: str) -> dict | None:
    """Config roles are the fact; a raw's frontmatter role copy is observation.

    raw-20261212T045433Z §A9 (IL1YL4 residue): a document can carry a
    ``primary_platform``/``channel`` pair from an earlier platform topology.
    It must never override the configured role (that would be a second truth
    source), but the divergence is real recordable debt, so it is surfaced
    instead of being silently ignored. Non-blocking by design: the configured
    primary still decides every write, read and gate fact.
    """
    declared = str(metadata.get("primary_platform") or "").strip()
    if not primary or not declared or declared == primary:
        return None
    return {
        "scope": "local",
        "code": "frontmatter_primary_platform_conflict",
        "detail": (f"frontmatter primary_platform={declared!r} disagrees with the "
                   f"configured primary platform={primary!r}; config wins, the "
                   f"frontmatter field is observation-only debt"),
        "blocking": False,
        "sync_debt": True,
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--project", required=True)
    parser.add_argument("--raw-key", required=True)
    parser.add_argument("--require-local", action="store_true")
    parser.add_argument(
        "--dropped-docs-only",
        action="store_true",
        help="dropped closeout docs are judgment evidence, not platform mirrors: "
             "skip the LOCAL dimension; platform facts still block",
    )
    parser.add_argument(
        "--absorbed-pending-close",
        action="store_true",
        help="absorbed raw whose platform issue is still open (pending close after "
             "PR merge): skip ONLY the local dimension; platform facts still block",
    )
    parser.add_argument(
        "--allow-degraded",
        action="store_true",
        help="permit unreadable replicas, recording them as debt; facts still block",
    )
    args = parser.parse_args()
    project = Path(args.project).resolve()
    os.environ.setdefault("FREELY_PROJECT_ROOT", str(project))
    adapter = _load_adapter()
    local_path = project / "docs" / "B1-docs" / f"raw-{args.raw_key}" / "issue.md"
    check_local = local_checks_enabled(
        args.require_local, args.dropped_docs_only, args.absorbed_pending_close
    )
    local = _local_record(local_path, args.raw_key) if (check_local and local_path.is_file()) else None
    replicas = adapter.discover_raw_replicas(args.raw_key)
    configured = adapter.configured_platforms()
    # Role truth: config.toml is the baseline, explicit env wins. Gate
    # subprocesses launched by wt-create do not inherit the runtime's sourced
    # config, so reading os.environ alone degrades to legacy all-platform mode
    # and a missing intake replica wrongly blocks the worktree (raw-...080723Z).
    # raw-20261212T045433Z §A: this was a second inline copy of the adapter's
    # config→roles merge. Consume the single shared entry point instead so a
    # new platform or a config change cannot drift between gate and adapter.
    role_env = adapter.role_env_with_config()
    roles = resolve_roles(configured, role_env)
    receipt = reconcile(
        raw_key=args.raw_key,
        configured_platforms=configured,
        replicas=replicas,
        local=local,
        allow_degraded=args.allow_degraded,
        primary_platform=roles.primary,
        intake_platforms=roles.intake,
    )
    # raw-20261209T083444Z: a replica that exists on a configured platform but
    # is absent from the document's platform_ids used to collapse into a silent
    # "skipped" during issue-sync update, so a stale/closed copy could drift
    # forever. Surface it as a first-class, fail-closed diagnostic.
    if local_path.is_file():
        _meta, _ = read_issue(local_path)
        _platform_ids = _meta.get("platform_ids") or {}
        unregistered = unregistered_replica_diagnostics(configured, replicas, _platform_ids)
        for item in unregistered:
            item = dict(item)
            item["suggested_command"] = f"freely issue-sync update {args.raw_key}"
            receipt["diagnostics"].append(item)
        if unregistered:
            receipt["ok"] = False
            receipt["decision"] = "block"
    if roles.diagnostics:
        # A misconfigured role is a configuration fact, not silent degradation
        # (LAWS.md 4f/4g). Fail closed and surface the reason.
        for detail in roles.diagnostics:
            receipt["diagnostics"].append({
                "scope": "configuration", "code": "role_config", "detail": detail,
            })
        receipt["ok"] = False
        receipt["decision"] = "block"
    if args.dropped_docs_only:
        # Auditability: a read-only gate must record that it skipped a dimension,
        # never degrade silently.
        receipt["lane"] = "dropped-docs-only"
        receipt["local_checks"] = "skipped"
    elif args.absorbed_pending_close:
        receipt["lane"] = "absorbed-pending-close"
        receipt["local_checks"] = "skipped"
        receipt["sync_debt"] = "platform close pending after PR merge"
    # Title identity is a fact just like divergence, but it stays a separate
    # diagnostic: callers may normalise it externally and re-run this gate.
    for platform, replica in replicas.items():
        diagnostic = non_canonical_title_diagnostic(platform, replica, args.raw_key)
        if diagnostic:
            receipt["diagnostics"].append(diagnostic)
    if any(item.get("code") == "non_canonical_title" for item in receipt["diagnostics"]):
        receipt["ok"] = False
        receipt["decision"] = "block"
    if check_local and local is None:
        receipt["ok"] = False
        receipt["diagnostics"].append({"scope": "local", "code": "missing_local", "detail": str(local_path)})
    elif check_local and not local.get("title"):
        # Fail with an actionable reason: the document has no real H1, so
        # `raw-issue-pull` (or a manual edit) must restore it. Never silently
        # fall back to a code comment and report a misleading divergence.
        receipt["ok"] = False
        receipt["diagnostics"].append({
            "scope": "local", "code": "missing_local_title",
            "detail": f"{local_path}: no H1 outside fenced code blocks; "
                      f"re-materialize with raw-issue-pull",
        })
    if check_local and local is not None:
        # Observation-only: the document's own role copy never overrides config.
        _local_meta, _ = read_issue(local_path)
        observation = frontmatter_role_observation(_local_meta, roles.primary)
        if observation:
            receipt["diagnostics"].append(observation)
            receipt.setdefault("debt", []).append({
                "kind": "frontmatter_role_copy",
                "detail": observation["detail"],
            })
    print(json.dumps(receipt, ensure_ascii=False, indent=2))
    return 0 if receipt["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
