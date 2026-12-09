#!/usr/bin/env bash
set -uo pipefail
source "$(dirname "${BASH_SOURCE[0]}")/harness.sh"
ROOT="$(git rev-parse --show-toplevel)"
python3 "$ROOT/docs/system/workspace/scripts/tests/test-acp-usage-field-names.py" >/dev/null \
  && ut_ok "ACP usage field naming normalized" || ut_bad "ACP usage field naming normalized"
ut_report
