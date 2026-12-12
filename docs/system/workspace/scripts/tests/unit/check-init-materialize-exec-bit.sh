#!/usr/bin/env bash
# RED/GREEN for raw-20261211T173716Z: bin/init-materialize-templates must be
# git mode 100755 (or be invoked via bash) so `freely init --auto` works on a
# clean clone where core.fileMode=true.
set -uo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../../../../../.." && pwd -P)"
MODE="$(git -C "$ROOT" ls-tree HEAD bin/init-materialize-templates | awk '{print $1}')"
CALL="$(grep -c 'init-materialize-templates' "$ROOT/docs/system/workspace/scripts/runtime/freely" || true)"
if [[ "$MODE" == "100755" ]]; then
  echo "OK_MODE_100755"
  exit 0
fi
if grep -q 'bash .*init-materialize-templates' "$ROOT/docs/system/workspace/scripts/runtime/freely"; then
  echo "OK_BASH_DISPATCH"
  exit 0
fi
echo "FAIL: mode $MODE, call_count=$CALL"
exit 1
