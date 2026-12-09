#!/usr/bin/env bash
# lib-state.sh — sourced by bin/issue-sync, never executed directly.
# Scan-state bookkeeping and change detection (`_changed_since_last_sync`).

SCAN_STATE="$ISSUES_DIR/.scan-state"

# Native python cannot open an MSYS '/d/...' path on Windows; -m keeps forward
# slashes so the path stays valid inside an embedded python literal.
_py_path() {
  if command -v cygpath >/dev/null 2>&1; then cygpath -m -- "$1"; else printf '%s' "$1"; fi
}

_scan_state_get() {
  local key="$1" st
  [[ -f "$SCAN_STATE" ]] || return 0
  st="$(_py_path "$SCAN_STATE")"
  python3 -c "import json; d=json.load(open('$st')); print(d.get('$key',''))" 2>/dev/null || true
}

_scan_state_set() {
  local key="$1" value="$2" st
  local tmp
  st="$(_py_path "$SCAN_STATE")"
  tmp=$(python3 -c "
import json, os
state = {}
if os.path.exists('$st'):
  with open('$st') as f: state = json.load(f)
state['$key'] = $value
print(json.dumps(state, indent=2, default=str))
" 2>/dev/null || true)
  printf '%s\n' "$tmp" > "$SCAN_STATE"
}

_scan_state_record_sync() {
  local local_id="$1" file="$2" st pf
  local ts mtime
  ts=$(date -u +"%Y-%m-%dT%H:%M:%SZ")
  mtime=$(stat -c %Y "$file" 2>/dev/null || stat -f %m "$file" 2>/dev/null || echo 0)
  st="$(_py_path "$SCAN_STATE")"
  pf="$(_py_path "$file")"
  python3 -c "
import json, os
state = {}
if os.path.exists('$st'):
  with open('$st') as f: state = json.load(f)
state['last_sync_at'] = '$ts'
state.setdefault('synced_issues', {})
state['synced_issues']['$local_id'] = {'mtime': $mtime, 'synced_at': '$ts', 'hash': '$(_content_hash "$file")'}
with open('$st', 'w') as f: json.dump(state, f, indent=2, default=str)
" 2>/dev/null || true
}

# Check if platform_ids already has a live issue for a platform.
# Returns 0 (already exists) if found, 1 (needs create) otherwise.
# True when the platform already holds an OPEN replica of this local id, even
# if the document's platform_ids never recorded it (raw-20261125T071429Z).
# Without this, a document with `platform_ids: {}` made every batch run create
# ANOTHER replica: the original stayed OPEN forever and the new one was mapped.
_platform_has_open_replica() {
  # $1 = local id, $2 = platform. PER-PLATFORM on purpose: asking "does ANY
  # platform hold an OPEN replica" made the gitee branch of cmd-create skip
  # creation because the github replica (created a moment earlier) matched.
  local local_id="$1" platform="${2:-}" rc=0 out
  case "$local_id" in
    I-*) ;;
    *) return 1 ;;   # raw documents are matched by raw key, not by this path
  esac
  out=$(FREELY_PROJECT_ROOT="$ROOT_DIR" python3 \
    "$ROOT_DIR/docs/system/workspace/scripts/sync/platform-adapter.py" \
    verify-local-id "$local_id" 2>/dev/null) || rc=$?
  # 1 = a platform could not be read: refuse to create on top of an unknown
  # state (that is how duplicates were born).
  [[ "$rc" == "1" ]] && return 0
  [[ -n "$out" ]] || return 1
  printf '%s' "$out" | python3 -c '
import json, sys
try:
    data = json.load(sys.stdin)
except Exception:
    raise SystemExit(1)
replicas = data.get("replicas") or {}
raise SystemExit(0 if (replicas.get(sys.argv[1]) if sys.argv[1] else any(replicas.values())) else 1)
' "$platform"
}

# True when the platform holds NO OPEN replica of this local id (readable + clean).
_no_open_replicas() {
  local local_id="$1" rc=0 kind="linked"
  case "$local_id" in
    I-*) kind="linked" ;;
    # raw-20261208T113006Z: raw replicas must be verified too, otherwise the
    # batch closeout skip treats every raw as already closed (false absence).
    raw-*) kind="raw" ;;
    *) return 0 ;;
  esac
  FREELY_PROJECT_ROOT="$ROOT_DIR" python3 \
    "$ROOT_DIR/docs/system/workspace/scripts/sync/platform-adapter.py" \
    verify-local-id "$local_id" "$kind" >/dev/null 2>&1 || rc=$?
  [[ "$rc" == "0" ]]
}

_already_on_platform() {
  local file="$1" platform="$2"
  local pid pf
  pf="$(_py_path "$file")"
  pid=$(python3 -c "
import yaml
yaml.SafeLoader.yaml_implicit_resolvers.pop('tag:yaml.org,2002:timestamp', None)
with open('$pf') as f: content = f.read()
parts = content.split('---', 2)
if len(parts) >= 3:
  fm = yaml.safe_load(parts[1]) or {}
  ids = fm.get('platform_ids', {}) or {}
  p = ids.get('$platform', {}) or {}
  val = p.get('issue_id', '')
  print(val)
" 2>/dev/null || true)
  [[ -n "$pid" && "$pid" != "None" ]] && return 0
  # Not mapped locally: ask the platform before creating a second replica.
  local _lid
  case "$file" in
    */issues/I-*.md) _lid="$(basename "$file" .md)" ;;
    *) _lid="$(basename "$(dirname "$file")")" ;;
  esac
  _platform_has_open_replica "$_lid" "$platform"
}
# Content hash for change detection.
_content_hash() {
  local file="$1" pf
  pf="$(_py_path "$file")"
  python3 -c "
import hashlib
with open('$pf') as f: content = f.read()
print(hashlib.sha256(content.encode()).hexdigest()[:16])
" 2>/dev/null || true
}

# Check if content changed since last sync.
# Returns 1 (unchanged) on first run (no stored hash = nothing to compare).
_changed_since_last_sync() {
  local local_id="$1" file="$2" st
  local last_hash current_hash
  st="$(_py_path "$SCAN_STATE")"
  last_hash=$(python3 -c "
import json, os
if os.path.exists('$st'):
  with open('$st') as f: state = json.load(f)
  synced = state.get('synced_issues', {}).get('$local_id', {})
  print(synced.get('hash', ''))
" 2>/dev/null || true)
  # No record at all = first sync of this issue. Consider it unchanged to
  # avoid spamming updates on the initial batch run. A record that exists but
  # carries no hash predates hash bookkeeping (the writer used to store only
  # `mtime`/`synced_at`), which made every such issue permanently "unchanged";
  # treat it as changed so one ordinary sync can repair it.
  if [[ -z "$last_hash" || "$last_hash" == "None" ]]; then
    python3 -c "
import json, os, sys
if not os.path.exists('$st'):
    sys.exit(1)
with open('$st') as f: state = json.load(f)
sys.exit(0 if state.get('synced_issues', {}).get('$local_id') else 1)
" 2>/dev/null
    return $?
  fi
  current_hash=$(_content_hash "$file")
  [[ "$last_hash" != "$current_hash" ]]
}
