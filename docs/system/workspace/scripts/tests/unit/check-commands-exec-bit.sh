#!/usr/bin/env bash
# RED/GREEN for raw-20261210T132952Z: bin/commands must be executable in git.
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../../../../../.." && pwd -P)"
MODE="$(git -C "$ROOT" ls-tree HEAD bin/commands | awk '{print $1}')"
[[ "$MODE" == "100755" ]] && echo OK_MODE_100755 || { echo "FAIL: mode $MODE"; exit 1; }
cd "$ROOT" && ./bin/freely commands >/dev/null 2>&1 && echo OK_COMMAND_EXIT_0
