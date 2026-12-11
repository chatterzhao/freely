#!/usr/bin/env python3
"""Deterministic planning and aggregation for guarded PR lifecycle updates."""
from __future__ import annotations

from collections.abc import Callable, Iterable, Mapping
from typing import Any

SAFE_BRANCH_STATES = {"absent", "behind", "equal"}
BLOCKED_BRANCH_STATES = {"ahead", "diverged"}
SUCCESS_PR_STATES = {"created", "reused", "updated"}

# Recovery text is a single source of truth: the same plan that decided
# fail-closed must also decide which hint the operator gets (#4250).
BRANCH_SYNC_RECOVERY = "同步本地分支与对应平台远端后重试；禁止 force push 或原始 push 绕过。"
ENVIRONMENT_RECOVERY = (
    "平台观测失败（网络/认证/权限/远端不可用）：先用 "
    "`git ls-remote --heads <remote> <branch>` 与 `ssh -T git@<host>` 探测可达性与认证，"
    "恢复后重跑同一封装命令；禁止 force push 或原始 push 绕过。"
)


def recovery_for_plan(plan: Mapping[str, Any]) -> str:
    """Pick the recovery hint from the plan's own failure classification.

    A platform with a divergent/ahead branch needs a branch sync. A platform
    whose observation failed (error / unknown / unsupported, or carrying a
    real error detail) needs an environment probe instead. Pointing the latter
    at "sync your branches" is misleading: the branches were never read.
    """
    details = plan.get("platforms", {}) if isinstance(plan, Mapping) else {}
    for detail in details.values():
        if not isinstance(detail, Mapping):
            continue
        if detail.get("error") or detail.get("branch_state") in {
            "error", "unknown", "unsupported"
        }:
            return ENVIRONMENT_RECOVERY
    return BRANCH_SYNC_RECOVERY


def classify_branch(
    local_head: str,
    remote_head: str | None,
    is_ancestor: Callable[[str, str], bool],
) -> str:
    """Classify one platform branch relative to the local candidate."""
    if not remote_head:
        return "absent"
    if local_head == remote_head:
        return "equal"
    if is_ancestor(remote_head, local_head):
        return "behind"
    if is_ancestor(local_head, remote_head):
        return "ahead"
    return "diverged"


def _unique_platforms(configured_platforms: Iterable[str]) -> list[str]:
    return list(dict.fromkeys(platform for platform in configured_platforms if platform))


def plan_platform_updates(
    *,
    configured_platforms: Iterable[str],
    observations: Mapping[str, Mapping[str, Any]],
    primary_platform: str | None = None,
    intake_platforms: Iterable[str] = (),
) -> dict[str, Any]:
    """Build an all-or-nothing execution plan before any platform mutation.

    raw-20261211T144856Z: role-based mode mirrors aggregate_results() — only
    the primary code platform must reach equality + PR. Intake/non-code
    platforms are observed for diagnostics but never gate or receive a push.
    Without roles, legacy all-or-nothing behaviour is preserved byte-for-byte.
    """
    platforms = _unique_platforms(configured_platforms)
    intake = frozenset(intake_platforms or ())
    if primary_platform:
        required = [p for p in platforms if p == primary_platform]
        optional = [p for p in platforms if p != primary_platform]
    else:
        required = list(platforms)
        optional = []
    details: dict[str, dict[str, Any]] = {}
    blocked = False

    for platform in required:
        observation = observations.get(platform, {})
        state = observation.get("branch_state", "unknown")
        if state in BLOCKED_BRANCH_STATES:
            action = "fail_closed"
            blocked = True
        elif state in SAFE_BRANCH_STATES:
            action = "push_then_ensure_pr" if state in {"absent", "behind"} else "ensure_pr"
        else:
            action = "fail_closed"
            blocked = True
        details[platform] = {"branch_state": state, "action": action}
        # Keep the real cause. Dropping it leaves the operator with only
        # "branch_state: error" and no way to tell a network outage from a
        # missing remote (#4250). Truncate to match the producer's bound.
        error = observation.get("error")
        if error:
            details[platform]["error"] = str(error)[:300]

    # Intake/non-code platforms: record observation + role, never gate or push.
    for platform in optional:
        result = dict(observations.get(platform, {}))
        result["action"] = "observe_only"
        result["role"] = "intake" if platform in intake else "non_code"
        details[platform] = result

    if blocked:
        # raw-20261211T144856Z: only code platforms are aggregated; an intake
        # observation stays "observe_only" even when the primary is blocked.
        for platform in required:
            if details[platform]["action"] != "fail_closed":
                details[platform]["action"] = "blocked_by_aggregate"
        actions: list[dict[str, str]] = []
    else:
        actions = [
            {"platform": platform, "action": details[platform]["action"]}
            for platform in required
        ]

    return {
        "safe_to_execute": not blocked and bool(platforms),
        "actions": actions,
        "platforms": details,
    }


def aggregate_results(
    configured_platforms: Iterable[str],
    results: Mapping[str, Mapping[str, Any]],
    primary_platform: str | None = None,
    intake_platforms: Iterable[str] = (),
) -> dict[str, Any]:
    """Accept when every *code-distribution* platform reached equality and a PR.

    Legacy mode (no ``primary_platform``): every configured platform is a code
    replica and must pass. Role-based mode: only the primary receives code and
    therefore is the only platform that must pass. Intake platforms are issue
    entry points; their PR state is recorded as an observation but never gates
    merge (raw-20261207T072749Z §1.4).
    """
    platforms = _unique_platforms(configured_platforms)
    intake = frozenset(intake_platforms or ())
    if primary_platform:
        required = [p for p in platforms if p == primary_platform]
        optional = [p for p in platforms if p != primary_platform]
    else:
        required = list(platforms)
        optional = []
    details: dict[str, dict[str, Any]] = {}
    failed: list[str] = []

    for platform in required:
        result = dict(results.get(platform, {}))
        success = (
            result.get("branch_state") == "equal"
            and result.get("pr_state") in SUCCESS_PR_STATES
        )
        result["success"] = success
        details[platform] = result
        if not success:
            failed.append(platform)

    for platform in optional:
        result = dict(results.get(platform, {}))
        result["success"] = None  # best-effort; not a gate dimension
        result["role"] = "intake" if platform in intake else "non_code"
        details[platform] = result

    return {
        "success": bool(required) and not failed,
        "failed_platforms": failed,
        "platforms": details,
        "primary_platform": primary_platform,
    }


def assess_existing_prs(local_head, matches, is_ancestor):
    """Classify PRs that share a raw key against the local candidate head.

    Ownership is decided by commit ancestry, never by branch name:
      - head_sha is an ancestor of local_head (equal/behind)  -> "mine"
      - head_sha is NOT an ancestor (diverged)                -> "others"
      - head_sha missing / ancestry unknown                   -> "unknown"

    decision:
      - "block"   if any match is "others" (someone else already owns this raw)
      - "unknown" if no "others" but ownership cannot be determined (fail-closed)
      - "proceed" otherwise (no matches, or every match is mine)
    """
    mine, others, unknown = [], [], []
    for match in matches or []:
        annotated = dict(match)
        head_sha = (match.get("head_sha") or "").strip()
        if not head_sha:
            annotated["ownership"] = "unknown"
            unknown.append(annotated)
            continue
        try:
            is_anc = bool(is_ancestor(head_sha, local_head))
        except Exception:
            annotated["ownership"] = "unknown"
            unknown.append(annotated)
            continue
        if is_anc:
            annotated["ownership"] = "mine"
            mine.append(annotated)
        else:
            annotated["ownership"] = "others"
            others.append(annotated)
    if others:
        decision = "block"
    elif unknown:
        decision = "unknown"
    else:
        decision = "proceed"
    return {"decision": decision, "mine": mine, "others": others, "unknown": unknown}


def render_existing_pr_guidance(raw_key, matches):
    """Operator guidance when the same raw key already has a PR.

    Kept next to assess_existing_prs so the decision and the hint stay a single
    source (same principle as recovery_for_plan / #4250).
    """
    lines = ["检测到 raw-%s 已存在 PR（平台/编号/状态/head.sha）：" % raw_key]
    for m in matches or []:
        lines.append(
            "- %s/#%s state=%s head.sha=%s head_ref=%s url=%s"
            % (
                m.get("platform", "?"),
                m.get("number", "?"),
                m.get("state", "?"),
                m.get("head_sha", "?"),
                m.get("head_ref", "?"),
                m.get("url", ""),
            )
        )
    lines += [
        "- 若判定为「我的」：确认内容后继续 append 到该 PR（pr-create 正常流程）。",
        "- 若判定为「别人的」：",
        "  1) 对方实现完整无缺陷 → 丢弃本地重复工位：",
        '     freely wt-close --raw-key %s --force --discard-unmerged --reason "等价实现已由他人 PR 合入"' % raw_key,
        "  2) 对方实现有缺陷/不完整 → 不覆盖对方；用 feedback 新建 raw 修复：",
        '     freely feedback --kind fix --title "fix: ..." --body "引用原 raw-%s 与具体缺陷"' % raw_key,
        "     再丢弃本地旧工位：",
        '     freely wt-close --raw-key %s --force --discard-unmerged --reason "已由 feedback 新 raw 承接"' % raw_key,
    ]
    return "\n".join(lines)
