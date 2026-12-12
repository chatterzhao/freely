#!/usr/bin/env python3
"""Execute strict raw lifecycle effects for shell command adapters."""
from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

from raw_metadata_contract import (
    MetadataValidationError,
    read_issue,
    transition as contract_transition,
    transition_issue,
    write_issue,
)


def _primary_child(metadata: dict[str, object], root_dir: str) -> tuple[str, str]:
    children = metadata.get("promoted_children")
    if not isinstance(children, list) or not children:
        raise MetadataValidationError("promotion finalize requires promoted children")
    issue_root = Path(root_dir) / "docs/B2-docs"
    for child in children:
        issue_id = str(child)
        if not issue_id.startswith("I-"):
            continue
        matches = sorted(issue_root.rglob(f"{issue_id}*.md"))
        if matches:
            return issue_id, matches[0].relative_to(root_dir).as_posix()
    raise MetadataValidationError("no promoted child has a canonical issue file")


def transition(arguments: list[str]) -> int:
    file_path, event, root_dir, issue_id, issue_path, source_candidate, at, note = arguments
    payload = {"at": at}
    for key, value in (
        ("issue_id", issue_id),
        ("issue_path", issue_path),
        ("source_candidate", source_candidate),
        ("note", note),
    ):
        if value:
            payload[key] = value
    transition_issue(file_path, event, base_dir=root_dir, **payload)
    return 0


def finalize(arguments: list[str]) -> int:
    file_path, root_dir, at = arguments
    metadata, _ = read_issue(file_path)
    issue_id, issue_path = _primary_child(metadata, root_dir)
    transition_issue(
        file_path,
        "promotion_finalized",
        base_dir=root_dir,
        issue_id=issue_id,
        issue_path=issue_path,
        at=at,
    )
    return 0


def _report_platform_statuses(results: object) -> None:
    if not isinstance(results, dict):
        return
    for platform in sorted(results):
        item = results[platform] if isinstance(results[platform], dict) else {}
        status = item.get("status", "unknown")
        detail = item.get("error", "")
        suffix = f" ({detail})" if detail else ""
        print(f"[raw-lifecycle] close {platform}: {status}{suffix}", file=sys.stderr)
        # raw-20261212T054514Z: surface the platform-aware diagnosis so an
        # operator can tell "issue absent" from "already closed" without
        # guessing (the bare gitee 404 was previously an empty string).
        guidance = item.get("guidance", "")
        if guidance:
            for line in str(guidance).splitlines():
                print(f"[raw-lifecycle]   {line}", file=sys.stderr)


# The platform close reason is a property of the LOCAL terminal phase, not of
# the command that happens to run the close. GitHub records `not planned` for a
# dropped judgement and `completed` for an absorbed one; the adapter only
# executes what it is told (raw-20261129T083916Z).
_PLATFORM_CLOSE_REASONS = {"absorbed": "completed", "dropped": "not planned"}


def _close_reason_for(metadata: dict[str, object]) -> str:
    phase = str(metadata.get("phase_state") or "").strip()
    reason = _PLATFORM_CLOSE_REASONS.get(phase)
    if not reason:
        raise ValueError(f"no platform close reason for phase_state={phase!r}")
    return reason


def close_platforms(arguments: list[str]) -> int:
    file_path, root_dir = arguments
    metadata, body = read_issue(file_path)
    platform_ids = metadata.get("platform_ids")
    if not isinstance(platform_ids, dict) or not platform_ids:
        raise ValueError("strict raw has no platform_ids")

    from datetime import datetime, timezone

    closed_at = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    # Phase 1 — validate locally, without any side effect. Running the pure
    # transition produces both the verdict and the exact metadata to persist,
    # so a non-terminal raw fails here and no platform is touched.
    target = contract_transition(
        metadata, "platform_closed", base_dir=root_dir, at=closed_at
    )
    # Same rule for the reason: a phase without a platform meaning must fail
    # here too, never after the platform has already been written.
    close_reason = _close_reason_for(metadata)

    # Phase 1b — B1 terminal-record gate (raw-20261208T074051Z): a raw may only
    # be closed on platforms with a committed B1 absorbed/dropped record that
    # is on develop or on an open PR to develop. This upgrades the old
    # metadata-only gate; no platform write happens on failure.
    from raw_closeout_gate import assert_legal_raw_close
    local_id_for_gate = str(metadata.get("local_id") or f"raw-{Path(file_path).parent.name}")
    assert_legal_raw_close(local_id_for_gate, root_dir, require_committed=True)

    # Phase 2 — perform the platform write.
    adapter = Path(root_dir) / "docs/system/workspace/scripts/sync/platform-adapter.py"
    environment = dict(os.environ, FREELY_PROJECT_ROOT=root_dir)
    # Same reconciliation as the linked path. `close-multi` reported
    # "no issue_id for <platform>" for every raw whose mapping predates a
    # platform being configured (544 raws only ever mapped github), which now
    # aborts the merge instead of being ignored. `close-local-id` resolves the
    # raw by title on each platform and treats "no replica here" as absent.
    local_id = str(metadata.get("local_id") or f"raw-{Path(file_path).parent.name}")
    result = subprocess.run(
        [sys.executable, str(adapter), "close-local-id", local_id,
         json.dumps(platform_ids), "raw", close_reason],
        env=environment,
        capture_output=True,
        text=True,
    )
    if result.stdout.strip():
        print(result.stdout.strip())
    if result.stderr.strip():
        print(result.stderr.strip(), file=sys.stderr)

    try:
        payload = json.loads(result.stdout.strip() or "{}")
    except json.JSONDecodeError:
        payload = {}

    # The adapter owns the 0/3/1 classification (`_close_exit_code`). Here we
    # only refuse to certify success it cannot back up: rc 0 must come with
    # every platform actually closed.
    all_closed = (
        isinstance(payload, dict)
        and payload
        and all(
            isinstance(item, dict) and item.get("status") in ("closed", "absent")
            for item in payload.values()
        )
    )
    code = result.returncode
    if code == 0 and not all_closed:
        code = 1

    if code != 0:
        _report_platform_statuses(payload)
        if code == 3:
            print(
                "[raw-lifecycle] platform close is PARTIAL: at least one platform "
                "is still open; platform_state left unchanged for an idempotent retry",
                file=sys.stderr,
            )
        else:
            print(
                "[raw-lifecycle] platform close failed on every platform; "
                "platform_state left unchanged",
                file=sys.stderr,
            )
        return code

    # Phase 3 — persist the state computed before the platform write, then
    # phase 4 — report through the exit code returned above.
    write_issue(file_path, target, body, base_dir=root_dir)
    return 0


def close_linked(arguments: list[str]) -> int:
    """Close every platform replica of a kind=linked (I-*) document.

    A linked document carries its own field set (kind: linked, promoted_from,
    pre_tests_path, ...), so it cannot go through the strict RAW validator that
    close-platforms uses - that mismatch made every "`issue-sync close I-*`"
    fail with "raw metadata fields are missing, extra, or reordered" and left
    every linked replica OPEN forever.

    The local validation is deliberately as strict as close_platforms' Phase 1:
    a linked issue is only retireable once B2 has completed it. `issue-sync
    batch` drives the retirement with the SAME phase_state == completed
    predicate, so there is one policy rather than a second bypass channel.

    The platform write is identical (adapter close-multi). Local state is
    retired through the fields the project actually drives on: phase_state and
    platform_state.
    """
    file_path, root_dir = arguments
    metadata, body = read_issue(file_path)
    if str(metadata.get("kind")) != "linked":
        raise ValueError("close-linked requires a kind: linked document")

    # Phase 1 - validate locally, with ZERO platform writes on failure.
    phase = str(metadata.get("phase_state", "") or "")
    if phase != "completed":
        raise ValueError(
            f"linked issue is not completed (phase_state={phase!r}); "
            "only completed I-* issues may be retired"
        )
    root = Path(root_dir)
    for field, kind in (("pre_tests_path", "file"),
                        ("verification_artifact_dir", "dir")):
        value = str(metadata.get(field, "") or "")
        if not value:
            raise ValueError(f"linked issue has no {field}")
        candidate = root / value
        if kind == "file" and not candidate.is_file():
            raise ValueError(f"linked issue {field} does not resolve: {value}")
        if kind == "dir" and not candidate.is_dir():
            raise ValueError(f"linked issue {field} does not resolve: {value}")
    # An EMPTY mapping is exactly the case close-local-id exists for: the
    # replica was created before platform_ids existed (or by a duplicate run).
    # Refusing here made those documents unreachable by any packaged command,
    # so the gate's repair instruction could never succeed (raw-20261125T071429Z).
    platform_ids = metadata.get("platform_ids")
    if not isinstance(platform_ids, dict):
        platform_ids = {}
    for name, ref in platform_ids.items():
        if not isinstance(ref, dict) or not str(ref.get("issue_id", "") or ""):
            raise ValueError(f"linked issue platform_ids.{name} has no issue_id")

    from datetime import datetime, timezone

    local_id = str(metadata.get("local_id") or Path(file_path).stem)
    adapter = Path(root_dir) / "docs/system/workspace/scripts/sync/platform-adapter.py"
    environment = dict(os.environ, FREELY_PROJECT_ROOT=root_dir)
    # close-local-id reconciles the document mapping with what the platform
    # actually holds: replicas created before the mapping existed (or duplicated
    # by an unscoped run) are closed too (raw-20261125T071429Z). `close-multi`
    # only ever saw the mapping, so those replicas stayed OPEN while the local
    # cache was written `closed`.
    result = subprocess.run(
        [sys.executable, str(adapter), "close-local-id", local_id,
         json.dumps(platform_ids), "linked"],
        env=environment,
        capture_output=True,
        text=True,
    )
    if result.stdout.strip():
        print(result.stdout.strip())
    if result.stderr.strip():
        print(result.stderr.strip(), file=sys.stderr)

    try:
        payload = json.loads(result.stdout.strip() or "{}")
    except json.JSONDecodeError:
        payload = {}

    # "absent" = platform readable, no replica exists: nothing to close, healthy.
    # Only "error" blocks certification.
    all_closed = (
        isinstance(payload, dict)
        and payload
        and all(
            isinstance(item, dict) and item.get("status") in ("closed", "absent")
            for item in payload.values()
        )
    )
    code = result.returncode
    if code == 0 and not all_closed:
        code = 1
    if code != 0:
        _report_platform_statuses(payload)
        print(
            "[raw-lifecycle] linked platform close did not finish; local state left unchanged",
            file=sys.stderr,
        )
        return code

    import yaml

    # Retire through the fields the project actually drives on: phase_state is
    # the batch predicate, platform_state is the batch skip predicate. Do NOT
    # introduce a `status: closed` second source of truth.
    metadata["phase_state"] = "completed"
    metadata["platform_state"] = "closed"
    metadata["updated_at"] = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    rendered = yaml.safe_dump(
        dict(metadata), default_flow_style=False, allow_unicode=True, sort_keys=False
    ).strip()
    Path(file_path).write_text(f"---\n{rendered}\n---{body}", encoding="utf-8")
    return 0


def main(arguments: list[str]) -> int:
    if not arguments:
        raise SystemExit("usage: raw_lifecycle_effects.py transition|finalize|close-platforms|close-linked ...")
    command, *payload = arguments
    try:
        if command == "transition" and len(payload) == 8:
            return transition(payload)
        if command == "finalize" and len(payload) == 3:
            return finalize(payload)
        if command == "close-platforms" and len(payload) == 2:
            return close_platforms(payload)
        if command == "close-linked" and len(payload) == 2:
            return close_linked(payload)
    except (MetadataValidationError, ValueError) as error:
        print(f"[raw-lifecycle] {error}", file=sys.stderr)
        return 1
    raise SystemExit(f"invalid raw lifecycle effect arguments: {command}")


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
