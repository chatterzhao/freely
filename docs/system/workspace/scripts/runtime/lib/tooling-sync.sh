# tooling-sync.sh — sync_project_tooling_from_source, extracted from runtime/freely.
# raw-20261210T082550Z: keeps the monolith from growing (bin/check-runtime-size).
sync_project_tooling_from_source() {
  local source_project="$1" target_project="$2"
  local source_cfg target_cfg _worker_raw_key
  source_cfg="$(config_file "$source_project")"
  target_cfg="$(config_file "$target_project")"

  [[ -d "$source_project" ]] || {
    log_error "source project not found: $source_project"
    return 1
  }
  [[ -d "$target_project" ]] || {
    log_error "target project not found: $target_project"
    return 1
  }
  [[ -f "$source_cfg" ]] || {
    log_error "tooling sync aborted: source config missing at $(config_file "$source_project")"
    return 1
  }
  if [[ "$target_project" != "$source_project" ]] && project_path_is_under_worktrees_root "$source_project" "$target_project"; then
    if ! project_has_authoritative_worktree_path "$source_project" "$target_project"; then
      log_warn "skip tooling sync: target worktree is outside authoritative git worktree inventory: $target_project"
      return 0
    fi
  fi

	  mkdir -p "$(dirname "$target_cfg")"
	  # raw-20261210T102417Z: self-hosting (freely_root == dev_project_root)
	  # must not cp a file onto itself — cp exits 1 under set -euo pipefail.
	  if [[ "$source_cfg" != "$target_cfg" ]]; then
	    cp "$source_cfg" "$target_cfg"
	  fi
	  rewrite_synced_project_config_for_target "$source_project" "$target_project"
	  # raw-20261208T160811Z: a fresh project needs the runtime tool dirs.
	  # Identity resolution imports agent_working from the project-local
	  # scripts tree; without these dirs doctor always fail-closes.
	  local _src_root _dst_root _tool_rel _tool_src _tool_dst
	  _src_root="$(cd "$source_project" && pwd -P 2>/dev/null || printf '%s' "$source_project")"
	  _dst_root="$(cd "$target_project" && pwd -P 2>/dev/null || printf '%s' "$target_project")"
	  if [[ "$_src_root" != "$_dst_root" ]]; then
	    for _tool_rel in bin docs/system/workspace/scripts docs/system/workspace/agents; do
	      _tool_src="$source_project/$_tool_rel"
	      _tool_dst="$target_project/$_tool_rel"
	      [[ -d "$_tool_src" ]] || continue
	      mkdir -p "$(dirname "$_tool_dst")"
	      rm -rf "$_tool_dst"
	      cp -R "$_tool_src" "$_tool_dst" || {
	        log_error "tooling sync failed: $_tool_rel; project may be incomplete"
	        return 1
	      }
	    done
	  fi
	  # raw-20261208T154228Z: A2A AgentCard derives skills from agent-roles.toml.
	  # Without it the target project starts A2A with empty skills and an
	  # non-compliant AgentCard. Sync it with the rest of the tooling.
	  local _roles_src="$source_project/docs/system/workspace/agents/agent-roles.toml"
	  local _roles_dst="$target_project/docs/system/workspace/agents/agent-roles.toml"
	  if [[ -f "$_roles_src" && "$_roles_src" != "$_roles_dst" ]]; then
	    mkdir -p "$(dirname "$_roles_dst")"
	    cp "$_roles_src" "$_roles_dst"
	  fi
	  # ── Agent-table: bind via agent_working only (NOT config) ──
	  # AGENT_AI_TOOL resolved by load_config from agent-table at startup.
	  # No config writes needed — agent-table IS the single source of truth.
  _agent_table="$source_project/.freely/agent-table.toml"
  _agent_query="$source_project/bin/agent-table-query"
  _worker_raw_key="$(printf '%s' "$target_project" | grep -oE '[0-9]{8}T[0-9]{6}Z' | head -1 || true)"
  # raw-20261211T154406Z: agent_working binding is worktree-scoped by raw_key.
  # A freshly initialised project (or any non-worktree target) has no raw_key in
  # its path and must NOT fail-close — there is no worktree to bind a worker to.
  if [[ -z "$_worker_raw_key" ]]; then
    log_info "agent-table: no issue raw_key in target path (fresh project / non-worktree); skipping worker binding"
  elif [[ -f "$_agent_table" && -x "$_agent_query" ]]; then
    # ── Concurrency control: reconcile zombies, count active, pick idle worker ──
    local _active_count _max_workers _picked _wt_path
    _active_count=$(count_active_running_workers_for_manager_project "$source_project" 2>/dev/null || echo 0)
	    _max_workers="$(manager_max_parallel_workers)"
	    _max_workers="${_max_workers%%:*}"
	    [[ "$_max_workers" =~ ^[0-9]+$ ]] || _max_workers="10"
	    if (( _active_count >= _max_workers )); then
	      log_warn "agent-table: concurrency limit reached ($_active_count/$_max_workers), deferring worker assignment"
	      return 0
	    fi
	    # Atomic assign via agent_working; use returned agent_id for slot (no second assign).
	    _next_worker=$(python3 -c "
import sys
sys.path.insert(0, '${PROJECT_ROOT:-$source_project}/docs/system/workspace/scripts/runtime')
from agent_working import agent_next_free_and_assign, AgentWorkingError
from raw_key_canon import canonicalize_raw_key
rk = canonicalize_raw_key('${_worker_raw_key}')
try:
    r = agent_next_free_and_assign('${PROJECT_ROOT:-$source_project}', 'worker', 10, rk)
except AgentWorkingError as e:
    print(f'ERROR:{e}', file=sys.stderr)
    raise SystemExit(2)
print(r.get('agent_id') or '')
" 2>/dev/null || true)
	    if [[ -z "$_next_worker" || "$_next_worker" == ERROR:* ]]; then
	      log_error "agent-table: atomic worker assign failed (fail-closed)"
	      return 1
	    fi
	    if [[ -n "$_next_worker" ]]; then
	      local _worker_slot _worker_bt
	      _worker_slot=$("$_agent_query" --get-slot "$_next_worker" 2>/dev/null || true)
	      if [[ -z "$_worker_slot" ]]; then
	        log_error "agent-table: no slot for assigned $_next_worker (fail-closed)"
	        python3 -c "
import sys
sys.path.insert(0, '${PROJECT_ROOT:-$source_project}/docs/system/workspace/scripts/runtime')
from agent_working import agent_release_all, AgentWorkingError
from raw_key_canon import canonicalize_raw_key
rk = canonicalize_raw_key('${_worker_raw_key}')
try:
    agent_release_all('${PROJECT_ROOT:-$source_project}', rk)
except AgentWorkingError as e:
    print(str(e), file=sys.stderr)
    raise SystemExit(1)
" || true
	        return 1
	      fi
	      _worker_bt="${_worker_slot%%-*}"
	      if [[ -n "$_worker_bt" ]]; then
	        _ensure_acp_bridge_running "$source_project" "$_worker_bt" || {
	          log_warn "agent-table: failed to start worker bridge for $_worker_bt, deferring assignment"
	          return 1
	        }
	      fi
	      # Enrich worktree/slot — fail-closed (no || true swallow)
	      if ! python3 -c "
import sys
sys.path.insert(0, '${PROJECT_ROOT:-$source_project}/docs/system/workspace/scripts/runtime')
from agent_working import agent_assign, agent_release_all, AgentWorkingError
from raw_key_canon import canonicalize_raw_key
rk = canonicalize_raw_key('${_worker_raw_key}')
try:
    agent_assign('${PROJECT_ROOT:-$source_project}', rk, 'worker', '$_next_worker', worktree='${target_project}', slot='${_worker_slot}')
except AgentWorkingError as e:
    try:
        agent_release_all('${PROJECT_ROOT:-$source_project}', rk)
    except Exception:
        pass
    print(f'agent_assign failed: {e}', file=sys.stderr)
    raise SystemExit(1)
"; then
	        log_error "agent-table: agent_assign failed for $_next_worker (released pending, fail-closed)"
	        return 1
	      fi
	      log_info "agent-table: assigned $_next_worker to $target_project (agent_working atomic)"
	    fi
	  fi
	  sync_repo_hook_assets_from_source "$source_project" "$target_project"
	  load_config "$target_project"
	  materialize_project_tooling_for_loaded_config "$target_project" "true"
	  log_info "synced project-local tooling: $source_project -> $target_project"
}
