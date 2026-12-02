#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/../../../../.." && pwd -P)"
source "$ROOT_DIR/docs/system/workspace/scripts/runtime/utf8-env.sh"

python3 "$ROOT_DIR/docs/system/workspace/scripts/tests/test-windows-bootstrap.py"
python3 "$ROOT_DIR/docs/system/workspace/scripts/tests/test-worktree-seed.py"
