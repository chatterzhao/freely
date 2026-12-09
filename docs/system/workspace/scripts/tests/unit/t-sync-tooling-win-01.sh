#!/usr/bin/env bash
# Function-level contract for raw-20261201T084708Z:
# sync_project_tooling_from_source() must not interpolate an unbound
# PROJECT_ROOT under `set -u` (Windows worker worktrees).
set -uo pipefail
source "$(dirname "${BASH_SOURCE[0]}")/harness.sh"

ut_load_runtime
ut_require_function sync_project_tooling_from_source

block="$(sed -n '/^sync_project_tooling_from_source()/,/^}/p' "$UT_RUNTIME")"

# Fail-closed: no quoted bare ${PROJECT_ROOT} may remain in the sync block.
needle="'\${PROJECT_ROOT}'"
assert_not_contains "$block" "$needle" "sync block has no unbound quoted PROJECT_ROOT"

# The safe expansion must be present where the oracle used to be bare.
assert_contains "$block" '${PROJECT_ROOT:-$source_project}' "sync block uses safe PROJECT_ROOT expansion"

ut_report
