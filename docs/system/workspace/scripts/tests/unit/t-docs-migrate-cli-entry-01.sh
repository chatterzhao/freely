#!/usr/bin/env bash
set -uo pipefail
source "$(dirname "${BASH_SOURCE[0]}")/harness.sh"
ROOT="$(git rev-parse --show-toplevel)"
python3 "$ROOT/docs/system/workspace/scripts/tests/test-docs-migrate-cli-entry.py" >/dev/null \
  && ut_ok "docs-migrate CLI entry reachable" || ut_bad "docs-migrate CLI entry reachable"
ut_report
