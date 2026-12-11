#!/usr/bin/env bash
# RED-GREEN test for raw-20261210T082759Z: runtime slot resolver must
# distinguish "registry query failed" (tool error) from "slot naming
# convention violation" (user error).
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/../../../../.." && pwd -P)"

# shellcheck disable=SC1090
source "$ROOT_DIR/docs/system/workspace/scripts/runtime/freely"

# ── Case 1: compliant registered slot passes validation ──
if out="$(_validate_base_tool_from_slot "cline-account-default" "test-case-1" 2>&1)"; then
  echo "[ok] compliant slot accepted"
else
  echo "[FAIL] compliant slot rejected: ${out}" >&2
  exit 1
fi

# ── Case 2: broken registry must surface as tool error, not user error ──
TOOL_REGISTRY="/nonexistent/tool-registry.toml"
run="$( ( _validate_base_tool_from_slot "cline-account-default" "test-case-2" 2>&1; echo "RC=$?" ) || true )"
if grep -q "Registry query failed" <<<"$run"; then
  echo "[ok] registry failure reported"
else
  echo "[FAIL] expected 'Registry query failed', got:" >&2
  echo "$run" >&2
  exit 1
fi
if grep -q "Slot naming convention violation" <<<"$run"; then
  echo "[FAIL] registry failure misreported as naming violation" >&2
  echo "$run" >&2
  exit 1
fi

echo "[PASS] runtime disambiguates registry failure from naming violation"