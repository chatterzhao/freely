#!/usr/bin/env bash
# Layer timing for raw-20261202T125040Z (baseline measurement).
set -uo pipefail
cd "$(dirname "$0")" || exit 1
export TMPDIR=/tmp PYTHONUTF8=1 PYTHONIOENCODING=utf-8

echo "MEASURE START $(date -u +%Y-%m-%dT%H:%M:%SZ)"
s=$(date +%s)
bash docs/system/workspace/scripts/tests/test-runtime-unit >/dev/null 2>&1
rc_unit=$?
e=$(date +%s)
echo "UNIT_ELAPSED=$((e-s))s rc=$rc_unit"

s=$(date +%s)
python3 docs/system/workspace/scripts/tests/test-runtime-tdd-evidence.py >/dev/null 2>&1
rc_tdd=$?
e=$(date +%s)
echo "TDD_ELAPSED=$((e-s))s rc=$rc_tdd"
echo "MEASURE END $(date -u +%Y-%m-%dT%H:%M:%SZ)"
