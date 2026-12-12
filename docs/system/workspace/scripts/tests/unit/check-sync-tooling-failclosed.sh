#!/usr/bin/env bash
# RED/GREEN for raw-20261210T083106Z: sync-tooling must fail (not warn+return 0)
# when the source project lacks .freely/config.toml; tools.md must say config.toml.
set -uo pipefail
ROOT="${1:-$(cd "$(dirname "${BASH_SOURCE[0]}")/../../../../../.." && pwd -P)}"
grep -q 'tooling sync aborted: source config missing' "$ROOT/docs/system/workspace/scripts/runtime/lib/tooling-sync.sh" || { echo "FAIL: source config missing still silent"; exit 1; }
echo "OK_SYNC_FAILCLOSED"
grep -q '最小 `.freely/config.toml`' "$ROOT/docs/system/workspace/tools.md" || { echo "FAIL: tools.md config drift"; exit 1; }
echo "OK_DOC_ALIGNED"
