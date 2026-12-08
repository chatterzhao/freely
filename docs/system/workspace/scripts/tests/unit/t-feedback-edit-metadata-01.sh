#!/usr/bin/env bash
# Function-level RED->GREEN regression: feedback edit preserves platform metadata.
set -uo pipefail
source "$(dirname "${BASH_SOURCE[0]}")/harness.sh"
ROOT="$(git rev-parse --show-toplevel)"
python3 "$ROOT/docs/system/workspace/scripts/tests/test-feedback-edit-metadata-fidelity.py" \
  && ut_ok "feedback edit metadata fidelity" \
  || ut_bad "feedback edit metadata fidelity"
ut_report
