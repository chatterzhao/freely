#!/usr/bin/env bash
# Projection consistency gate for pr-merge-guarded (raw-20261205T142407Z).
# Sourced, never executed directly. fail() is provided by the caller.

projection_precheck_root() {
  local target="$1" source_branch="$2" src root="$PROJECT_ROOT"
  src="$(git worktree list --porcelain 2>/dev/null | awk -v br="refs/heads/$source_branch" '
    { sub(/\r$/, "") }  # Windows git writes CRLF; an exact match would fail
    $1=="worktree" { wt=$2 }
    $1=="branch" && $2==br { print wt; exit }
  ')"
  if [[ -n "$src" ]] \
     && ! git diff --quiet "$target..$source_branch" -- projection.lock; then
    root="$src"
  fi
  printf '%s\n' "$root"
}

assert_projections_consistent() {
  local root="${1:-$PROJECT_ROOT}"
  local helper="$root/docs/system/workspace/scripts/quality/projection_verify.py"
  [[ -f "$helper" ]] || fail "blocked: projection verifier missing: $helper"
  if ! python3 "$helper" verify --project "$root"; then
    cat >&2 <<'PROJECTION_DRIFT'
[MERGE-GUARD] projection drift blocks merge.
  A truth script changed without refreshing projection.lock.
  Fix it on the source branch with `freely projections record`, commit the
  refreshed lock, re-run test-GREEN, then retry the guarded merge.
PROJECTION_DRIFT
    fail "blocked: projection drift"
  fi
}

release_merge_lock() {
  local lock_dir; lock_dir="$(merge_lock_dir)"
  # Remove every metadata file acquire_merge_lock may have written; otherwise
  # rmdir fails and an already-finished merge leaves a lock-shaped directory
  # behind (raw-20261209T084530Z).
  rm -f "$lock_dir/pid" "$lock_dir/started_at" "$lock_dir/develop_ref" 2>/dev/null || true
  rmdir "$lock_dir" 2>/dev/null || true
}
