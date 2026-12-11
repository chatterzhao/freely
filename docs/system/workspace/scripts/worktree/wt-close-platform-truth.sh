#!/usr/bin/env bash
# Platform-truth decision for wt-close's platform_state gate (raw-20261210T133540Z).
#
# The local issue.md `platform_state` frontmatter is only a cache of the
# platform replica state. After an absorb/adopt merge, develop can hold the
# closed value while the (already merged) worktree still holds `open`; using
# the cache as the gate criterion then blocks a legitimate closeout.
#
# `replica_rc` is the return code of `_local_id_open_replicas <id> raw`:
#   0 = no OPEN replica (platform verified closed)
#   3 = at least one OPEN replica
#   1 = platform unreadable (fail closed — never guess "closed")
#
# Usage: wt_close_platform_truth_decision <local_state> <replica_rc>
#   local_state=closed            -> 0 (caller keeps its existing verification)
#   local_state!=closed, rc=0     -> 0 (platform truth: allow closeout)
#   local_state!=closed, rc=3/1   -> 1 (fail closed)
wt_close_platform_truth_decision() {
  local local_state="${1:-}" replica_rc="${2:-}"

  if [[ "$local_state" == "closed" ]]; then
    return 0
  fi

  [[ "$replica_rc" == "0" ]] && return 0
  return 1
}
