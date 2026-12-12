#!/usr/bin/env bash
# runtime/lib/common.sh — helpers shared by the runtime monolith and the
# extracted `bin/<cmd>` projections (#4160).
#
# Why this file exists: before the split, `scripts/runtime/freely` defined
# `log_*`, `state_dir` and `run_dir_for_project` inline, so any extracted
# command either had to re-implement them (drift) or source the 27k-line
# monolith (circular). One small owner removes both options.
#
# Sourced by: scripts/runtime/freely, bin/test-gate, bin/evidence.
# Contract: no `exit` here — a sourced caller decides how to fail.

# One timestamp format for logs, one for machine-readable records. They differ
# on purpose: logs are wrapped in brackets, state files must stay bare.
_log_ts() { date -u +"[%Y-%m-%dT%H:%M:%SZ]" | tr -d '\n'; }
log_info() { echo "$(_log_ts) [INFO] $*" >&2; }
log_warn() { echo "$(_log_ts) [WARN] $*" >&2; }
log_error() { echo "$(_log_ts) [ERROR] $*" >&2; }

current_timestamp_utc_for_machine() {
  date -u '+%Y-%m-%dT%H:%M:%SZ'
}

# STATE_DIR_NAME keeps its single owner in the monolith for compatibility with
# callers that set it before sourcing; the fallback is the same literal.
state_dir() {
  local project="$1"
  echo "$project/${STATE_DIR_NAME:-.freely}"
}

run_dir_for_project() {
  local project="$1"
  echo "$(state_dir "$project")/run"
}

# Windows fresh-clone probes (raw-20261130T073134Z): declared dependency and
# platform auto-detection live beside the other runtime helpers so the
# monolith's line budget is not exceeded by onboarding glue.
check_python_yaml_or_warn() {
  python3 -c 'import yaml' >/dev/null 2>&1 || log_warn "PyYAML missing for python3; install: python3 -m pip install --user PyYAML"
}

detect_repo_platforms() {
  local project="$1"
  # raw-20261212T045433Z §A: the platform↔remote-host mapping lives only in the
  # adapter's handler registry. Shell used to carry its own case table here,
  # which silently missed any newly registered platform.
  _freely_registry_probe "$project" platforms
}

# Derive platform capability roles from the user-chosen `origin` remote
# (raw-20261209T065642Z). origin is the network-reachable authoritative repo;
# other configured platforms become intake mirrors. CI stays explicit.
#
# raw-20261211T164925Z: this is an INIT-ONLY bootstrap for a fresh repo whose
# config has no roles yet. It is NOT a runtime role source — runtime commands
# must resolve roles via platform_roles.py / role_env_with_config (config.toml
# is the single truth). The caller only upserts when no explicit primary is
# configured, so this never overrides user config. Do not call it from
# pr-create / pr-review / pr-merge / wt-create / wt-close.
detect_repo_platform_roles() {
  local project="$1" url="" primary=""
  url="$(git -C "$project" remote get-url origin 2>/dev/null || true)"
  [[ -n "$url" ]] || return 0
  primary="$(_freely_registry_probe "$project" platform-for-url "$url")"
  [[ -n "$primary" ]] || return 0
  printf 'primary=%s
' "$primary"
}

# Ask the adapter registry a platform-identity question.
#   platforms        -> comma separated platforms visible from git remotes
#   platform-for-url -> the platform whose registered host matches the URL
# Read-only and registry-driven: callers never hold a second mapping.
_freely_registry_probe() {
  local project="$1" query="$2" arg="${3:-}" root
  root="$(cd "$(dirname "${BASH_SOURCE[0]}")/../../../../.." && pwd -P)"
  python3 - "$root" "$project" "$query" "$arg" <<'PY'
import importlib.util
import os
import sys
from pathlib import Path

root, project, query, arg = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4]
os.environ["FREELY_PROJECT_ROOT"] = project
adapter_path = Path(root) / "docs/system/workspace/scripts/sync/platform-adapter.py"
spec = importlib.util.spec_from_file_location("platform_adapter", adapter_path)
mod = importlib.util.module_from_spec(spec)
sys.modules["platform_adapter"] = mod
spec.loader.exec_module(mod)
if query == "platforms":
    print(",".join(mod.detected_git_remote_platforms(project)))
elif query == "platform-for-url":
    print(mod.platform_for_remote(arg))
PY
}
