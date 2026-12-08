#!/usr/bin/env bash
set -uo pipefail
source "$(dirname "${BASH_SOURCE[0]}")/harness.sh"
ROOT="$(git rev-parse --show-toplevel)"
python3 "$ROOT/docs/system/workspace/scripts/tests/test-feedback-mktemp-safe.py" >/dev/null \
  && ut_ok "mktemp literal /tmp" || ut_bad "mktemp literal /tmp"
ut_report
