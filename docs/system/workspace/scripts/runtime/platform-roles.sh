#!/usr/bin/env bash
# Opt-in platform capability roles — raw-20261207T072749Z.
# raw-20261210T133154Z: fix root path off-by-one and resolve platform names to
# real git remote names so callers' `git push "$remote"` / `git rev-parse
# "$remote/develop"` work against the actual remotes (e.g. origin), not the
# bare platform name (e.g. gitee).
#
# Legacy (no FREELY_PRIMARY_PLATFORM configured): every git remote is a code
# replica, so callers keep today's all-remotes behaviour.
# Role-based: only the primary (resolved to its real git remote) receives code;
# the CI platform may receive a separate best-effort branch push; intake
# platforms NEVER receive code.
#
# Source this file; it defines functions only and has no top-level side effects.

_freely_roles_read() {
  local project="$1" root
  # docs/system/workspace/scripts/runtime/ -> project root is 5 levels up
  # (runtime -> scripts -> workspace -> system -> docs -> <project>).
  root="$(cd "$(dirname "${BASH_SOURCE[0]}")/../../../../.." && pwd -P)"
  # raw-20261212T045433Z §A: shell must not parse config.toml itself. The
  # adapter's role_env_with_config() is the single config→roles merge entry
  # (env wins, config fills gaps); consume its result instead of a second
  # config-reading implementation that drifts when platforms are added.
  python3 - "$project" "$root" <<'PY'
import importlib.util
import os
import sys
from pathlib import Path

project, root = sys.argv[1], sys.argv[2]
os.environ["FREELY_PROJECT_ROOT"] = project
adapter_path = Path(root) / "docs/system/workspace/scripts/sync/platform-adapter.py"
spec = importlib.util.spec_from_file_location("platform_adapter", adapter_path)
mod = importlib.util.module_from_spec(spec)
sys.modules["platform_adapter"] = mod
spec.loader.exec_module(mod)
env = mod.role_env_with_config()
keys = ("FREELY_PRIMARY_PLATFORM", "FREELY_INTAKE_PLATFORMS",
        "FREELY_CI_PLATFORM", "FREELY_CI_REQUIRED")
print("\x1f".join(str(env.get(key) or "") for key in keys))
PY
}

# Resolve a platform name to the real git remote that maps to it.
# Mirrors sync/platform-adapter.py remote_name(): a remote matches when the
# platform name appears in the remote name OR in the remote URL (both
# lowercased). When nothing matches, fall back to the sole non-'all' remote if
# there is exactly one; otherwise print nothing.
_freely_platform_resolve_remote() {
  local project="$1" platform="$2"
  [[ -n "$platform" ]] || return 0
  local target remote url lower_remote lower_url fallback="" count=0
  target="$(printf '%s' "$platform" | tr '[:upper:]' '[:lower:]')"
  while IFS= read -r remote; do
    [[ -n "$remote" ]] || continue
    [[ "$remote" == "all" ]] && continue
    count=$((count + 1))
    [[ -z "$fallback" ]] && fallback="$remote"
    lower_remote="$(printf '%s' "$remote" | tr '[:upper:]' '[:lower:]')"
    url="$(git -C "$project" remote get-url "$remote" 2>/dev/null || true)"
    lower_url="$(printf '%s' "$url" | tr '[:upper:]' '[:lower:]')"
    if [[ "$lower_remote" == *"$target"* || "$lower_url" == *"$target"* ]]; then
      printf '%s\n' "$remote"
      return 0
    fi
  done <<<"$(git -C "$project" remote 2>/dev/null)"
  if [[ "$count" -eq 1 && -n "$fallback" ]]; then
    printf '%s\n' "$fallback"
  fi
  return 0
}

# raw-20261211T010338Z: export role variables from .freely/config.toml into
# the environment so Python-side resolve_roles() (which reads env only) and
# shell callers see the SAME config. Explicit environment values win; the
# config is only a fallback, preserving the opt-in/legacy behaviour.
freely_export_platform_roles() {
  local project="${1:-$(git rev-parse --show-toplevel 2>/dev/null || pwd)}"
  local values primary intake ci required
  values="$(_freely_roles_read "$project" 2>/dev/null || true)"
  [[ -n "$values" ]] || return 0
  IFS=$'\x1f' read -r primary intake ci required <<<"$values"
  [[ -n "$primary" && -z "${FREELY_PRIMARY_PLATFORM:-}" ]] && export FREELY_PRIMARY_PLATFORM="$primary"
  [[ -n "$intake" && -z "${FREELY_INTAKE_PLATFORMS:-}" ]] && export FREELY_INTAKE_PLATFORMS="$intake"
  [[ -n "$ci" && -z "${FREELY_CI_PLATFORM:-}" ]] && export FREELY_CI_PLATFORM="$ci"
  [[ -n "$required" && -z "${FREELY_CI_REQUIRED:-}" ]] && export FREELY_CI_REQUIRED="$required"
  return 0
}

# Print the authoritative real git remote name, or empty when roles are not configured.
freely_platform_primary() {
  local project="${1:-$(git rev-parse --show-toplevel 2>/dev/null || pwd)}"
  local values primary
  values="$(_freely_roles_read "$project")"
  IFS=$'\x1f' read -r primary _ _ _ <<<"$values"
  [[ -n "$primary" ]] || return 0
  _freely_platform_resolve_remote "$project" "$primary"
}

# Print the CI capability's real git remote name, or empty when unconfigured.
freely_platform_ci() {
  local project="${1:-$(git rev-parse --show-toplevel 2>/dev/null || pwd)}"
  local values _ _ ci
  values="$(_freely_roles_read "$project")"
  IFS=$'\x1f' read -r _ _ ci _ <<<"$values"
  [[ -n "$ci" ]] || return 0
  _freely_platform_resolve_remote "$project" "$ci"
}

# Print the configured primary platform *name* (not the git remote name).
# Consumers such as pr-merge-guarded need the platform identity to select the
# adapter handler; the shared role entry is the only source of this value.
freely_platform_primary_name() {
  local project="${1:-$(git rev-parse --show-toplevel 2>/dev/null || pwd)}"
  local values primary
  values="$(_freely_roles_read "$project")"
  IFS=$'\x1f' read -r primary _ _ _ <<<"$values"
  printf '%s\n' "$primary"
}

# Print 1 when the CI capability is mandatory for merges, else 0.
# Unconfigured CI keeps the legacy result: no mandatory check-run gate.
freely_platform_ci_required() {
  local project="${1:-$(git rev-parse --show-toplevel 2>/dev/null || pwd)}"
  local values _ _ _ required
  values="$(_freely_roles_read "$project")"
  IFS=$'\x1f' read -r _ _ _ required <<<"$values"
  case "${required:-0}" in
    1|true|TRUE|yes|on) printf '1\n' ;;
    *) printf '0\n' ;;
  esac
}

# Print every remote that should receive authoritative code.
# Legacy: all git remotes (excluding the aggregate 'all'). Role-based: the
# resolved primary remote, plus the CI remote when one is configured (the CI
# capability receives branch pushes to trigger Actions, so a branch delete
# there is a code operation too). Intake platforms are never code remotes.
freely_platform_code_remotes() {
  local project="${1:-$(git rev-parse --show-toplevel 2>/dev/null || pwd)}"
  local primary ci remote
  primary="$(freely_platform_primary "$project")"
  if [[ -n "$primary" ]]; then
    printf '%s\n' "$primary"
    ci="$(freely_platform_ci "$project" 2>/dev/null || true)"
    [[ -n "$ci" && "$ci" != "$primary" ]] && printf '%s\n' "$ci"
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
