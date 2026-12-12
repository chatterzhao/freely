#!/usr/bin/env bash
# RED/GREEN for raw-20261210T083019Z: README cp steps must include the rename
# to the registry config_file; cline has a template; release command is dispatched.
set -uo pipefail
ROOT="${1:-$(cd "$(dirname "${BASH_SOURCE[0]}")/../../../../../.." && pwd -P)}"
grep -q 'mv ~/.ai-auth/claude-apikey-personal/settings.json.example' "$ROOT/templates/ai-auth/README.md" || { echo "FAIL: README lacks rename step"; exit 1; }
echo "OK_AI_AUTH_README_RENAME"
[[ -f "$ROOT/templates/ai-auth/cline-apikey-EXAMPLE/data/settings/providers.json.example" ]] || { echo "FAIL: cline template missing"; exit 1; }
echo "OK_CLINE_TEMPLATE"
grep -q 'release-ai-auth-templates)' "$ROOT/docs/system/workspace/scripts/runtime/freely" || { echo "FAIL: release command not dispatched"; exit 1; }
echo "OK_RELEASE_DISPATCH"
