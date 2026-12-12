#!/usr/bin/env bash
# RED/GREEN for raw-20261210T082947Z: a project-facing AGENTS template exists,
# ensure_project_agents_md uses it, and the root/example parity test stays green.
set -uo pipefail
ROOT="${1:-$(cd "$(dirname "${BASH_SOURCE[0]}")/../../../../../.." && pwd -P)}"
[[ -f "$ROOT/templates/AGENTS.project.md.template" ]] || { echo "FAIL: project AGENTS template missing"; exit 1; }
echo "OK_PROJECT_TEMPLATE"
grep -q 'AGENTS.project.md.template' "$ROOT/docs/system/workspace/scripts/runtime/freely" || { echo "FAIL: init does not use project template"; exit 1; }
echo "OK_INIT_USES_TEMPLATE"
(cd "$ROOT" && python3 docs/system/workspace/scripts/tests/test-example-runtime-parity.py >/dev/null 2>&1) || { echo "FAIL: parity test red"; exit 1; }
echo "OK_PARITY"
