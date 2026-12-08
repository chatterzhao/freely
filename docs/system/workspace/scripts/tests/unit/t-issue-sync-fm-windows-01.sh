#!/usr/bin/env bash
set -uo pipefail
source "$(dirname "${BASH_SOURCE[0]}")/harness.sh"
ROOT="$(git rev-parse --show-toplevel)"
python3 "$ROOT/docs/system/workspace/scripts/tests/test-issue-sync-fm-windows.py" >/dev/null \
  && ut_ok "issue-sync frontmatter windows" || ut_bad "issue-sync frontmatter windows"
ut_report
