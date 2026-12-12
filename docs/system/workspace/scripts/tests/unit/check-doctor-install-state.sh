#!/usr/bin/env bash
# RED/GREEN for raw-20261210T083245Z: doctor must resolve install-state checker
# from the freely root (not $project) and print an explicit unavailable line.
set -uo pipefail
ROOT="${1:-$(cd "$(dirname "${BASH_SOURCE[0]}")/../../../../../.." && pwd -P)}"
F="$ROOT/docs/system/workspace/scripts/runtime/freely"
grep -q '_isc="$SELF_ROOT/docs/system/workspace/scripts/quality/install-state-check.py"' "$F" || { echo "FAIL: checker path still uses $project"; exit 1; }
echo "OK_ROOT_PATH"
grep -q '_isc_out="$(python3 "$_isc" --project "$SELF_ROOT"' "$F" || { echo "FAIL: checker compares wrong project"; exit 1; }
echo "OK_ROOT_COMPARE"
grep -q 'install_state: unavailable' "$F" || { echo "FAIL: no else branch"; exit 1; }
echo "OK_EXPLICIT_UNAVAILABLE"
