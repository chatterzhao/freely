#!/usr/bin/env bash
# RED/GREEN for raw-20261210T102458Z: network-proxy-resolver must walk 5 levels
# to the repo root and fail explicitly when toml2env is missing.
set -uo pipefail
ROOT="${1:-$(cd "$(dirname "${BASH_SOURCE[0]}")/../../../../../.." && pwd -P)}"
F="$ROOT/docs/system/workspace/scripts/runtime/network-proxy-resolver.sh"
grep -q 'dirname "${BASH_SOURCE\[0\]}")/../../../../.."' "$F" || { echo "FAIL: root still 4 levels"; exit 1; }
echo "OK_ROOT_DEPTH"
grep -q 'toml2env missing at' "$F" || { echo "FAIL: silent degradation remains"; exit 1; }
echo "OK_EXPLICIT_FAILURE"
