#!/usr/bin/env bash
# RED/GREEN for raw-20261210T083136Z: init must not write FREELY_HOME=<install
# root>; use FREELY_INSTALL_ROOT, and global_state_dir rejects version dirs.
set -uo pipefail
ROOT="${1:-$(cd "$(dirname "${BASH_SOURCE[0]}")/../../../../../.." && pwd -P)}"
F="$ROOT/docs/system/workspace/scripts/runtime/freely"
if grep -q 'FREELY_HOME=$SELF_ROOT' "$F" || grep -q '"FREELY_HOME" "$SELF_ROOT"' "$F"; then echo "FAIL: init still writes FREELY_HOME=install root"; exit 1; fi
echo "OK_NO_INSTALL_ROOT_AS_HOME"
grep -q 'FREELY_INSTALL_ROOT' "$F" || { echo "FAIL: FREELY_INSTALL_ROOT missing"; exit 1; }
echo "OK_INSTALL_ROOT_KEY"
grep -q 'points to a version directory' "$F" || { echo "FAIL: version-dir guard missing"; exit 1; }
echo "OK_VERSION_GUARD"
