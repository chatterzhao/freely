#!/usr/bin/env bash
# RED/GREEN for raw-20261210T135902Z: scaffold --output writes clean frontmatter.
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../../../../../.." && pwd -P)"
OUT="$(mktemp)"
trap 'rm -f "$OUT"' EXIT
cd "$ROOT"
./bin/freely meta scaffold linked --key 20261210T135902Z \
  --issue I-20261210T135902Z-A --title T --milestone M \
  --pre-tests-path P --verification-dir V --output "$OUT" >/dev/null 2>&1
head -1 "$OUT" | grep -q '^---$' && echo OK_OUTPUT_FRONTMATTER
grep -q '^issue_id: I-20261210T135902Z-A$' "$OUT" && echo OK_STDOUT_CLEAN
