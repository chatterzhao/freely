#!/usr/bin/env bash
set -uo pipefail
source "$(dirname "${BASH_SOURCE[0]}")/harness.sh"
ROOT="$(git rev-parse --show-toplevel)"
python3 "$ROOT/docs/system/workspace/scripts/tests/test-permission-mechanism-wiring.py" >/dev/null \
  && ut_ok "registry permission.mechanism wired into acp-bridge" || ut_bad "registry permission.mechanism wired into acp-bridge"
ut_report
