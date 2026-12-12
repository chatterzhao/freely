#!/usr/bin/env bash
# cmd-close.sh — sourced by bin/issue-sync, never executed directly.
# `issue-sync close` — close every configured platform replica.

cmd_close() {
  local local_id="$1" reason="${2:-completed}" file gh_id gitee_id
  if ! file="$(_issue_file_for "$local_id")"; then
    echo "[ERROR] issue-sync: cannot resolve issue document for $local_id" >&2
    echo "  checked: $ISSUES_DIR/$local_id/issue.md and docs/B2-docs/**/issues/$local_id.md" >&2
    exit 1
  fi

  # Strict raw closure is delegated to the configured-platform effect. Only a
  # complete all-platform close may commit platform_state=closed locally.
  # The effect validates the local phase BEFORE touching any platform, so a
  # non-terminal raw aborts with zero platform writes. Its exit code is
  # propagated: 0 complete, 3 partial (retryable), 1 nothing closed.
  if [[ "$(_fm_get "$file" "schema_version")" == "1" ]]; then
    # #4225: heal a partial platform_ids cache from platform-side discovery
    # first, so close-platforms closes every real replica. No-op on healthy
    # (all-ids-present) docs; never fabricates an id from a degraded read.
    _backfill_close_replicas "$file" "$local_id"
    # A linked (I-*) issue is retired by `issue-sync batch`, which owns the
    # phase_state == completed predicate. Direct `issue-sync close I-*` must
    # NOT be a second channel: refusing it keeps one policy instead of two
    # drifting predicates (raw-20261113T084729Z).
    if [[ "$(_fm_get "$file" "kind")" == "linked" ]]; then
      echo "[ERROR] issue-sync close: linked issues are retired by 'issue-sync batch' (phase_state=completed), not by direct close" >&2
      return 1
    fi
    local _effect_rc=0
    _raw_effect close-platforms "$file" "$ROOT_DIR" || _effect_rc=$?
    if [[ "$_effect_rc" -eq 0 ]]; then
      echo "[issue-sync] close complete: $local_id"
      # Release the cross-device claim together with the close transaction:
      # a closed replica must not keep `doing` (raw-20261207T070858Z).
      local _claim_key="${local_id#raw-}"
      _claim_key="${_claim_key%%-*}"
      if [[ -n "$_claim_key" ]]; then
        python3 "$ROOT_DIR/docs/system/workspace/scripts/sync/platform-adapter.py" \
          release-doing "$_claim_key" >/dev/null 2>&1 || true
      fi
      return 0
    fi
    if [[ "$_effect_rc" -eq 3 ]]; then
      echo "[ERROR] issue-sync close: partial close for $local_id — at least one platform is still open; rerun to finish" >&2
      return 3
    fi
    echo "[ERROR] issue-sync close: configured platform close failed for $local_id" >&2
    return 1
  fi

  gh_id=$(_gh_issue_number "$file")
  gitee_id=$(_gitee_resolve_issue_number "$file" "$local_id")

  # Fallback: if I-* has no platform_ids, trace up to raw-* parent.
  # Supports both promoted_from (legacy) and parent_raw (post-2026-06-20).
  local kind="$(_fm_get "$file" "kind")"
  if [[ -z "$gh_id" && -z "$gitee_id" && "$kind" == "linked" ]]; then
    local parent_id="$(_fm_get "$file" "parent_raw")"
    [[ -z "$parent_id" ]] && parent_id="$(_fm_get "$file" "promoted_from")"
    if [[ -n "$parent_id" ]]; then
      local parent_file="$ISSUES_DIR/$parent_id/issue.md"
      if [[ -f "$parent_file" ]]; then
        gh_id=$(_gh_issue_number "$parent_file")
        gitee_id=$(_gitee_resolve_issue_number "$parent_file" "$parent_id")
        echo "[issue-sync] close fallback: using parent $parent_id platform_ids (gh=$gh_id, gitee=$gitee_id)"
      fi
    fi
  fi

  # Fallback 2: resolve by identity title (raw-key is the universal identifier).
  # All artefacts carry the raw-key — worktree, branch, raw issue, I-* issue.
  # raw-20261212T045433Z §C3: the direct platform list call became an adapter
  # lookup, so the close target is resolved on the authoritative platform and
  # with the same identity rule everywhere.
  if [[ -z "$gh_id" && -n "${GH_REPO:-}" ]]; then
    local _search_key="${local_id#raw-}"
    [[ "$_search_key" == "$local_id" ]] && _search_key="${local_id#I-}"
    local _found
    _found="$(_platform_find_issue_number github "raw-${_search_key}")"
    if [[ -z "$_found" ]]; then
      _found="$(_platform_find_issue_number github "$local_id")"
    fi
    if [[ -n "$_found" ]]; then
      gh_id="$_found"
      echo "[issue-sync] close fallback: found GitHub #$gh_id by raw-key search"
    fi
  fi

  # If all fallbacks exhausted, error instead of silently skipping.
  if [[ -z "$gh_id" && -z "$gitee_id" ]]; then
    echo "[ERROR] issue-sync close: cannot find platform issue for $local_id" >&2
    echo "  platform_ids empty, parent raw has no platform_ids, GitHub search found nothing." >&2
    echo "  Please verify the issue was created on a platform, or close it manually." >&2
    exit 1
  fi

  # Legacy path: per-platform accounting. `platform_state=closed` is an assertion
  # about EVERY configured platform, so it may only be written after all of them
  # accepted the close (#4184). Partial success is retryable and must stay visible
  # to the batch scanner as unsynced.
  local closed_count=0 failed_count=0 status_line=""
  if [[ -n "${GH_REPO:-}" && -n "$gh_id" ]]; then
    echo "[issue-sync] GitHub: closing #$gh_id"
    if _gh_close "$gh_id" "$reason" >/dev/null; then
      closed_count=$((closed_count + 1)); status_line+="github: closed; "
    else
      failed_count=$((failed_count + 1)); status_line+="github: error; "
      echo "[issue-sync] GitHub: close FAILED" >&2
    fi
  fi

  if [[ -n "${GITEE_REPO:-}" && -n "$gitee_id" ]]; then
    echo "[issue-sync] Gitee: closing $gitee_id"
    if _gitee_close "$gitee_id" >/dev/null; then
      closed_count=$((closed_count + 1)); status_line+="gitee: closed; "
    else
      failed_count=$((failed_count + 1)); status_line+="gitee: error; "
      echo "[issue-sync] Gitee: close FAILED" >&2
    fi
  fi

  echo "[issue-sync] close status: ${status_line%; }"
  if [[ "$failed_count" -gt 0 ]]; then
    if [[ "$closed_count" -gt 0 ]]; then
      echo "[ERROR] issue-sync close: partial close for $local_id — at least one platform is still open; rerun to finish" >&2
      return 3
    fi
    echo "[ERROR] issue-sync close: no platform accepted the close for $local_id" >&2
    return 1
  fi

  _fm_set_str "$file" "platform_state" "closed"
  echo "[issue-sync] close complete: $local_id"
}

# Close every OPEN platform replica of a local id, including stale linked
# orphans whose title no longer matches the document mapping (#4687).
# This is a PACKAGED command: callers never import the adapter or assemble
# platform_ids by hand. The adapter still owns the dual-platform accounting;
# a partial result keeps a non-zero exit and prints the exact retry command.
cmd_close_orphans() {
  local local_id="$1" kind="${2:-linked}" file platform_ids result rc=0
  [[ -n "$local_id" && "$local_id" != -* ]] || {
    echo "[ERROR] issue-sync close-orphans: <local_id> is required" >&2
    return 2
  }
  case "$kind" in linked|raw) ;; *)
    echo "[ERROR] issue-sync close-orphans: kind must be linked or raw" >&2
    return 2 ;;
  esac
  if ! file="$(_issue_file_for "$local_id")"; then
    echo "[ERROR] issue-sync close-orphans: no local document for $local_id" >&2
    return 1
  fi
  # The mapping is only a hint: the adapter unions it with platform truth.
  platform_ids=$(python3 - "$file" <<'PY'
import json, sys
import yaml
content = open(sys.argv[1], encoding="utf-8").read()
parts = content.split("---\n", 2)
meta = yaml.safe_load(parts[1]) if len(parts) > 2 else {}
print(json.dumps((meta or {}).get("platform_ids") or {}))
PY
  ) || { echo "[ERROR] issue-sync close-orphans: cannot read platform_ids for $local_id" >&2; return 1; }
  local adapter="$ROOT_DIR/docs/system/workspace/scripts/sync/platform-adapter.py"
  # argv contract: close-local-id <local_id> <platform_ids-json> [kind] [reason]
  # Explicit B1-gate exemption (raw-20261208T074051Z): close-orphans is a
  # replica-repair channel, not an issue lifecycle close. It fixes platform
  # drift for an issue that is ALREADY terminal locally; it must not be blocked
  # by (or silently bypass) the B1 closeout gate. require_b1=False is therefore
  # intentional and documented here. Real issue closes go through the strict
  # path (`issue-sync close` / `promote-finalize`), which enforces B1.
  # It always asks for `completed`; dropped replicas are closed by the strict
  # raw path, which derives the reason from the local phase.
  result=$(python3 "$adapter" close-local-id "$local_id" "$platform_ids" "$kind" "completed" 2>&1) || rc=$?
  printf '%s\n' "$result"
  if [[ "$rc" -eq 0 ]]; then
    echo "[issue-sync] close-orphans complete: $local_id"
    return 0
  fi
  echo "[ERROR] issue-sync close-orphans: rc=$rc for $local_id — not all platforms verified closed" >&2
  echo "  retry: freely issue-sync close-orphans $local_id $kind" >&2
  return "$rc"
}

# Retire a completed I-* issue. Called ONLY by `issue-sync batch`'s linked
# branch; the CLI `close` action refuses linked documents above. The strict
# local validation lives in raw_lifecycle_effects.close_linked (Phase 1, zero
# platform writes on failure) and uses the same phase_state == completed
# predicate as the batch driver, so there is a single retirement policy.
cmd_close_linked() {
  local local_id="$1" file
  if ! file="$(_issue_file_for "$local_id")"; then
    echo "[ERROR] issue-sync batch: cannot resolve linked document for $local_id" >&2
    return 1
  fi
  if [[ "$(_fm_get "$file" "schema_version")" != "1" ]]; then
    echo "[ERROR] issue-sync batch: linked $local_id has no strict schema_version" >&2
    return 1
  fi
  if [[ "$(_fm_get "$file" "phase_state")" != "completed" ]]; then
    echo "[ERROR] issue-sync batch: linked $local_id is not completed" >&2
    return 1
  fi
  local _linked_rc=0
  _raw_effect close-linked "$file" "$ROOT_DIR" || _linked_rc=$?
  if [[ "$_linked_rc" -eq 0 ]]; then
    echo "[issue-sync] batch: linked close complete: $local_id"
    return 0
  fi
  if [[ "$_linked_rc" -eq 3 ]]; then
    echo "[ERROR] issue-sync batch: partial linked close for $local_id; rerun to finish" >&2
    return 3
  fi
  echo "[ERROR] issue-sync batch: linked close failed for $local_id" >&2
  return 1
}

# Enumerate local ids whose phase is terminal (completed/dropped). The same
# predicate drives `issue-sync batch`; this helper never decides replica truth.
_terminal_local_ids() {
  local kind="${1:-linked}"
  python3 - "$ROOT_DIR" "$ISSUES_DIR" "$kind" <<'PY'
import sys
from pathlib import Path
import yaml

root, issues_dir, kind = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3]
files = sorted(issues_dir.glob("raw-*/issue.md"))
if kind == "linked":
    files += sorted((root / "docs/B2-docs").glob("**/issues/I-*.md"))
seen = set()
for path in files:
    try:
        parts = path.read_text(encoding="utf-8", errors="replace").split("---\n", 2)
        meta = yaml.safe_load(parts[1]) if len(parts) > 2 else {}
    except Exception:
        continue
    if not isinstance(meta, dict) or meta.get("phase_state") not in ("completed", "dropped"):
        continue
    local_id = meta.get("local_id") or path.stem
    if local_id and local_id not in seen:
        seen.add(local_id)
        print(local_id)
PY
}

# Batch sibling of cmd_close_orphans: ONE platform read for all terminal ids.
# The adapter owns replica truth and the dual-platform accounting; this function
# only enumerates candidates and formats an actionable retry receipt (#4722).
cmd_close_orphans_all() {
  local kind="${1:-linked}" ids ids_json adapter result rc=0
  case "$kind" in linked|raw) ;; *)
    echo "[ERROR] issue-sync close-orphans --all-completed: kind must be linked or raw" >&2
    return 2 ;;
  esac
  ids="$(_terminal_local_ids "$kind")" || {
    echo "[ERROR] issue-sync close-orphans --all-completed: cannot enumerate local ids" >&2
    return 1
  }
  if [[ -z "$ids" ]]; then
    echo "[issue-sync] close-orphans --all-completed: no terminal local ids ($kind)"
    return 0
  fi
  ids_json=$(printf '%s\n' "$ids" | python3 -c 'import json,sys; print(json.dumps([x.strip() for x in sys.stdin if x.strip()]))') || return 1
  adapter="$ROOT_DIR/docs/system/workspace/scripts/sync/platform-adapter.py"
  result=$(python3 "$adapter" close-local-ids "$ids_json" "$kind" 2>&1) || rc=$?
  printf '%s\n' "$result"
  if [[ "$rc" -eq 0 ]]; then
    echo "[issue-sync] close-orphans --all-completed: done ($kind)"
    return 0
  fi
  echo "[ERROR] issue-sync close-orphans --all-completed: rc=$rc — not all platforms verified closed" >&2
  echo "  retry: freely issue-sync close-orphans --all-completed $kind" >&2
  return "$rc"
}
