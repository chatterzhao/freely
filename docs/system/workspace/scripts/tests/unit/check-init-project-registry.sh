#!/usr/bin/env bash
# RED/GREEN for raw-20261210T083317Z: init must register the project in the
# global registry (~/.freely/projects.tsv) via register_project_in_registry.
set -uo pipefail
ROOT="${1:-$(cd "$(dirname "${BASH_SOURCE[0]}")/../../../../../.." && pwd -P)}"
F="$ROOT/docs/system/workspace/scripts/runtime/freely"
awk 'BEGIN{ininit=0} /^cmd_init\(\) \{/{ininit=1} ininit && /register_project_in_registry "$project"/{found=1} /^cmd_set_tool\(\) \{/{ininit=0} END{exit found?0:1}' "$F" || { echo "FAIL: init does not register project"; exit 1; }
echo "OK_PROJECT_REGISTRY"
