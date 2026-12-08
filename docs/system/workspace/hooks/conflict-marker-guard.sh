#!/usr/bin/env bash
# Fail-closed guard: residual merge conflict markers must never land on a
# protected branch. raw-20261208T145938Z.
#
# Usage: conflict-marker-guard.sh <file> [file...]
# Exit 1 if any given file contains a line-start conflict marker.
set -euo pipefail

found=0
for file in "$@"; do
  [[ -f "$file" ]] || continue
  # `<<<<<<< ` and `>>>>>>> ` are unambiguous conflict markers.
  # A bare `=======` is a valid markdown setext underline, so it is not
  # treated as a trigger on its own.
  if grep -nE '^(<<<<<<< |>>>>>>> )' "$file" >/dev/null 2>&1; then
    echo "[HOOK] BLOCKED: residual conflict marker in $file" >&2
    grep -nE '^(<<<<<<< |>>>>>>> )' "$file" >&2 || true
    found=1
  fi
done

[[ "$found" -eq 0 ]] || exit 1
exit 0
