#!/usr/bin/env bash
# RED/GREEN for raw-20261210T113625Z: wt-close must treat branches fully merged
# to develop as consistent (no hash-based cherry-pick ping-pong).
set -uo pipefail
ROOT="${1:-$(cd "$(dirname "${BASH_SOURCE[0]}")/../../../../../.." && pwd -P)}"
F="$ROOT/docs/system/workspace/scripts/worktree/wt-close"
grep -q 'raw-20261210T113625Z: after a guarded merge' "$F" || { echo "FAIL: merged-branch escape missing"; exit 1; }
echo "OK_MERGED_ESCAPE"
grep -q 'both branches fully merged to develop' "$F" || { echo "FAIL: escape message missing"; exit 1; }
echo "OK_ESCAPE_MESSAGE"
