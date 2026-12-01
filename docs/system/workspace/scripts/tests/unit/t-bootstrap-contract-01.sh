#!/usr/bin/env bash
# Bootstrap contract (raw-20261130T073134Z): the Bash/Python boundary must
# accept POSIX and drive-letter absolute paths, keep package output inside
# $HOME/versions, and turn a Windows symlink denial into actionable guidance.
set -uo pipefail
source "$(dirname "${BASH_SOURCE[0]}")/harness.sh"
ut_load_runtime
ut_require_function abs_path_or_fail

CONTRACT="$UT_PROJECT_ROOT/docs/system/workspace/scripts/runtime/bootstrap_contract.py"

# Bash side: both absolute representations pass the runtime guard.
abs_path_or_fail "D:/code/proj" >/dev/null 2>&1
assert_rc 0 "$?" "abs_path_or_fail accepts drive-letter absolute path"
abs_path_or_fail "/d/code/proj" >/dev/null 2>&1
assert_rc 0 "$?" "abs_path_or_fail accepts MSYS absolute path"
( abs_path_or_fail "relative/path" ) >/dev/null 2>&1
assert_rc 1 "$?" "abs_path_or_fail still refuses relative path"

# Python side: the shared contract module.
sandbox="$(ut_sandbox)"
home="$sandbox/home"

py_is_supported="$(python3 - "$CONTRACT" <<'PY'
import importlib.util, sys
spec = importlib.util.spec_from_file_location("bootstrap_contract", sys.argv[1])
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)
print(mod.is_supported_absolute_path("D:/x"), mod.is_supported_absolute_path("/d/x"),
      mod.is_supported_absolute_path("rel/x"))
PY
)"
assert_eq "True True False" "$py_is_supported" "is_supported_absolute_path accepts both absolute forms"

python3 "$CONTRACT" check-output "$home/versions/20261201T0000Z-nightly" --home "$home" >/dev/null 2>&1
assert_rc 0 "$?" "check-output allows a version dir under home/versions"
python3 "$CONTRACT" check-output "$sandbox/outside" --home "$home" >/dev/null 2>&1
assert_rc 1 "$?" "check-output refuses a dir outside home/versions"

py_canonical="$(python3 - "$CONTRACT" <<'PY'
import importlib.util, os, sys
spec = importlib.util.spec_from_file_location("bootstrap_contract", sys.argv[1])
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)
value = "/d/code/proj"
out = mod.canonical_path(value).as_posix()
print("mapped" if os.name == "nt" and out.lower().startswith("d:/") else
      "passthrough" if os.name != "nt" and out == value else "unexpected:" + out)
PY
)"
assert_ne "unexpected" "${py_canonical%%:*}" "canonical_path keeps one representation per platform"

py_guidance="$(python3 - "$CONTRACT" <<'PY'
import importlib.util, sys
spec = importlib.util.spec_from_file_location("bootstrap_contract", sys.argv[1])
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)
print(mod.symlink_failure_guidance(OSError("WinError 1314: privilege not held")))
PY
)"
assert_contains "$py_guidance" "symlink" "symlink denial reports a symlink failure"
case "$(uname -s)" in
  MINGW*|MSYS*|CYGWIN*)
    assert_contains "$py_guidance" "Developer Mode" "Windows symlink denial names Developer Mode" ;;
esac

ut_report
