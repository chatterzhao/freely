#!/usr/bin/env bash
# Regression test for raw-20261207T034257Z:
# `freely daemon stop` must not crash with `unbound variable` when there are no
# watchdog/dispatcher/supervisor pid files (the common "nothing running" path).
#
# It runs the REAL runtime script's `daemon stop` against a throwaway,
# initialized project directory (config copied in) so the pid discovery paths
# find nothing. The bug being locked in: stop_project_runtime declared
# supervisor_candidates/watchdog_candidates/dispatcher_candidates without
# initialising them, so `set -u` aborted at the first `[[ -n "$watchdog_candidates" ]]`.
set -u

RT="docs/system/workspace/scripts/runtime/freely"
[[ -f "$RT" ]] || { echo "FAIL: runtime script not found: $RT"; exit 2; }

TMP="$(mktemp -d "${TMPDIR:-/tmp}/freely-stop-unbound.XXXXXX")"
trap 'rm -rf "$TMP"' EXIT
mkdir -p "$TMP/.freely"
if [[ -f .freely/config.toml ]]; then
  cp .freely/config.toml "$TMP/.freely/" 2>/dev/null || true
fi
if [[ -f .freely/agent-table.toml ]]; then
  cp .freely/agent-table.toml "$TMP/.freely/" 2>/dev/null || true
fi

out="$(bash "$RT" daemon stop --project "$TMP" 2>&1 || true)"

if printf '%s' "$out" | grep -q "unbound variable"; then
  echo "FAIL: daemon stop hit unbound variable"
  printf '%s\n' "$out" | tail -5
  exit 1
fi

echo "OK: daemon stop exited without unbound variable"
exit 0
