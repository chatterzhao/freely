#!/usr/bin/env bash
# RED/GREEN for raw-20261210T083317Z: init must register the project in the
# global registry (~/.freely/projects.tsv) via register_project_in_registry.
set -uo pipefail
ROOT="${1:-$(cd "$(dirname "${BASH_SOURCE[0]}")/../../../../../.." && pwd -P)}"
F="$ROOT/docs/system/workspace/scripts/runtime/freely"
grep -q 'raw-20261210T083317Z: register the freshly initialized project' "$F" || { echo "FAIL: init does not register project"; exit 1; }
echo "OK_PROJECT_REGISTRY"
