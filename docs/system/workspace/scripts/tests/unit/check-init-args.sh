#!/usr/bin/env bash
# RED/GREEN for raw-20261210T083210Z: init must write the explicitly passed
# --intent/--constitution values into config.toml (not hardcoded docs/ paths).
set -uo pipefail
ROOT="${1:-$(cd "$(dirname "${BASH_SOURCE[0]}")/../../../../../.." && pwd -P)}"
F="$ROOT/docs/system/workspace/scripts/runtime/freely"
grep -q 'upsert_config_key "$project" "INTENT_FILE" "$intent"' "$F" || { echo "FAIL: --intent ignored"; exit 1; }
echo "OK_INTENT_ARG"
grep -q 'upsert_config_key "$project" "CONSTITUTION_FILE" "$constitution"' "$F" || { echo "FAIL: --constitution ignored"; exit 1; }
echo "OK_CONSTITUTION_ARG"
grep -q 'AI_REASONING_EFFORT=$reasoning_effort' "$F" || { echo "FAIL: reasoning-effort ignored"; exit 1; }
echo "OK_REASONING_EFFORT"
