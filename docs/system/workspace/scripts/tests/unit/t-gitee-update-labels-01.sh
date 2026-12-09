#!/usr/bin/env bash
# Regression: _gitee_update forwards projection labels like GitHub update does.
set -uo pipefail
source "$(dirname "${BASH_SOURCE[0]}")/harness.sh"
ROOT="$(git rev-parse --show-toplevel)"
GITEE_REPO="owner/repo"
CAPTURE="$(mktemp)"
trap 'rm -f "$CAPTURE"; ut_cleanup' EXIT
# shellcheck source=/dev/null
source "$ROOT/bin/issue-sync.d/lib-platform.sh"
_gitee_cli() { printf '%s\n' "$*" >"$CAPTURE"; }
_gitee_update 123 "title" "body" "kind/raw,severity/p2"
OUT="$(cat "$CAPTURE")"
case "$OUT" in
  *"--labels kind/raw,severity/p2"*) ut_ok "gitee update forwards labels" ;;
  *) ut_bad "gitee update missing labels: $OUT" ;;
esac
ut_report
