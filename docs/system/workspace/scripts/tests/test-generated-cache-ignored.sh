#!/usr/bin/env bash
# Regression test: docs/B1-docs/ISSUES.md is a generated cache (bin/issue-index)
# and must be ignored so pr-merge-guarded's clean check does not treat it as
# lost work. Real untracked files must still be detected.
#
# Usage: test-generated-cache-ignored.sh [at-001|at-002|at-003]
set -uo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd -P)"
ROOT="$(git -C "$SCRIPT_DIR" rev-parse --show-toplevel 2>/dev/null || cd "$SCRIPT_DIR/../../../.." && pwd)"
if [[ -z "${ROOT:-}" || ! -d "$ROOT/.git" && ! -f "$ROOT/.git" ]]; then
  # worktrees have .git as a file; fall back to rev-parse from cwd
  ROOT="$(git rev-parse --show-toplevel 2>/dev/null || echo "")"
fi

TARGET="docs/B1-docs/ISSUES.md"
PROBE="docs/B1-docs/freely-untracked-probe-$$.txt"

cleanup() {
  [[ -f "$ROOT/$PROBE" ]] && rm -f "$ROOT/$PROBE"
  return 0
}
trap cleanup EXIT

case_at_001() {
  if git -C "$ROOT" check-ignore -q "$TARGET"; then
    echo "PASS at-001: $TARGET is ignored"
    return 0
  fi
  echo "FAIL at-001: $TARGET is NOT ignored"
  return 1
}

case_at_002() {
  local created=0
  if [[ ! -f "$ROOT/$TARGET" ]]; then
    mkdir -p "$ROOT/docs/B1-docs"
    : > "$ROOT/$TARGET"
    created=1
  fi
  local hit
  hit="$(git -C "$ROOT" ls-files --others --exclude-standard -- "$TARGET" 2>/dev/null || true)"
  [[ "$created" == "1" ]] && rm -f "$ROOT/$TARGET"
  if [[ -n "$hit" ]]; then
    echo "FAIL at-002: generated cache appears in untracked scan"
    return 1
  fi
  echo "PASS at-002: generated cache excluded from untracked scan"
  return 0
}

case_at_003() {
  mkdir -p "$ROOT/docs/B1-docs"
  : > "$ROOT/$PROBE"
  local hit
  hit="$(git -C "$ROOT" ls-files --others --exclude-standard -- "$PROBE" 2>/dev/null || true)"
  rm -f "$ROOT/$PROBE"
  if [[ -n "$hit" ]]; then
    echo "PASS at-003: real untracked file still detected"
    return 0
  fi
  echo "FAIL at-003: real untracked file not detected"
  return 1
}

run_one() {
  case "$1" in
    at-001) case_at_001 ;;
    at-002) case_at_002 ;;
    at-003) case_at_003 ;;
    *) echo "unknown case: $1" >&2; return 2 ;;
  esac
}

if [[ $# -gt 0 ]]; then
  run_one "$1"
  exit $?
fi

rc=0
for c in at-001 at-002 at-003; do
  run_one "$c" || rc=1
done
exit "$rc"
