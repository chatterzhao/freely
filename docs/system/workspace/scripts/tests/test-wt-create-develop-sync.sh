#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../../../../.." && pwd -P)"
F="$ROOT/docs/system/workspace/scripts/worktree/wt-create"
fail=0
block="$(sed -n '/^echo "=== Syncing local develop ==="/,/^# ── Create worktree/p' "$F")"
if ! grep -q 'merge --ff-only' <<<"$block"; then
  echo "[FAIL] sync must use merge --ff-only for checked-out develop" >&2; fail=1
fi
if ! grep -q 'abbrev-ref' <<<"$block"; then
  echo "[FAIL] sync must branch on the checked-out branch" >&2; fail=1
fi
if [[ "$fail" -ne 0 ]]; then exit 1; fi
echo "OK"
