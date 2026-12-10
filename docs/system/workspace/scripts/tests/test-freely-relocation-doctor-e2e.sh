#!/usr/bin/env bash
# E2E: a relocated Freely project must keep doctor/live-status usable.
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/../../../../.." && pwd -P)"
TMP_DIR="$(mktemp -d /tmp/freely-relocation-e2e.XXXXXX)"
trap 'rm -rf "$TMP_DIR"' EXIT

PROJECT="$TMP_DIR/freely"
cp -a "$ROOT_DIR" "$PROJECT"

STALE="/definitely/not/here/old-freely-location"
python3 "$ROOT_DIR/docs/system/workspace/scripts/runtime/freely_config.py" upsert \
  --project "$PROJECT" --key PROJECT_ROOT --value "$STALE" >/dev/null

OUT="$("$ROOT_DIR/bin/freely" doctor --project "$PROJECT" 2>&1)" || true

if grep -q "PROJECT_ROOT directory does not exist" <<<"$OUT"; then
  echo "[FAIL] doctor still hard-fails after relocation"
  echo "$OUT" | tail -20
  exit 1
fi
if ! grep -q "PROJECT_ROOT repaired after relocation" <<<"$OUT"; then
  echo "[FAIL] no repair notice from doctor"
  echo "$OUT" | tail -20
  exit 1
fi

ACTUAL="$(python3 "$ROOT_DIR/docs/system/workspace/scripts/runtime/freely_config.py" get --project "$PROJECT" --key PROJECT_ROOT)"
if [[ "$ACTUAL" != "$PROJECT" ]]; then
  echo "[FAIL] config PROJECT_ROOT not repaired: $ACTUAL"
  exit 1
fi
if [[ ! -f "$PROJECT/.freely/run/project-root-repair-audit.jsonl" ]]; then
  echo "[FAIL] audit record missing"
  exit 1
fi

LIVE_OUT="$("$ROOT_DIR/bin/freely" live-status --project "$PROJECT" 2>&1)" || true
if grep -q "PROJECT_ROOT directory does not exist" <<<"$LIVE_OUT"; then
  echo "[FAIL] live-status still hard-fails after relocation"
  exit 1
fi

echo "[PASS] doctor/live-status usable after relocation"
