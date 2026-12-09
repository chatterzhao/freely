#!/usr/bin/env python3
"""Pure, fail-closed comparison of configured raw issue replicas."""
from __future__ import annotations

import hashlib
import re
import sys
from collections.abc import Iterable, Mapping
from pathlib import Path
from typing import Any

_SYNC = Path(__file__).resolve().parents[1] / "sync"
if str(_SYNC) not in sys.path:
    sys.path.insert(0, str(_SYNC))
from raw_title_contract import canonical_raw_title, is_canonical_raw_title  # noqa: E402

_RAW_PREFIX = re.compile(r"^raw-", re.IGNORECASE)
_SPACE = re.compile(r"\s+")
_COMMENT = re.compile(r"^#{3,4}\s+(?:comment|resolution)-[^\n]+$", re.IGNORECASE | re.MULTILINE)
# A comment block is its heading plus everything up to the next heading. System
# events (promote / promote_finalized) write these inline in the document body,
# so the body comparison must ignore them and the comment comparison must look at
# their content — otherwise a documented raw can never match its platform copies.
_COMMENT_BLOCK = re.compile(
    r"^#{3,4}[ \t]+(?:comment|resolution)-[^\n]*\n(.*?)(?=^#{3,4}[ \t]+(?:comment|resolution)-|\Z)",
    re.IGNORECASE | re.MULTILINE | re.DOTALL,
)
_META_LINE = re.compile(r"^(?:-\s+[A-Za-z_][\w-]*:.*|\{.*\})\s*$")
# The `| updated |`, `| phase_state |`, `| canonical |` rows are projections of
# frontmatter rendered by issue_create_contract.platform_body(). They have several
# legitimate writers (lifecycle transitions, issue-sync update/create backfill,
# platform pull) and none of them rewrites the local Markdown table, so comparing
# their values reports a permanent fake drift once a raw is absorbed
# (raw-20261201T064305Z). Require the rows to exist, but compare a fixed
# placeholder instead of their values. True lifecycle divergence is still caught
# by the separate `state` field (open vs closed) in canonical_projection.
# Every other table row — including created — stays strict.
_UPDATED_ROW = re.compile(r"(\|\s*updated\s*\|\s*)[^|\n]*(\|)", re.IGNORECASE)
_PHASE_STATE_ROW = re.compile(r"(\|\s*phase_state\s*\|\s*)[^|\n]*(\|)", re.IGNORECASE)
_CANONICAL_ROW = re.compile(r"(\|\s*canonical\s*\|\s*)[^|\n]*(\|)", re.IGNORECASE)
_PROJECTION_PLACEHOLDER = "<projected>"


def normalize_raw_key(value: object) -> str:
    return _RAW_PREFIX.sub("", str(value or "").strip()).upper()


def _text(value: object) -> str:
    return _SPACE.sub(" ", str(value or "").replace("\r\n", "\n").strip())


def _strip_meta(text: str) -> str:
    """Drop the machine-readable prefix (bullets or one JSON line) of a comment."""
    lines = text.split("\n")
    while lines and (not lines[0].strip() or _META_LINE.match(lines[0].strip())):
        lines.pop(0)
    return "\n".join(lines)


def inline_comment_texts(body: object) -> list[str]:
    """Comment bodies written inline in a document body.

    Exposed because the replica gate projects the local document through
    ``issue_create_contract.platform_body()``, which drops the comment channel
    from the body projection. Such a caller must hand these texts over through
    the ``comments`` field instead of relying on the body to carry them.
    """
    return [
        _text(_strip_meta(match.group(1)))
        for match in _COMMENT_BLOCK.finditer(str(body or ""))
        if _text(_strip_meta(match.group(1)))
    ]


def _comments(body: object, values: object = ()) -> tuple[str, ...]:
    inline = [item.lower() for item in inline_comment_texts(body)]
    remote = [
        _text(item).lower()
        for item in (values or [])
        if _text(item)
    ]
    return tuple(sorted(inline + remote))


def _strip_local_h1(text: str) -> str:
    """Drop the document's own ``# <title>`` H1 (raw-20261207T042711Z).

    A raw document carries a real H1 so the replica gate can read the local
    title, but ``platform_body()`` already declares that title as ``## <title>``
    plus the metadata table and strips the H1 before pushing. Without stripping
    it here, a feedback-created raw (which keeps the H1) can never match its
    platform copy and reports a permanent ``local content_diverged``.
    """
    lines = str(text or "").splitlines()
    for index, line in enumerate(lines):
        if not line.strip():
            continue
        if line.startswith("# "):
            rest = lines[index + 1:]
            while rest and not rest[0].strip():
                rest.pop(0)
            return "\n".join(rest)
        return text
    return text


def _body(value: object) -> str:
    text = str(value or "").replace("\r\n", "\n").strip()
    # The invisible machine metadata (raw-20261205T074157Z) is frontmatter, not
    # body semantics: compare only the human-readable projection. Mirrors the
    # legacy `---` strip below for the new `<!-- freely-raw-meta -->` carrier.
    text = re.sub(r"<!--\s*freely-raw-meta:\s*\{.*?\}\s*-->", "", text, flags=re.DOTALL)
    text = re.sub(r"<!--\s*workflow_kind:\s*\S+?\s*-->", "", text)
    if text.startswith("---") and text.count("---") >= 2:
        text = text.split("---", 2)[2]
    text = _strip_local_h1(text)
    # Comment blocks live in the body but are compared separately, so the body
    # projection must exclude them (platform copies never inline them).
    text = _COMMENT_BLOCK.sub("", text)
    # The governance note is generated boilerplate appended by platform_body;
    # it is not human content and must not create a projection diff.
    text = "\n".join(
        line for line in text.split("\n")
        if not line.lstrip().startswith("> **Freely 治理**")
    )
    for _row in (_UPDATED_ROW, _PHASE_STATE_ROW, _CANONICAL_ROW):
        text = _row.sub(
            lambda match: match.group(1) + _PROJECTION_PLACEHOLDER + match.group(2), text
        )
    return _text(text)


def canonical_projection(record: Mapping[str, Any]) -> dict[str, Any]:
    """Remove platform transport fields and preserve only lifecycle meaning."""
    labels = record.get("labels") or []
    # Only labels whose value is determined by the local document belong in a
    # replica comparison. phase/* is a creation-time snapshot the platforms
    # never update (proposed -> absorbed -> closed). severity/* IS now
    # materialized into the raw frontmatter (#4231), so it is comparable again:
    # excluding it here would hide a real priority divergence between replicas.
    # `doing` is a cross-device claim label, not a projection of the local
    # document. Platforms may drop it independently on label rewrites; it is
    # released by the explicit claim lifecycle on platform close
    # (raw-20261207T070858Z), so it must not create a replica divergence.
    labels = [
        item for item in labels
        if not _text(item).lower().startswith("phase/")
        and _text(item).lower() != "doing"
    ]
    state = _text(record.get("state")).lower()
    lifecycle_state = "open" if state in {"open", "proposed"} else "closed" if state in {"closed", "absorbed", "dropped"} else state
    title = _text(record.get("title")).lower()
    title = re.sub(r"^\[raw-[^\]]+\]\s*", "", title, flags=re.IGNORECASE)
    projection = {
        "raw_key": normalize_raw_key(record.get("raw_key") or record.get("local_id")),
        "title": title,
        "body": _body(record.get("body")),
        "state": lifecycle_state,
        "labels": tuple(sorted(_text(label).lower() for label in labels if _text(label))),
        "comments": _comments(record.get("body"), record.get("comments")),
    }
    fingerprint = hashlib.sha256(repr(tuple(projection.items())).encode("utf-8")).hexdigest()
    # A raw document without an explicit `labels` field cannot assert platform
    # labels. Comparing that dimension would report a fake divergence for every
    # legacy raw (and for labelled raws whose materialisation lost the field).
    # Keep a second fingerprint so the local-vs-platform comparison can skip it
    # while platform-vs-platform still compares labels strictly.
    without_labels = {k: v for k, v in projection.items() if k != "labels"}
    fingerprint_no_labels = hashlib.sha256(
        repr(tuple(without_labels.items())).encode("utf-8")
    ).hexdigest()
    return {**projection, "fingerprint": fingerprint,
            "fingerprint_no_labels": fingerprint_no_labels}


def non_canonical_title_diagnostic(
    platform: str, replica: Mapping[str, Any], raw_key: str,
) -> dict | None:
    """Actionable, write-free diagnostic for a platform title lacking identity.

    Kept separate from ``reconcile()`` so the pure comparison contract stays
    unchanged: a title defect is a fact, but callers decide when to repair it.
    """
    if not isinstance(replica, Mapping):
        return None
    if str(replica.get("status", "ok")).lower() != "ok":
        return None
    observed = str(replica.get("title") or "")
    if not observed or is_canonical_raw_title(observed, raw_key):
        return None
    expected = canonical_raw_title(raw_key, observed)
    return {
        "scope": platform,
        "code": "non_canonical_title",
        "detail": f"observed={observed!r} expected={expected!r}",
        "observed_title": observed,
        "expected_title": expected,
        "suggested_command": f"freely issue-sync normalize-titles --raw-key {raw_key}",
    }


def content_diverged_diagnostic(scope: str, raw_key: str, detail: str) -> dict[str, str]:
    """Actionable, write-free hint for a `content_diverged` fact.

    The command is advisory only: it is never part of the canonical projection
    or fingerprint, so `ok` / `decision` stay byte-for-byte identical.
    """
    if scope == "local":
        command = (
            f"freely issue-sync promote-finalize {raw_key}  "
            f"# 若本地 absorbed 且平台仍 open；否则 freely issue-sync update {raw_key}"
        )
    else:
        command = f"freely issue-sync update {raw_key}"
    return {
        "scope": scope,
        "code": "content_diverged",
        "detail": detail,
        "suggested_command": command,
    }


def _replica_status(replica: object) -> str:
    if not isinstance(replica, Mapping):
        return "missing"
    return str(replica.get("status", "ok")).lower()


def _degraded_entry(platform: str, replica: Mapping[str, Any]) -> dict[str, str]:
    reason = str(replica.get("reason") or "unreadable")
    detail = str(replica.get("error") or replica.get("reason") or "platform could not be read")
    return {"scope": platform, "code": "unknown", "reason": reason, "detail": detail}


def reconcile(
    *, raw_key: str, configured_platforms: Iterable[str], replicas: Mapping[str, Mapping[str, Any]],
    local: Mapping[str, Any] | None = None, allow_degraded: bool = False,
    primary_platform: str | None = None, intake_platforms: Iterable[str] = (),
) -> dict[str, Any]:
    """Create a deterministic, write-free receipt for one raw key.

    Legacy mode (no ``primary_platform``): every configured platform is a
    replica. Facts block: a readable platform with no replica (`missing`), an
    ambiguous match, or two readable replicas that disagree. Ignorance does
    not: an unreadable platform (`unknown`) is `degraded`, and only
    ``allow_degraded`` lets a caller proceed on a partial observation.

    Role-based mode (``primary_platform`` set): only the primary is a fact
    source. Intake platforms are issue-entry mirrors: a read failure there is
    `unknown`/debt and NEVER blocks; their content divergence is recorded as
    an observation but is not a block fact. A primary that cannot be read
    still fails closed (hard constraint). A primary with no replica but an
    intake replica present is `pending_migration` (allow + debt): the raw has
    not been moved to the authoritative platform yet.
    """
    key = normalize_raw_key(raw_key)
    platforms = tuple(dict.fromkeys(str(item).strip() for item in configured_platforms if str(item).strip()))
    intake = frozenset(str(p).strip() for p in intake_platforms if str(p).strip())
    role_based = bool(primary_platform)
    diagnostics: list[dict[str, str]] = []
    degraded: list[dict[str, str]] = []
    observations: dict[str, dict[str, Any]] = {}
    baseline: dict[str, Any] | None = None
    pending_migration = False

    if not platforms:
        diagnostics.append({"scope": "configuration", "code": "no_configured_platforms", "detail": "configured platform set is empty"})

    if role_based:
        # ── Role-based: primary is the sole fact source ──────────────────────
        for platform in platforms:
            replica = replicas.get(platform)
            is_intake = platform in intake
            status = _replica_status(replica)

            if platform == primary_platform:
                if status == "missing":
                    # Primary absent is NOT a block by itself: if an intake
                    # replica exists, the raw is waiting to be migrated.
                    continue
                if status in {"unknown", "error", "unreachable"}:
                    degraded.append(_degraded_entry(platform, replica))
                    diagnostics.append({"scope": platform, "code": "primary_unreadable",
                                        "detail": "primary issue could not be read; fail-closed"})
                    continue
                if status != "ok":
                    diagnostics.append({"scope": platform, "code": status,
                                        "detail": str(replica.get("error", "unresolved primary replica"))})
                    continue
                projection = canonical_projection(replica)
                observations[platform] = projection
                if projection["raw_key"] != key:
                    diagnostics.append({"scope": platform, "code": "raw_key_mismatch", "detail": projection["raw_key"]})
                else:
                    baseline = projection
                continue

            # ── Intake: best-effort, never a fact source ──────────────────────
            if not is_intake:
                # A configured platform that is neither primary nor intake is
                # a configuration fact (LAWS 4f: no silent omission).
                diagnostics.append({"scope": platform, "code": "unassigned_platform_role",
                                    "detail": "configured platform has neither primary nor intake role"})
                continue
            if status in {"unknown", "error", "unreachable"}:
                degraded.append(_degraded_entry(platform, replica))
                continue
            if status != "ok" and status != "missing":
                degraded.append({"scope": platform, "code": status,
                                 "reason": "intake write/read degraded",
                                 "detail": str(replica.get("error", "intake replica unresolved"))})
                continue
            if status == "ok":
                # Recorded for observability; NOT compared against baseline.
                observations[platform] = canonical_projection(replica)

        primary_status = _replica_status(replicas.get(primary_platform))
        if primary_status == "missing" or (
            primary_status in {"unknown", "error", "unreachable"} and baseline is None
        ):
            intake_ok = any(
                _replica_status(replicas.get(p)) == "ok" for p in intake
            )
            if intake_ok and primary_status == "missing":
                pending_migration = True
                # Use an intake projection as the provisional baseline so the
                # local dimension can still be compared after migration.
                for p in intake:
                    if _replica_status(replicas.get(p)) == "ok":
                        baseline = canonical_projection(replicas[p])
                        break
            elif not intake_ok:
                diagnostics.append({"scope": primary_platform, "code": "primary_missing",
                                    "detail": "primary has no replica and no intake replica can backfill it"})

        if local is not None:
            local_projection = canonical_projection(local)
            observations["local"] = local_projection
            if local_projection["raw_key"] != key:
                diagnostics.append({"scope": "local", "code": "raw_key_mismatch", "detail": local_projection["raw_key"]})
            elif baseline:
                if local_projection["labels"]:
                    _same = local_projection["fingerprint"] == baseline["fingerprint"]
                else:
                    _same = (local_projection["fingerprint_no_labels"]
                             == baseline["fingerprint_no_labels"])
                if not _same:
                    diagnostics.append(content_diverged_diagnostic(
                        "local", key, "local canonical content differs from the authoritative replica"))

        blocked_by_facts = bool(diagnostics)
        ok = not blocked_by_facts and baseline is not None
        if blocked_by_facts or baseline is None:
            decision = "block"
        elif degraded:
            decision = "allow_degraded"
        else:
            decision = "allow"
        debt = [
            {"platform": item["scope"], "reason": item["detail"], "raw_key": key}
            for item in degraded
        ]
        if pending_migration:
            debt.append({"platform": primary_platform, "reason": "pending_migration",
                         "detail": "raw exists only on intake; migrate to primary", "raw_key": key})
        return {
            "raw_key": key,
            "configured_platforms": list(platforms),
            "role_based": True,
            "primary_platform": primary_platform,
            "intake_platforms": sorted(intake),
            "pending_migration": pending_migration,
            "ok": ok,
            "decision": decision,
            "diagnostics": diagnostics,
            "degraded": degraded,
            "debt": debt,
            "observations": observations,
        }

    # ── Legacy: every configured platform is authoritative ───────────────────
    for platform in platforms:
        replica = replicas.get(platform)
        if not isinstance(replica, Mapping):
            diagnostics.append({"scope": platform, "code": "missing_replica", "detail": "configured platform has no raw replica"})
            continue
        status = str(replica.get("status", "ok")).lower()
        if status in {"unknown", "error", "unreachable"}:
            degraded.append({
                "scope": platform,
                "code": "unknown",
                "reason": str(replica.get("reason") or "unreadable"),
                "detail": str(replica.get("error") or replica.get("reason") or "platform could not be read"),
            })
            continue
        if status != "ok":
            diagnostics.append({"scope": platform, "code": status, "detail": str(replica.get("error", "unresolved replica"))})
            continue
        projection = canonical_projection(replica)
        observations[platform] = projection
        if projection["raw_key"] != key:
            diagnostics.append({"scope": platform, "code": "raw_key_mismatch", "detail": projection["raw_key"]})
        elif baseline is None:
            baseline = projection
        elif projection["fingerprint"] != baseline["fingerprint"]:
            diagnostics.append(content_diverged_diagnostic(
                platform, key, "canonical title/body/state/labels/comments differ"))

    if local is not None:
        local_projection = canonical_projection(local)
        observations["local"] = local_projection
        if local_projection["raw_key"] != key:
            diagnostics.append({"scope": "local", "code": "raw_key_mismatch", "detail": local_projection["raw_key"]})
        elif baseline:
            if local_projection["labels"]:
                _same = local_projection["fingerprint"] == baseline["fingerprint"]
            else:
                _same = (local_projection["fingerprint_no_labels"]
                         == baseline["fingerprint_no_labels"])
            if not _same:
                diagnostics.append(content_diverged_diagnostic(
                    "local", key, "local canonical content differs from platforms"))

    blocked_by_facts = bool(diagnostics)
    unreadable = bool(degraded)
    # Nothing readable means no baseline: we cannot compare, so we cannot allow.
    ok = not blocked_by_facts and baseline is not None and (allow_degraded or not unreadable)
    if blocked_by_facts or baseline is None or (unreadable and not allow_degraded):
        decision = "block"
    elif unreadable:
        decision = "allow_degraded"
    else:
        decision = "allow"
    debt = (
        [{"platform": item["scope"], "reason": item["detail"], "raw_key": key} for item in degraded]
        if decision == "allow_degraded"
        else []
    )

    return {
        "raw_key": key,
        "configured_platforms": list(platforms),
        "ok": ok,
        "decision": decision,
        "diagnostics": diagnostics,
        "degraded": degraded,
        "debt": debt,
        "observations": observations,
    }
