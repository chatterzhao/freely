#!/usr/bin/env bash
# Opt-in platform capability roles — raw-20261207T072749Z.
#
# Legacy (no FREELY_PRIMARY_PLATFORM configured): every git remote is a code
# replica, so callers keep today's all-remotes behaviour.
# Role-based: only the primary receives code; the CI platform may receive a
# separate best-effort branch push; intake platforms NEVER receive code.
#
# Source this file; it defines functions only and has no top-level side effects.

_freely_roles_read() {
  local project="$1" cfg="$1/.freely/config.toml" root
  root="$(cd "$(dirname "${BASH_SOURCE[0]}")/../../../.." && pwd -P)"
  (
    unset FREELY_PRIMARY_PLATFORM FREELY_INTAKE_PLATFORMS FREELY_CI_PLATFORM FREELY_CI_REQUIRED
    [[ -f "$cfg" ]] || exit 0
    eval "$("$root/bin/toml2env" --file "$cfg" 2>/dev/null)" || exit 0
    printf '%s\x1f%s\x1f%s\x1f%s\n' \
      "${FREELY_PRIMARY_PLATFORM:-}" "${FREELY_INTAKE_PLATFORMS:-}" \
      "${FREELY_CI_PLATFORM:-}" "${FREELY_CI_REQUIRED:-0}"
  )
}

# Print the authoritative platform name, or empty when roles are not configured.
freely_platform_primary() {
  local project="${1:-$(git rev-parse --show-toplevel 2>/dev/null || pwd)}"
  local values primary
  values="$(_freely_roles_read "$project")"
  IFS=$'\x1f' read -r primary _ _ _ <<<"$values"
  printf '%s\n' "$primary"
}

# Print the CI capability platform name, or empty when unconfigured.
freely_platform_ci() {
  local project="${1:-$(git rev-parse --show-toplevel 2>/dev/null || pwd)}"
  local values primary intake ci
  values="$(_freely_roles_read "$project")"
  IFS=$'\x1f' read -r primary intake ci _ <<<"$values"
  printf '%s\n' "$ci"
}

# Print every remote that should receive authoritative code.
# Legacy: all git remotes (excluding the aggregate 'all'). Role-based: primary only.
freely_platform_code_remotes() {
  local project="${1:-$(git rev-parse --show-toplevel 2>/dev/null || pwd)}"
  local primary remote
  primary="$(freely_platform_primary "$project")"
  if [[ -n "$primary" ]]; then
    printf '%s\n' "$primary"
    return 0
  fi
  for remote in $(git -C "$project" remote 2>/dev/null); do
    [[ "$remote" == "all" ]] && continue
    printf '%s\n' "$remote"
  done
}

# Best-effort branch push to the CI capability platform. Failure is debt,
# never a merge blocker (LAWS 4f/4g: no silent success).
freely_ci_branch_push_best_effort() {
  local worktree="$1" branch="$2" project="$3" ci
  ci="$(freely_platform_ci "$project" 2>/dev/null || true)"
  [[ -n "$ci" ]] || return 0
  if git -C "$worktree" push "$ci" "$branch" 2>&1; then
    echo "[MERGE-GUARD] CI push $ci: ok (best-effort channel)"
  else
    echo "[MERGE-GUARD] CI push $ci: FAILED (debt, not blocking)" >&2
  fi
}
