#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/../../../../.." && pwd -P)"
export PYTHONUTF8=1
export PYTHONIOENCODING=utf-8

python3 "$ROOT_DIR/docs/system/workspace/scripts/tests/test-utf8-text-io.py"
python3 "$ROOT_DIR/docs/system/workspace/scripts/tests/test-windows-bootstrap.py"
python3 "$ROOT_DIR/docs/system/workspace/scripts/tests/test-worktree-seed.py"
