#!/usr/bin/env bash
set -uo pipefail
source "$(dirname "${BASH_SOURCE[0]}")/harness.sh"
ROOT="$(git rev-parse --show-toplevel)"
python3 "$ROOT/docs/system/workspace/scripts/tests/test-daemon-stop-base-tool-unbound.py" >/dev/null \
  && ut_ok "daemon stop base tool unbound-safe" || ut_bad "daemon stop base tool unbound-safe"
ut_report
