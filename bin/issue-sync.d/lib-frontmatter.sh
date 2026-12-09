#!/usr/bin/env bash
# lib-frontmatter.sh — sourced by bin/issue-sync, never executed directly.
# Frontmatter, issue-document resolution and raw lifecycle effects.
# Single owner of every `_fm_*` call: the lifecycle CLI, never inline YAML.

# Windows/Git Bash: a native python3 cannot open an MSYS path (/d/...), and a
# silent `2>/dev/null || true` turns that read failure into "no value" — making
# every platform_ids-dependent action degrade or skip. Read the file bytes via
# stdin (host code page never decides) and let real failures propagate.
_fm_get() {
  local file="$1" key="$2"
  [[ -f "$file" ]] || return 0
  python3 -c "
import yaml, sys
content = sys.stdin.buffer.read().decode('utf-8')
if not content.startswith('---'): sys.exit(0)
parts = content.split('---', 2)
if len(parts) < 3: sys.exit(0)
fm = yaml.safe_load(parts[1]) or {}
val = fm.get('$key', '')
if isinstance(val, (dict, list)):
  import json; print(json.dumps(val))
elif val is not None:
  print(val)
" < "$file"
}

_fm_set() {
  local file; file="$(_py_path "$1")"
  python3 "$_FM_CLI" set --file "$file" --key "$2" --value "$3"
}

_fm_set_str() {
  local file="$1" key="$2" value="$3"
  _fm_set "$file" "$key" "'$value'"
}

# _issue_file_for: resolve an issue document by local id across both layouts.
#   B1: docs/B1-docs/<id>/issue.md
#   B2: docs/B2-docs/**/issues/<id>.md
# `promote` used to hand a B2 I-* id to cmd_create, which only knew the B1 layout,
# so platform creation for promoted issues could never succeed (#4183).
_issue_file_for() {
  local local_id="$1" direct
  direct="$ISSUES_DIR/$local_id/issue.md"
  if [[ -f "$direct" ]]; then
    printf '%s\n' "$direct"
    return 0
  fi
  # B1 issue dirs are `raw-<key>`; callers (raw-reconciliation hints, docs) may
  # pass the BARE key. Fall back to the `raw-` prefixed dir before B2 lookup
  # (raw-20261208T045902Z).
  if [[ "$local_id" != raw-* && -f "$ISSUES_DIR/raw-$local_id/issue.md" ]]; then
    printf '%s\n' "$ISSUES_DIR/raw-$local_id/issue.md"
    return 0
  fi
  local -a matches=()
  local found
  while IFS= read -r found; do
    [[ -n "$found" ]] && matches+=("$found")
  done < <(find "$ROOT_DIR/docs/B2-docs" -type f -path "*/issues/${local_id}.md" 2>/dev/null || true)
  if [[ ${#matches[@]} -eq 0 ]]; then
    # Legacy fallback: some historical B2 trees carry a filename prefix variant.
    while IFS= read -r found; do
      [[ -n "$found" ]] && matches+=("$found")
    done < <(find "$ROOT_DIR/docs/B2-docs" -type f -path "*/issues/${local_id}-*.md" 2>/dev/null || true)
  fi
  if [[ ${#matches[@]} -eq 0 ]]; then
    return 1
  fi
  if [[ ${#matches[@]} -gt 1 ]]; then
    printf '[issue-sync] ambiguous issue document for %s:\n' "$local_id" >&2
    printf '  %s\n' "${matches[@]}" >&2
    return 2
  fi
  printf '%s\n' "${matches[0]}"
}

_fm_has_key() {
  local file="$1" key="$2"
  [[ -f "$file" ]] || return 1
  python3 -c "
import yaml, sys
content = sys.stdin.buffer.read().decode('utf-8')
if not content.startswith('---'): sys.exit(1)
parts = content.split('---', 2)
if len(parts) < 3: sys.exit(1)
fm = yaml.safe_load(parts[1]) or {}
sys.exit(0 if '$key' in fm else 1)
" < "$file"
}

_raw_effect() {
  local contract_root="${RAW_METADATA_CONTRACT_ROOT:-$ROOT_DIR}"
  PYTHONPATH="$contract_root/docs/system/workspace/scripts/lifecycle" python3 \
    "$contract_root/docs/system/workspace/scripts/lifecycle/raw_lifecycle_effects.py" "$@"
}

_raw_transition_if_strict() {
  local file="$1" event="$2" issue_id="${3:-}" issue_path="${4:-}"
  local source_candidate="${5:-}" at="${6:-}" note="${7:-}"
  [[ "$(_fm_get "$file" "schema_version")" == "1" ]] || return 1
  _raw_effect transition "$file" "$event" "$ROOT_DIR" "$issue_id" "$issue_path" \
    "$source_candidate" "$at" "$note"
}
