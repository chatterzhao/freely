#!/usr/bin/env bash
# cmd-create.sh — sourced by bin/issue-sync, never executed directly.
# `issue-sync create` — idempotent platform creation.

cmd_create() {
  local local_id="$1" file
  if ! file="$(_issue_file_for "$local_id")"; then
    echo "[ERROR] issue-sync: cannot resolve issue document for $local_id" >&2
    echo "  checked: $ISSUES_DIR/$local_id/issue.md and docs/B2-docs/**/issues/$local_id.md" >&2
    exit 1
  fi

  local title body labels
  title=$(_platform_title "$local_id" "$file")
  body=$(_issue_body "$file" "$local_id")
  labels=$(_labels "$file")

  # ── Capability roles (raw-20261212T045433Z §C4) ──
  # The primary creates. An intake mirror is issue-entry only: "no replica
  # there" is not a missing sync, and creating one put a duplicate raw on a
  # platform the lifecycle never reads for facts. Legacy (no role config) keeps
  # today's "create on every configured platform" behaviour.
  local _roles_json="" _role_primary="" _role_legacy="1"
  _roles_json="$(_platform_roles_json 2>/dev/null || true)"
  if [[ -n "$_roles_json" ]]; then
    _role_primary="$(printf '%s' "$_roles_json" | _roles_field primary || true)"
    _role_legacy="$(printf '%s' "$_roles_json" | _roles_field legacy || true)"
    _role_legacy="${_role_legacy:-1}"
  fi

  # ── #4225: consult platform-side identity before creating on a platform that
  # is missing from the local cache. `platform_ids` can be partial after a
  # degraded pull (R6); a missing local id is NOT proof the platform has no
  # replica. Only engage for raw-* issues and only when some configured
  # platform is actually missing locally — the healthy path (all ids present)
  # does zero extra I/O and behaves byte-identically. ──
  local _guard_on=0 _receipt="" _kind _platform _repo
  _kind="$(_fm_get "$file" "kind")"
  if [[ "$local_id" == raw-* && "$_kind" == "raw" \
        && -f "$_ADAPTER_SCRIPT" && -f "$_GUARD_SCRIPT" ]]; then
    local _missing=0
    while IFS= read -r _platform; do
      [[ -n "$_platform" ]] || continue
      [[ -n "$(_platform_repo_for "$_platform")" ]] || continue
      _already_on_platform "$file" "$_platform" || _missing=1
    done < <(_platform_configured)
    if [[ "$_missing" == "1" ]]; then
      _guard_on=1
      _receipt="$(_replica_receipt "${local_id#raw-}")"
    fi
  fi

  local -a _created=() _failed=() _skipped=()
  while IFS= read -r _platform; do
    [[ -n "$_platform" ]] || continue
    _repo="$(_platform_repo_for "$_platform")"
    if [[ -z "$_repo" ]]; then
      echo "[issue-sync] $_platform: repo unknown on this checkout; skipped"
      _skipped+=("$_platform")
      continue
    fi

    if _already_on_platform "$file" "$_platform"; then
      echo "[issue-sync] skip create: $local_id already on $_platform"
      _created+=("$_platform")
      continue
    fi

    # Intake mirror without a replica: nothing to mirror, and creating one is
    # exactly the write intake must never perform.
    if [[ "$_role_legacy" != "1" && -n "$_role_primary" && "$_platform" != "$_role_primary" ]]; then
      echo "[issue-sync] $_platform: intake mirror has no replica; create skipped (primary-only)"
      _skipped+=("$_platform")
      continue
    fi

    local _st _rid _rurl
    IFS=$'\t' read -r _st _rid _rurl <<<"$(_replica_decide "$_guard_on" "$_receipt" "$_platform")"
    case "$_st" in
      present)
        # A canonical replica already exists on the platform. Backfill the
        # cached id instead of creating a duplicate (#4225).
        echo "[issue-sync] $_platform: replica $_rid already exists on platform; backfilling platform_ids (no create)"
        _update_platform_ids "$file" "$_platform" "$_rid" "$_rurl"
        _created+=("$_platform")
        ;;
      indeterminate)
        # Transport blip / ambiguous identity is not a verdict (R7/#4195).
        # Refuse to create: creating now could duplicate an existing replica.
        echo "[issue-sync] $_platform: platform-side identity undetermined; refusing to create (rerun after platform recovers)" >&2
        _failed+=("$_platform")
        ;;
      *)  # absent — platform confirmed no replica; original create path.
        echo "[issue-sync] $_platform: creating issue..."
        local _status="" _id="" _url=""
        IFS=$'\t' read -r _status _id _url <<<"$(_platform_create "$_platform" "$title" "$body" "$labels")"
        if [[ "$_status" == "created" && -n "$_id" ]]; then
          [[ -n "$_url" ]] || _url="$(_platform_issue_url "$_platform" "$_id")"
          echo "[issue-sync] $_platform: $_url"
          _update_platform_ids "$file" "$_platform" "$_id" "$_url"
          _created+=("$_platform")
        else
          echo "[issue-sync] $_platform: FAILED (create returned '$_status')" >&2
          _failed+=("$_platform")
        fi
        ;;
    esac
  done < <(_platform_configured)

  # platform_state is a claim about ALL configured platforms. Writing it while any
  # platform has no id is exactly the self-certification #4149 is about, and the
  # batch scanner then skips the issue forever (#793 uses the same field).
  if [[ ${#_failed[@]} -eq 0 ]]; then
    _scan_state_record_sync "$local_id" "$file"
    # `platform_state` covers BOTH kinds. ibm-framework.md's field table says it is
    # "managed by issue-sync create/close" for raw and I-* alike, and the closeout
    # predicate (completed && platform_state != closed) needs it on linked too.
    # Guarding it on _fm_has_key left every new I-* without the field, so wt-close
    # could never pass its pre-check without a manual batch run
    # (raw-20261114T033013Z).
    _fm_set_str "$file" "platform_state" "open"
    if [[ ${#_skipped[@]} -gt 0 ]]; then
      echo "[issue-sync] create complete: $local_id (skipped=${_skipped[*]})"
    else
      echo "[issue-sync] create complete: $local_id"
    fi
    return 0
  fi
  if [[ ${#_created[@]} -eq 0 ]]; then
    echo "[issue-sync] create FAILED on every write platform: ${_failed[*]}" >&2
    exit 1
  fi
  echo "[issue-sync] create PARTIAL: created=${_created[*]} failed=${_failed[*]}" >&2
  echo "[issue-sync] platform_state left unchanged; re-run 'issue-sync create $local_id' to heal" >&2
  exit 3
}
