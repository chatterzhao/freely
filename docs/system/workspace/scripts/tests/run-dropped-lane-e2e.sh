#!/usr/bin/env bash
# AT-005 — dropped docs-only closeout lane, end to end (raw-20261129T064402Z).
#
# Proves the whole point of the lane on a REAL dropped closeout worktree:
#   baseline   -> local content_diverged + missing_local_title -> block
#   lane flag  -> local dimension skipped, platform facts untouched -> allow
#   wrapper    -> worktree-common.sh injects the flag by itself
#
# Usage:
#   bash run-dropped-lane-e2e.sh [<project>] [<raw-key-without-raw-prefix>]
# Defaults target the cluster-drop verdict worktree this lane was built for.
set -uo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../../../../.." && pwd -P)"
GATE="$ROOT/docs/system/workspace/scripts/lifecycle/raw-reconciliation-gate.py"
PROJECT="${1:-$HOME/Downloads/code/my-freely/freely-worktrees/fix-raw-20260717T121710Z-cluster-drop-verdict}"
RAW_KEY="${2:-20260717T121710Z}"

PASS=0
FAIL=0
ok()   { PASS=$((PASS + 1)); printf '  [ok] %s\n' "$1"; }
bad()  { FAIL=$((FAIL + 1)); printf '  [FAIL] %s\n' "$1"; }
report() {
  printf 'SUMMARY: %d ok, %d failed\n' "$PASS" "$FAIL"
  [ "$FAIL" -eq 0 ]
}

[[ -f "$GATE" ]] || { echo "gate missing: $GATE" >&2; exit 2; }
[[ -d "$PROJECT" ]] || { echo "project missing: $PROJECT" >&2; exit 2; }

_probe() {  # $1 = extra flags; prints "ok=<bool> local=<n> platform=<n> lane=<v>"
  python3 "$GATE" --project "$PROJECT" --raw-key "$RAW_KEY" --require-local $1 2>&1 \
  | python3 -c '
import json, sys
raw = sys.stdin.read()
try:
    receipt = json.loads(raw)
except Exception:
    print("ok=parse_error local=-1 platform=-1 lane=- local_checks=-")
    raise SystemExit
diagnostics = receipt.get("diagnostics") or []
local = [d for d in diagnostics if d.get("scope") == "local"]
platform = [d for d in diagnostics if d.get("scope") not in (None, "local")]
print("ok=%s local=%d platform=%d lane=%s local_checks=%s" % (
    receipt.get("ok"), len(local), len(platform),
    receipt.get("lane"), receipt.get("local_checks")))
'
}

_base="$(_probe "")"
_lane="$(_probe "--dropped-docs-only")"
_wrap_rc=0
bash -c 'set -uo pipefail; source "'"$ROOT"'/docs/system/workspace/scripts/worktree/worktree-common.sh"; \
  freely_wt_assert_raw_reconciled_readonly '"$RAW_KEY"' "'"$PROJECT"'"' >/dev/null 2>&1 || _wrap_rc=$?

echo "baseline: $_base"
echo "lane:     $_lane"
echo "wrapper:  rc=$_wrap_rc"
echo ""

case "$_base" in
  *"local=0 "*) bad "baseline must expose the local dimension (got: $_base)" ;;
  *)            ok "baseline blocks on the local dimension" ;;
esac

case "$_lane" in
  *"ok=True"*"local=0 "*) ok "lane skips the local dimension" ;;
  *)                      bad "lane must skip the local dimension (got: $_lane)" ;;
esac

case "$_lane" in
  *"lane=dropped-docs-only"*) ok "receipt records lane=dropped-docs-only (auditable)" ;;
  *)                          bad "receipt must record the lane (got: $_lane)" ;;
esac

case "$_lane" in
  *"platform=0 "*) ok "no platform fact was introduced by the lane" ;;
  *)               bad "lane must not add platform diagnostics (got: $_lane)" ;;
esac

[ "$_wrap_rc" -eq 0 ] \
  && ok "worktree-common.sh injects the lane flag on its own" \
  || bad "reconciliation wrapper must pass on a dropped closeout (rc=$_wrap_rc)"

report
