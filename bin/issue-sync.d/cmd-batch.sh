#!/usr/bin/env bash
# cmd-batch.sh — sourced by bin/issue-sync, never executed directly.
# `issue-sync batch` — sync every changed issue.

cmd_batch() {
  local filter_key="${1:-}"
  [[ "$filter_key" == "--raw-key" ]] && filter_key="${2:-}"
  # --auto: the daemon's pre-scan sweep. Scope belongs to the CALLER's lane, so
  # resolve it from the current branch and refuse to run anywhere else. An
  # unscoped batch is a cross-raw write (GATE 1) and used to rewrite 100+
  # documents of other lanes (raw-20261114T031043Z).
  if [[ "$filter_key" == "--auto" ]]; then
    local _auto_branch
    _auto_branch=$(git -C "$ROOT_DIR" rev-parse --abbrev-ref HEAD 2>/dev/null || true)
    case "$_auto_branch" in
      main|develop|test-pre-merge-*)
        echo "[issue-sync] batch: skipped on $_auto_branch (a full sweep belongs to the governance lane)"
        return 0
        ;;
    esac
    filter_key=$(printf '%s' "$_auto_branch" | grep -oE '[0-9]{8}T[0-9]{6}Z' | head -1 || true)
    if [[ -z "$filter_key" ]]; then
      echo "[issue-sync] batch: skipped: branch '$_auto_branch' carries no raw key (a full sweep belongs to the governance lane)"
      return 0
    fi
  fi
  local last_scan total=0 synced=0 batch_size=10 batch_count=0
  # Closure failures must surface: pr-merge-guarded aborts on a non-zero batch
  # (raw-20261125T071429Z). They used to be swallowed by `|| true`, so a partial
  # close merged as if the I-* had been retired.
  local _batch_fail=0
  last_scan=$(_scan_state_get "last_sync_at")
  echo "[issue-sync] batch: last sync = ${last_scan:-never} scope=${filter_key:-ALL}"
  if [[ -z "$filter_key" ]]; then
    echo "[issue-sync] batch: 全量同步跨 raw，必须走 governance-only lane（FREELY_SKIP_IBM_GATE + config 白名单）；本 raw 工位请用 batch --raw-key <key>" >&2
  fi

	  # Collect all issue files into an array first (use temp file to preserve null bytes)
	  # Filter: skip issues where local platform_state is already closed
	  # (fully synced — no action needed). This reduces scan volume from ~200
	  # to ~10-20 inconsistent issues.
	  local _tmp _skipped=0
	  _tmp=$(mktemp /tmp/issue-sync-batch.XXXXXX)
	  { find "$ISSUES_DIR" -name "issue.md" -print0 2>/dev/null; find "$ROOT_DIR/docs/B2-docs" -name "I-*.md" -print0 2>/dev/null; } > "$_tmp"
	  while IFS= read -r -d '' issue_file; do
	    [[ -n "$issue_file" ]] || continue
	    local dir local_id
	    dir=$(dirname "$issue_file")
	    # raw docs are <key>/issue.md (id = parent dir); linked docs are
	    # <...>/issues/<I-id>.md (id = file name). Using basename(dirname) for
	    # both yielded "issues", so EVERY linked document was filtered out by
	    # the raw-*/I-* guard below and never processed (raw-20261113T130925Z).
	    case "$issue_file" in
	      */issues/I-*.md) local_id=$(basename "$issue_file" .md) ;;
	      *) local_id=$(basename "$dir") ;;
	    esac
	    [[ "$local_id" == raw-* || "$local_id" == I-* ]] || continue
	    # Scope filter: a raw-owning worktree may only sync its own issue and
	    # children (GATE 1). Cross-raw sync belongs to the governance-only lane
	    # (raw-20261103T091157Z established that mechanism).
	    #
	    # Compare the path BELOW /docs/, never the absolute path: the worktree
	    # directory itself is named fix-raw-<key>-<slug>, so an absolute-path match
	    # made every document in the tree look like "this lane" and the filter was
	    # a no-op (raw-20261114T031043Z).
	    if [[ -n "$filter_key" ]]; then
	      case "${issue_file#*/docs/}" in
	        *"$filter_key"*) ;;
	        *) continue ;;
	      esac
	    fi
	    # Fast path for a FULL sweep only. A scoped batch (a lane, or the repair
	    # command wt-close prints) must re-verify closed documents, because the
	    # cache being wrong is precisely the defect this guards against.
	    local _pstate; _pstate=$(_fm_get "$issue_file" "platform_state")
	    if [[ "$_pstate" == "closed" && -z "$filter_key" ]]; then
	      _skipped=$((_skipped + 1))
	      continue
	    fi
	    issue_files+=("$issue_file")
	    total=$((total + 1))
	  done < "$_tmp"
	  rm -f "$_tmp"

	  if [[ "$total" -eq 0 ]]; then
	    echo "[issue-sync] batch: no issues to sync (skipped $_skipped already closed)"
	    return 0
	  fi

	  echo "[issue-sync] batch: $total issue(s) to process ($_skipped skipped as closed), batch_size=$batch_size"

  for issue_file in "${issue_files[@]}"; do
    local dir local_id
    dir=$(dirname "$issue_file")
    case "$issue_file" in
      */issues/I-*.md) local_id=$(basename "$issue_file" .md) ;;
      *) local_id=$(basename "$dir") ;;
    esac

    local kind
    kind=$(_fm_get "$issue_file" "kind")

    case "$kind" in
      raw)
        local phase_state; phase_state=$(_fm_get "$issue_file" "phase_state")
        if [[ "$phase_state" == "absorbed" || "$phase_state" == "dropped" ]]; then
          # raw-20261208T113006Z: a raw whose replicas are already closed has
          # nothing left to close. Do not re-enter the strict closeout gate —
          # it demands an open PR, which in turn requires this raw to be closed
          # (mutual deadlock). Verify live replicas so a stale cache never
          # certifies a false absence.
          local _raw_pstate; _raw_pstate=$(_fm_get "$issue_file" "platform_state")
          if [[ "$_raw_pstate" == "closed" ]] && _no_open_replicas "$local_id"; then
            echo "[issue-sync] batch: skip close $local_id (platform replicas already closed)"
            _skipped=$((_skipped + 1))
          else
            echo "[issue-sync] batch: close $local_id (phase_state=$phase_state)"
            cmd_close "$local_id" "completed" || _batch_fail=$((_batch_fail + 1))
          fi
        elif ! _already_on_platform "$issue_file" "github" 2>/dev/null; then
          echo "[issue-sync] batch: create $local_id (raw, not on platform)"
          cmd_create "$local_id" || _batch_fail=$((_batch_fail + 1))
        fi
        ;;
      linked)
        # Create on platform if missing (e.g. I-* items with no github.issue_id)
        if ! _already_on_platform "$issue_file" "github" 2>/dev/null; then
          echo "[issue-sync] batch: create $local_id (linked, not on platform)"
          cmd_create "$local_id" || _batch_fail=$((_batch_fail + 1))
        fi
        # Terminal closure is a STATE predicate, not a change predicate: a
        # completed I-* must close even on its first sync (no hash yet). Close is
        # idempotent, so it does not need the anti-spam gate that update has
        # (raw-20261113T130925Z).
        local phase; phase=$(_fm_get "$issue_file" "phase_state")
        local pstate; pstate=$(_fm_get "$issue_file" "platform_state")
        if [[ "$phase" == "completed" ]]; then
          # platform_state is a cache. When it says closed, ask the platform
          # before trusting it; a stale "closed" is what let an OPEN replica
          # survive the worktree (raw-20261125T071429Z).
          if [[ "$pstate" != "closed" ]]; then
            echo "[issue-sync] batch: close $local_id (completed, platform=$pstate)"
            cmd_close_linked "$local_id" || _batch_fail=$((_batch_fail + 1))
          elif ! _no_open_replicas "$local_id"; then
            echo "[issue-sync] batch: re-close $local_id (cache says closed, platform disagrees)"
            cmd_close_linked "$local_id" || _batch_fail=$((_batch_fail + 1))
          fi
        fi
        if _changed_since_last_sync "$local_id" "$issue_file"; then
          echo "[issue-sync] batch: update $local_id (phase=$phase)"
          cmd_update "$local_id" || true
        fi
        # Always check for unsynced comments
        cmd_comment "$local_id" || true
        ;;
    esac
    synced=$((synced + 1))
    batch_count=$((batch_count + 1))

    # Progress output every batch_size issues (keeps stream alive for Terminal)
    if [[ $((batch_count % batch_size)) -eq 0 ]]; then
      echo "[issue-sync] progress: $synced/$total"
    fi
  done

  # Final progress if not at batch boundary
  if [[ $((synced % batch_size)) -ne 0 ]]; then
    echo "[issue-sync] progress: $synced/$total"
  fi

  # Update scan state
  python3 -c "
import json, os, datetime
state = {}
if os.path.exists('$SCAN_STATE'):
  with open('$SCAN_STATE') as f: state = json.load(f)
state['last_scan_at'] = datetime.datetime.utcnow().strftime('%Y-%m-%dT%H:%M:%SZ')
with open('$SCAN_STATE', 'w') as f: json.dump(state, f, indent=2, default=str)
" 2>/dev/null || true

  if [[ "$_batch_fail" -gt 0 ]]; then
    echo "[issue-sync] batch: $_batch_fail closure operation(s) failed — local platform_state was NOT advanced" >&2
    echo "[issue-sync] batch: inspect the platform state above, fix it, and re-run:" >&2
    echo "[issue-sync] batch:   freely issue-sync --project <worktree> batch ${filter_key}" >&2
    return 1
  fi
}
