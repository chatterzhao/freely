#!/usr/bin/env bash
# RED/GREEN for raw-20261210T082641Z: greenfield `freely init --auto` must
# materialize PROJECT_INTENT.md / CONSTITUTION.md from templates before the
# existence check, so the command can bootstrap a fresh project.
set -uo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../../../../../.." && pwd -P)"
TMP="$(mktemp -d /tmp/freely-greenfield.XXXXXX 2>/dev/null | tr -d '\r\n')"
trap 'rm -rf "$TMP"' EXIT
cd "$TMP" || exit 1
git init -q

"$ROOT/bin/freely" init \
  --project "$TMP" \
  --intent "$TMP/docs/PROJECT_INTENT.md" \
  --constitution "$TMP/docs/CONSTITUTION.md" \
  --auto >"$TMP/init.log" 2>&1
rc=$?
if [[ "$rc" -ne 0 ]]; then
  echo "FAIL: init exit $rc"
  grep -m1 'intent file not found\|ERROR' "$TMP/init.log" >&2 || true
  exit 1
fi
echo "OK_INIT_EXIT_0"
if [[ -f "$TMP/docs/PROJECT_INTENT.md" && -f "$TMP/docs/CONSTITUTION.md" ]]; then
  echo "OK_TEMPLATES_MATERIALIZED"
else
  echo "FAIL: templates not materialized"
  exit 1
fi
