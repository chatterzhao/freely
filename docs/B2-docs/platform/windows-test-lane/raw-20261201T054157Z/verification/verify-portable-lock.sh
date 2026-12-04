#!/usr/bin/env bash
# AT-004: portable file locking — fcntl on POSIX, msvcrt on Windows, fail-closed otherwise.
set -uo pipefail
ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/../../../../../../" && pwd -P)"
cd "$ROOT_DIR" || exit 9
source docs/system/workspace/scripts/runtime/utf8-env.sh

python3 - "$ROOT_DIR" <<'PY'
import builtins
import importlib.util
import os
import sys

root = sys.argv[1]
runtime = os.path.join(root, "docs/system/workspace/scripts/runtime")
sys.path.insert(0, runtime)
import freely_lock  # noqa: E402
import freely_db_manager as dbm  # noqa: E402

fail = 0
if os.name == "nt":
    ok = freely_lock.fcntl is None and freely_lock.msvcrt is not None
    print(("ok    " if ok else "FAIL  ") + "Windows backend: fcntl absent, msvcrt present")
    fail |= 0 if ok else 1
src = open(os.path.join(runtime, "freely_db_manager.py"), encoding="utf-8").read()
ok = "fcntl.flock" in src
print(("ok    " if ok else "FAIL  ") + "fcntl.flock text anchor retained in freely_db_manager.py")
fail |= 0 if ok else 1

real_import = builtins.__import__


def blocked_import(name, *args, **kwargs):
    if name in ("fcntl", "msvcrt"):
        raise ImportError(name)
    return real_import(name, *args, **kwargs)


builtins.__import__ = blocked_import
try:
    spec = importlib.util.spec_from_file_location("fl_nolock", os.path.join(runtime, "freely_lock.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
finally:
    builtins.__import__ = real_import

import tempfile

try:
    with tempfile.TemporaryFile() as handle:
        mod.acquire(handle)
except RuntimeError as exc:
    ok = "no file-lock backend" in str(exc)
    print(("ok    " if ok else "FAIL  ") + "both backends missing -> RuntimeError (fail-closed)")
    fail |= 0 if ok else 1
else:
    print("FAIL  both backends missing -> no error (silent lock-free)")
    fail = 1

freely_src = open(os.path.join(runtime, "freely"), encoding="utf-8").read()
ok = freely_src.count("import freely_lock") == 2 and freely_src.count("freely_lock.acquire") == 2
print(("ok    " if ok else "FAIL  ") + "runtime/freely embedded locks delegate to freely_lock (2 sites)")
fail |= 0 if ok else 1
raise SystemExit(fail)
PY
