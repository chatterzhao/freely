#!/usr/bin/env bash
# Lint for stale artifacts (raw-20261104T080040Z): no new .bak/.old files;
# .githooks/ must contain wrappers only; DEPRECATED markers are reported.
set -euo pipefail
ROOT="$(git rev-parse --show-toplevel)"
cd "$ROOT"
stale=$(git ls-files '*.bak.py' '*.bak.sh' '*.old.py' '*.old.sh')
if [[ -n "$stale" ]]; then
  echo "[stale-artifacts] FAIL: versioned .bak/.old files:" >&2
  echo "$stale" >&2
  exit 1
fi
githook_copies=$(find .githooks -maxdepth 1 -name '*.sh' -type f 2>/dev/null || true)
if [[ -n "$githook_copies" ]]; then
  echo "[stale-artifacts] FAIL: .githooks/ contains .sh copies:" >&2
  echo "$githook_copies" >&2
  exit 1
fi
deprecated=$(grep -rl "DEPRECATED" --include='*.py' --include='*.sh' docs/ bin/ 2>/dev/null | wc -l | tr -d ' ')
echo "[stale-artifacts] OK: no .bak/.old, no .githooks .sh copies; DEPRECATED files=$deprecated"
