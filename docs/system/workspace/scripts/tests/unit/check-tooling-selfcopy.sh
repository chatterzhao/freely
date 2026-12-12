#!/usr/bin/env bash
# RED/GREEN for raw-20261210T102417Z (narrowed): sync-tooling must not cp a file
# onto itself when freely_root == dev_project_root (set -euo pipefail).
set -uo pipefail
ROOT="${1:-$(cd "$(dirname "${BASH_SOURCE[0]}")/../../../../../.." && pwd -P)}"
F="$ROOT/docs/system/workspace/scripts/runtime/lib/tooling-sync.sh"
grep -q 'raw-20261210T102417Z: self-hosting' "$F" || { echo "FAIL: self-copy guard missing"; exit 1; }
echo "OK_SELFCOPY_GUARD"
grep -q '"$_roles_src" != "$_roles_dst"' "$F" || { echo "FAIL: roles self-copy guard missing"; exit 1; }
echo "OK_ROLES_GUARD"
