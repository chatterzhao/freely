#!/usr/bin/env bash
set -uo pipefail
source "$(dirname "${BASH_SOURCE[0]}")/harness.sh"
ROOT="$(git rev-parse --show-toplevel)"
python3 "$ROOT/docs/system/workspace/scripts/tests/test-merge-lane.py" >/dev/null \
  && ut_ok "merge lane" || ut_bad "merge lane"
ut_report
