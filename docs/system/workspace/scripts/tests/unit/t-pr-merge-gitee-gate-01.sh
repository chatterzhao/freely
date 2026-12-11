#!/usr/bin/env bash
# AT-003 (raw-20261210T125009Z): platform-neutral PR gate regression.
set -uo pipefail
source "$(dirname "${BASH_SOURCE[0]}")/harness.sh"
ROOT="$(git rev-parse --show-toplevel)"
python3 "$ROOT/docs/system/workspace/scripts/tests/test-pr-merge-gitee-gate.py" >/dev/null \
  && ut_ok "Gitee OPEN PR satisfies merge PR gate" \
  || ut_bad "Gitee OPEN PR satisfies merge PR gate"
ut_report
