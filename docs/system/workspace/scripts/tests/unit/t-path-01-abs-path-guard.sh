#!/usr/bin/env bash
# Path contract: Git Bash and native Windows both hand absolute paths to the
# runtime, so drive-letter paths must be accepted alongside POSIX ones.
set -uo pipefail
source "$(dirname "${BASH_SOURCE[0]}")/harness.sh"
ut_load_runtime
ut_require_function abs_path_or_fail

out="$( ( abs_path_or_fail /tmp/freely-unit-probe ) 2>/dev/null )"
assert_rc 0 "$?" "POSIX absolute path is accepted"
assert_eq "/tmp/freely-unit-probe" "$out" "POSIX path echoed unchanged"

out="$( ( abs_path_or_fail 'D:/code/my-freely/freely' ) 2>/dev/null )"
assert_rc 0 "$?" "drive-letter path is accepted"
assert_eq "D:/code/my-freely/freely" "$out" "drive-letter path echoed unchanged"

out="$( ( abs_path_or_fail 'D:\code\my-freely\freely' ) 2>/dev/null )"
assert_rc 0 "$?" "drive-letter path with backslashes is accepted"

( abs_path_or_fail relative/path ) >/dev/null 2>&1
assert_rc 1 "$?" "relative path is refused"

( abs_path_or_fail "" ) >/dev/null 2>&1
assert_rc 1 "$?" "empty path is refused"
ut_report
