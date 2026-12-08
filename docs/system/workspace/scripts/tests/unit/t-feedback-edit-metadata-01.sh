#!/usr/bin/env bash
# Function-level RED→GREEN regression: feedback edit preserves platform metadata.
set -euo pipefail
ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/../../../../../.." && pwd -P)"
python3 "$ROOT_DIR/docs/system/workspace/scripts/tests/test-feedback-edit-metadata-fidelity.py"
echo "[PASS] feedback edit metadata fidelity"
