#!/usr/bin/env bash
# RED/GREEN for raw-20261210T082932Z:
#  - init must release agent-table.toml.example (not a placeholder active config)
#  - harness-status must report placeholder slots as unconfigured
#  - three slot->base_tool sites must not use ad-hoc split/parameter expansion
set -uo pipefail
ROOT="${1:-$(cd "$(dirname "${BASH_SOURCE[0]}")/../../../../../.." && pwd -P)}"
R="$ROOT/docs/system/workspace/scripts/runtime"

grep -q '_at_dst="$project/.freely/agent-table.toml.example"' "$R/freely" || { echo "FAIL: init still releases placeholder as active config"; exit 1; }
echo "OK_INIT_EXAMPLE"
grep -q '尚未配置 AI slot' "$R/harness_status.py" || { echo "FAIL: harness-status has no placeholder handling"; exit 1; }
echo "OK_PLACEHOLDER_WARNING"
if grep -q 'base_tool="${tool%%-\*}\}"' "$R/tool-launchers.sh" || grep -q 'slot.split("-", 1)\[0\]' "$R/agent_session_restore.py" || grep -q 'slot.split("-")\[0\]' "$R/agent_working.py"; then
  echo "FAIL: ad-hoc slot->base_tool parsing remains"; exit 1
fi
echo "OK_REGISTRY_SLOT_PARSING"
