#!/usr/bin/env bash
set -uo pipefail
source "$(dirname "${BASH_SOURCE[0]}")/harness.sh"
ROOT="$(git rev-parse --show-toplevel)"
python3 "$ROOT/docs/system/workspace/scripts/tests/test-credential-readiness.py" >/dev/null \
  && ut_ok "credential readiness" || ut_bad "credential readiness"
ut_report
