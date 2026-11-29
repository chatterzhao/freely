#!/usr/bin/env bash
# AT-003 — dropped docs-only closeout lane detection (raw-20261129T064402Z).
#
# Contract: `worktree-common.sh` owns ONE lane detector.  The replica
# reconciliation wrapper must inject `--dropped-docs-only` when it fires,
# so pr-merge / pr-review / wt-close need no change of their own.
set -uo pipefail
source "$(dirname "${BASH_SOURCE[0]}")/harness.sh"

COMMON="$UT_PROJECT_ROOT/docs/system/workspace/scripts/worktree/worktree-common.sh"

if ! declare -F ut_report >/dev/null 2>&1; then
  echo "harness.sh did not load" >&2
  exit 2
fi

# worktree-common.sh enables `set -e`; the callers that source it already run
# under `set -e`, so keep that and always probe through `|| rc=$?`.
source "$COMMON"

if ! declare -F freely_wt_raw_closeout_lane >/dev/null 2>&1; then
  assert_eq "present" "absent" "freely_wt_raw_closeout_lane is defined"
  ut_report
  exit $?
fi

_tmp="$(ut_sandbox)"

_mk_issue() {  # $1 = raw key, $2 = phase_state line
  mkdir -p "$_tmp/docs/B1-docs/raw-$1"
  printf -- '---\nlocal_id: raw-%s\n%s\n---\n\nbody\n' "$1" "$2" \
    >"$_tmp/docs/B1-docs/raw-$1/issue.md"
}

_probe() {  # $1 = raw key; echoes the function's exit code
  local rc=0
  freely_wt_raw_closeout_lane "$1" "$_tmp" || rc=$?
  printf '%s' "$rc"
}

_mk_issue 20260101T000000Z "phase_state: dropped"
assert_eq "0" "$(_probe 20260101T000000Z)" "dropped → lane detected"

_mk_issue 20260102T000000Z "phase_state: absorbed"
assert_eq "1" "$(_probe 20260102T000000Z)" "absorbed → not a closeout lane"

_mk_issue 20260103T000000Z "phase_state: proposed"
assert_eq "1" "$(_probe 20260103T000000Z)" "proposed → not a closeout lane"

_mk_issue 20260104T000000Z "phase_state: 'dropped'"
assert_eq "0" "$(_probe 20260104T000000Z)" "single-quoted dropped → lane detected"

_mk_issue 20260105T000000Z 'phase_state: "dropped"'
assert_eq "0" "$(_probe 20260105T000000Z)" "double-quoted dropped → lane detected"

assert_eq "1" "$(_probe 20991231T000000Z)" "missing issue document → not a lane"

assert_contains "$(declare -f freely_wt_assert_raw_reconciled_readonly)" \
  "--dropped-docs-only" \
  "reconciliation wrapper injects the lane flag"

ut_report
