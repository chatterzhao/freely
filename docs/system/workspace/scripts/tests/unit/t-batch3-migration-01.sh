#!/usr/bin/env bash
set -uo pipefail
source "$(dirname "${BASH_SOURCE[0]}")/harness.sh"
ROOT="$(git rev-parse --show-toplevel)"
python3 "$ROOT/docs/system/workspace/scripts/tests/test-batch3-migration.py" >/dev/null \
  && ut_ok "batch3 migration" || ut_bad "batch3 migration"
ut_report
