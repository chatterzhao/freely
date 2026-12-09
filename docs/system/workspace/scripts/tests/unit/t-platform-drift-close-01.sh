#!/usr/bin/env bash
set -uo pipefail
source "$(dirname "${BASH_SOURCE[0]}")/harness.sh"
ROOT="$(git rev-parse --show-toplevel)"
python3 "$ROOT/docs/system/workspace/scripts/tests/test-platform-drift-close.py" >/dev/null \
  && ut_ok "platform drift close" || ut_bad "platform drift close"
ut_report
