#!/usr/bin/env bash
# Regression: _gitee_update forwards projection labels like GitHub update does.
set -euo pipefail
ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/../../../../../.." && pwd -P)"
GITEE_REPO="owner/repo"
CAPTURE="$(mktemp)"; trap 'rm -f "$CAPTURE"' EXIT
# shellcheck source=/dev/null
source "$ROOT_DIR/bin/issue-sync.d/lib-platform.sh"
_gitee_cli() { printf '%s\n' "$*" >"$CAPTURE"; }
_gitee_update 123 "title" "body" "kind/raw,severity/p2"
OUT="$(cat "$CAPTURE")"
case "$OUT" in
  *"--labels kind/raw,severity/p2"*) echo "[PASS] gitee update forwards labels" ;;
  *) echo "[FAIL] gitee update missing labels: $OUT" >&2; exit 1 ;;
esac
