#!/usr/bin/env bash
# RED/GREEN for raw-20261210T083153Z: consent gate must read real configured
# mode, persist decision, and the template must not ship a false "accepted".
set -uo pipefail
ROOT="${1:-$(cd "$(dirname "${BASH_SOURCE[0]}")/../../../../../.." && pwd -P)}"
F="$ROOT/docs/system/workspace/scripts/runtime/freely"
grep -q 'FREELY_ACTIVATION_CONSENT_STATUS = "accepted"' "$ROOT/templates/config.toml.example" && { echo "FAIL: template ships false accepted"; exit 1; }
echo "OK_TEMPLATE_NOT_ACCEPTED"
grep -q 'record_default_autonomy_contract()' "$F" && { echo "FAIL: dead code remains"; exit 1; }
echo "OK_DEAD_CODE_REMOVED"
grep -q '_configured_mode=' "$F" || { echo "FAIL: gate ignores configured mode"; exit 1; }
echo "OK_GATE_READS_CONFIG"
grep -q 'FREELY_ACTIVATION_CONSENT_STATUS" "$FREELY_INIT_CONSENT_STATUS"' "$F" || { echo "FAIL: consent not persisted"; exit 1; }
echo "OK_CONSENT_PERSISTED"
