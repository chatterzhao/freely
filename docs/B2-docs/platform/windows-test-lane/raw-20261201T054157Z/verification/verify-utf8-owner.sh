#!/usr/bin/env bash
# AT-003: UTF-8 must have exactly one owner (runtime/utf8-env.sh).
set -uo pipefail
ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/../../../../../../" && pwd -P)"
fail=0

first_line() { grep -n "$2" "$1" 2>/dev/null | head -1 | cut -d: -f1; }

for entry in "bin/test-all" "docs/system/workspace/scripts/tests/run-utf8-regression.sh"; do
  file="$ROOT_DIR/$entry"
  src_line=$(first_line "$file" "utf8-env.sh")
  py_line=$(first_line "$file" "python3")
  if [[ -z "$src_line" ]]; then
    echo "FAIL  $entry: does not source utf8-env.sh"
    fail=1
  elif [[ -n "$py_line" && "$src_line" -gt "$py_line" ]]; then
    echo "FAIL  $entry: sources utf8-env.sh (line $src_line) after first python3 (line $py_line)"
    fail=1
  else
    echo "ok    $entry sources utf8-env.sh before first python3 (line $src_line vs ${py_line:-none})"
  fi
done

second=$(grep -rn '^export PYTHONUTF8\|^export PYTHONIOENCODING' "$ROOT_DIR/docs/system/workspace/scripts/tests" 2>/dev/null | grep -v 'run-utf8-regression.sh')
if [[ -n "$second" ]]; then
  echo "FAIL  hand-written UTF-8 exports remain in tests/:"
  printf '%s\n' "$second"
  fail=1
else
  echo "ok    no second PYTHONUTF8/PYTHONIOENCODING export in tests/"
fi

exit "$fail"
