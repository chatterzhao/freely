#!/usr/bin/env bash
set -uo pipefail
source "$(dirname "${BASH_SOURCE[0]}")/harness.sh"
ROOT="$(git rev-parse --show-toplevel)"
python3 "$ROOT/docs/system/workspace/scripts/tests/test-doctor-source-mode.py" >/dev/null \
  && ut_ok "doctor source mode" || ut_bad "doctor source mode"
ut_report
