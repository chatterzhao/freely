#!/usr/bin/env bash
# RED/GREEN for raw-20261210T083301Z: parse_env_file must skip comment lines
# (matching credentials-setup.sh) and the template documents export policy.
set -uo pipefail
ROOT="${1:-$(cd "$(dirname "${BASH_SOURCE[0]}")/../../../../../.." && pwd -P)}"
F="$ROOT/docs/system/workspace/scripts/runtime/freely_user_env.py"
grep -q 'stripped.startswith("#")' "$F" || { echo "FAIL: comments not skipped"; exit 1; }
echo "OK_COMMENTS_SKIPPED"
grep -q '解析契约（raw-20261210T083301Z）' "$ROOT/templates/credentials.env.example" || { echo "FAIL: contract not documented"; exit 1; }
echo "OK_CONTRACT_DOCUMENTED"
