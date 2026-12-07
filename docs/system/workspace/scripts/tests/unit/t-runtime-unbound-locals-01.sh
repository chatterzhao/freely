#!/usr/bin/env bash
# Unit-level regression for runtime start/stop unbound locals (raw-20261204T130216Z).
set -euo pipefail
ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/../../../../../.." && pwd -P)"
bash "$ROOT_DIR/docs/system/workspace/scripts/tests/test-freely-runtime-unbound-locals" --all
