#!/usr/bin/env bash
# cmd-promote-finalize.sh — sourced by bin/issue-sync, never executed directly.
# `issue-sync promote-finalize` — absorb the raw and close it everywhere.

# Gate helper is a function so isolated callers (unit tests) can stub it.
_assert_closeout_legal() {
  python3 "$ROOT_DIR/docs/system/workspace/scripts/lifecycle/raw_closeout_gate.py" \
    "$1" "$ROOT_DIR" --promote-finalize --require-committed=0
}

# False-closure gate (raw-20261208T085631Z): a raw must never be declared
# absorbed into an I-* owner that does not exist. Reuse the canonical
# `_primary_child` resolver from raw_lifecycle_effects (single source of truth).
_assert_promoted_child_exists() {
  python3 - "$1" "$ROOT_DIR" <<'PY' 2>&1
import importlib.util, sys
from pathlib import Path
raw_file, root = sys.argv[1], sys.argv[2]
lifecycle = Path(root) / "docs/system/workspace/scripts/lifecycle"
sys.path.insert(0, str(lifecycle))  # raw_metadata_contract lives beside the effects module
mod_path = lifecycle / "raw_lifecycle_effects.py"
spec = importlib.util.spec_from_file_location("raw_lifecycle_effects", mod_path)
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)
from raw_metadata_contract import read_issue
metadata, _ = read_issue(raw_file)
try:
    issue_id, rel = mod._primary_child(metadata, root)
except Exception as exc:
    print(f"[ERROR] promote-finalize refused: promoted I-* owner does not exist ({exc})", file=sys.stderr)
    raise SystemExit(1)
print(f"[issue-sync] promote-finalize: verified I-* owner {issue_id} at {rel}")
PY
}

# cmd_promote_finalize: close raw after all children promoted.
# Adds closing comment listing all I-* children, then closes raw on platforms.
cmd_promote_finalize() {
  local raw_id="$1"
  local raw_file
  if ! raw_file="$(_issue_file_for "$raw_id")"; then
    echo "[ERROR] cannot resolve raw issue document for $raw_id (looked docs/B1-docs/<id> and raw-<id>)" >&2
    exit 1
  fi

  local promoted_json children_text
  promoted_json=$(_fm_get "$raw_file" "promoted_children")
  if [[ -z "$promoted_json" || "$promoted_json" == "None" ]]; then
    echo "[issue-sync] promote-finalize: no children to finalize for $raw_id"
    return 1
  fi

  # Build closing comment listing all children
  # raw-20261204T115207Z: the closing comment is appended to a strict UTF-8
  # raw document. Force UTF-8 on the child Python process so a GBK console
  # cannot turn the Chinese heading into GBK bytes and corrupt issue.md.
  children_text=$(PYTHONIOENCODING=utf-8 python3 -c "
import json
children = json.loads('$promoted_json')
lines = ['拆解为以下任务:']
for i, cid in enumerate(children, 1):
    lines.append(f'{i}. [{cid}](will-be-updated)')
print('\n'.join(lines))
" 2>/dev/null || echo "Promoted to: $promoted_json")

  # B1 closeout gate (raw-20261208T074051Z): no local state mutation and no
  # platform close without a B1 terminal record. promote-finalize produces the
  # absorbed state, so --promote-finalize accepts proposed + promoted_children;
  # the full strict gate still runs at platform close (close_platforms).
  if ! _assert_closeout_legal "${raw_id#raw-}"; then
    return 1
  fi
  if ! _assert_promoted_child_exists "$raw_file"; then
    return 1
  fi

  # Strict metadata derives the first verifiable canonical relation from registered children.
  local finalized_at; finalized_at=$(date -u +"%Y-%m-%dT%H:%M:%SZ")
  if [[ "$(_fm_get "$raw_file" "schema_version")" == "1" ]]; then
    _raw_effect finalize "$raw_file" "$ROOT_DIR" "$finalized_at"
  else
    _fm_set_str "$raw_file" "phase_state" "absorbed"
  fi

  # Add one retry-safe closing comment to raw.
  if ! grep -q '^- event: promote_finalized$' "$raw_file"; then
    cat >> "$raw_file" <<COMMENT

### comment-$(date -u +"%Y%m%dT%H%M%SZ")
- source: system
- event: promote_finalized
- children: $promoted_json

$children_text
COMMENT
  fi

  # Platform synchronization follows the local terminal transition. A failed close
  # leaves absorbed/open state for an idempotent batch retry.
  # #4737: do not push the closing comment twice on a retry. The local event is
  # append-guarded above; the platform side is guarded by last_synced_comment_at.
  local _synced
  _synced=$(_fm_get "$raw_file" "last_synced_comment_at")
  if grep -q '^- event: promote_finalized$' "$raw_file" \
     && [[ -n "$_synced" && "$_synced" != "None" && "$_synced" != "{}" ]]; then
    echo "[issue-sync] promote-finalize: closing comment already synced; skip duplicate push"
  else
    cmd_comment "$raw_id"
  fi
  cmd_close "$raw_id" "completed"

  echo "[issue-sync] promote-finalize complete: $raw_id closed with $promoted_json"
}
