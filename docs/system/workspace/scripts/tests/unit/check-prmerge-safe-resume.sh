#!/usr/bin/env bash
# RED/GREEN for raw-20261210T124215Z: pr-merge must classify leading commits
# and give wrapped safe-resume guidance (no raw git push instruction).
set -uo pipefail
ROOT="${1:-$(cd "$(dirname "${BASH_SOURCE[0]}")/../../../../../.." && pwd -P)}"
F="$ROOT/docs/system/workspace/scripts/worktree/pr-merge-guarded"
grep -q '领先提交仅为可重建 bookkeeping' "$F" || { echo "FAIL: safe guidance missing"; exit 1; }
echo "OK_SAFE_GUIDANCE"
grep -q '领先提交含非 bookkeeping 改动' "$F" || { echo "FAIL: unsafe fail-closed missing"; exit 1; }
echo "OK_UNSAFE_FAILCLOSED"
grep -q 'git push $_PM_PRIMARY_REMOTE $source_branch' "$F" && { echo "FAIL: raw git push still in guidance"; exit 1; }
echo "OK_NO_RAW_PUSH"
