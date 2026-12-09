#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../../../../.." && pwd -P)"
F="$ROOT/docs/system/workspace/scripts/runtime/freely"
fail=0
if ! sed -n '/^cmd_sync_tooling()/,/^}/p' "$F" | grep -q 'PROJECT_ROOT.*:-.*project'; then
  echo "[FAIL] cmd_sync_tooling must export PROJECT_ROOT safely" >&2; fail=1
fi
if sed -n '/^sync_project_tooling_from_source()/,/^}/p' "$F" | grep -q 'agent_next_free_and_assign(.${PROJECT_ROOT}.'; then
  echo "[FAIL] worker assign must use set -u safe PROJECT_ROOT" >&2; fail=1
fi
if [[ "$fail" -ne 0 ]]; then exit 1; fi
echo "OK"
