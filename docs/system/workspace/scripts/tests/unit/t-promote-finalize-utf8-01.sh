#!/usr/bin/env bash
set -uo pipefail
source "$(dirname "${BASH_SOURCE[0]}")/harness.sh"
ROOT="$(git rev-parse --show-toplevel)"
python3 "$ROOT/docs/system/workspace/scripts/tests/test-promote-finalize-utf8.py" >/dev/null \
  && ut_ok "promote-finalize utf8" || ut_bad "promote-finalize utf8"
ut_report
