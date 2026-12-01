#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/../../../../.." && pwd -P)"
source "$ROOT_DIR/docs/system/workspace/scripts/runtime/utf8-env.sh"

python3 "$ROOT_DIR/docs/system/workspace/scripts/tests/test-utf8-text-io.py"
# Owned by the parallel Windows bootstrap branch; run it when merged together.
if [[ -f "$ROOT_DIR/docs/system/workspace/scripts/tests/test-windows-bootstrap.py" ]]; then
  python3 "$ROOT_DIR/docs/system/workspace/scripts/tests/test-windows-bootstrap.py"
fi
python3 "$ROOT_DIR/docs/system/workspace/scripts/tests/test-worktree-seed.py"
