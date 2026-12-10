#!/usr/bin/env bash
# AT-001/AT-002 (raw-20261210T113200Z): governance-check must keep field
# existence checks correct when ripgrep is unavailable.
set -uo pipefail
source "$(dirname "${BASH_SOURCE[0]}")/harness.sh"
ROOT="$(git rev-parse --show-toplevel)"
python3 "$ROOT/docs/system/workspace/scripts/tests/test-governance-check-rg-fallback.py" >/dev/null \
  && ut_ok "governance-check rg fallback works" \
  || ut_bad "governance-check rg fallback works"
ut_report
