#!/usr/bin/env bash
# Same-consumer cold/warm comparison for raw-20261202T125040Z (AT-003).
# Both runs execute the IDENTICAL consumer (test-runtime-unit) with the
# IDENTICAL assertions; only the cache state differs. That isolates the
# cache effect without the RED probe's non-cacheable work.
set -uo pipefail
cd "$(dirname "$0")" || exit 1
export TMPDIR=/tmp PYTHONUTF8=1 PYTHONIOENCODING=utf-8
CACHE="$PWD/.freely/run/unit-cache"
# Also clear the historic wrong-location cache from the earlier buggy revision.
rm -rf "$PWD/docs/.freely/run/unit-cache"

echo "=== COLD (no cache, real corpus run) ==="
rm -rf "$CACHE"
s=$(date +%s)
bash docs/system/workspace/scripts/tests/test-runtime-unit > /tmp/perf-cold.log 2>&1
rc1=$?
e=$(date +%s); cold=$((e-s))
tail -1 /tmp/perf-cold.log
echo "COLD_ELAPSED=${cold}s rc=$rc1"

echo "=== WARM (cache hit, same consumer + same assertions) ==="
s=$(date +%s)
bash docs/system/workspace/scripts/tests/test-runtime-unit > /tmp/perf-warm.log 2>&1
rc2=$?
e=$(date +%s); warm=$((e-s))
tail -1 /tmp/perf-warm.log
echo "WARM_ELAPSED=${warm}s rc=$rc2"

echo "=== result parity (identical verdict, not just speed) ==="
if diff -q /tmp/perf-cold.log /tmp/perf-warm.log >/dev/null; then
  echo "OUTPUT_IDENTICAL=yes"
else
  echo "OUTPUT_IDENTICAL=no"
fi

echo "=== other consumer still passes with full assertions ==="
python3 docs/system/workspace/scripts/tests/test-runtime-tdd-evidence.py > /tmp/perf-tdd.log 2>&1
rc3=$?
tail -1 /tmp/perf-tdd.log
echo "TDD_RC=$rc3"

echo "VERDICT COLD=${cold}s WARM=${warm}s SAVED=$((cold-warm))s RC=$rc1/$rc2/$rc3"
