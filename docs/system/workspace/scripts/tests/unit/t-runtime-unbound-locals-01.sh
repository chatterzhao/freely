#!/usr/bin/env bash
# Unit-level regression for runtime start/stop unbound locals (raw-20261204T130216Z).
set -uo pipefail
source "$(dirname "${BASH_SOURCE[0]}")/harness.sh"
ROOT="$(git rev-parse --show-toplevel)"
bash "$ROOT/docs/system/workspace/scripts/tests/test-freely-runtime-unbound-locals" --all \
  && ut_ok "runtime start/stop unbound locals" \
  || ut_bad "runtime start/stop unbound locals"
ut_report
