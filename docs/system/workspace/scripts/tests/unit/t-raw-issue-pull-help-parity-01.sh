#!/usr/bin/env bash
# AT-001/AT-002 (raw-20261210T112350Z): top-level help for raw-issue-pull must
# match the implementation's parameter set (no phantom --project).
set -uo pipefail
source "$(dirname "${BASH_SOURCE[0]}")/harness.sh"
ROOT="$(git rev-parse --show-toplevel)"
python3 "$ROOT/docs/system/workspace/scripts/tests/test-raw-issue-pull-help-parity.py" >/dev/null \
  && ut_ok "raw-issue-pull top-level help matches implementation" \
  || ut_bad "raw-issue-pull top-level help matches implementation"
ut_report
