#!/usr/bin/env bash
# RED/GREEN for raw-20261210T082641Z: greenfield `freely init --auto` must
# materialize templates BEFORE the --intent/--constitution existence check.
# Static ordering check + dynamic helper materialization check (fast, hermetic).
set -uo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../../../../../.." && pwd -P)"
FREELY="$ROOT/docs/system/workspace/scripts/runtime/freely"
HELPER="$ROOT/bin/init-materialize-templates"

# 1. Ordering: --auto materialization call must precede the intent exists check.
mat_line="$(grep -n 'init-materialize-templates.*"true"' "$FREELY" | head -1 | cut -d: -f1)"
val_line="$(grep -n 'intent file not found' "$FREELY" | head -1 | cut -d: -f1)"
if [[ -z "${mat_line:-}" || -z "${val_line:-}" ]] || (( mat_line >= val_line )); then
  echo "FAIL: --auto materialization not before intent validation (mat=${mat_line:-none} val=${val_line:-none})"
  exit 1
fi
echo "OK_MATERIALIZE_BEFORE_VALIDATION"

# 2. Dynamic: helper materializes PROJECT_INTENT/CONSTITUTION from templates.
TMP="$(mktemp -d /tmp/freely-greenfield.XXXXXX 2>/dev/null | tr -d '\r\n')"
trap 'rm -rf "$TMP"' EXIT
mkdir -p "$TMP"
bash "$HELPER" "$ROOT" "$TMP" "$TMP/docs/PROJECT_INTENT.md" "$TMP/docs/CONSTITUTION.md" false true >/dev/null 2>&1
if [[ -f "$TMP/docs/PROJECT_INTENT.md" && -f "$TMP/docs/CONSTITUTION.md" ]]; then
  echo "OK_TEMPLATES_MATERIALIZED"
else
  echo "FAIL: templates not materialized"
  exit 1
fi
