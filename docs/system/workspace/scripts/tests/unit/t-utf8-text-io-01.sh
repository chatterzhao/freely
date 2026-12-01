#!/usr/bin/env bash
# UTF-8 contract: read_text/write_text/dump_json/run_text/display_text must not
# depend on the host code page. Runs under PYTHONUTF8=0 + PYTHONIOENCODING=gbk
# so a regression back to locale defaults fails here, not in the field.
set -uo pipefail
source "$(dirname "${BASH_SOURCE[0]}")/harness.sh"

helper="$UT_PROJECT_ROOT/docs/system/workspace/scripts/runtime/utf8_text_io.py"
sandbox="$(ut_sandbox)"
log="$sandbox/out.log"

PYTHONUTF8=0 PYTHONIOENCODING=gbk python3 - "$helper" >"$log" 2>&1 <<'PY'
import importlib.util, os, pathlib, sys, tempfile

helper = pathlib.Path(sys.argv[1])
spec = importlib.util.spec_from_file_location("utf8_text_io", helper)
utf8 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(utf8)

fails = []
def check(label, fn):
    try:
        fn()
        print("ok:", label)
    except Exception as exc:  # noqa: BLE001 - report every contract break
        fails.append(label)
        print("FAIL:", label, "->", type(exc).__name__, exc)

tmp = pathlib.Path(tempfile.mkdtemp())

def write_normalizes():
    path = tmp / "crlf.txt"
    utf8.write_text(path, "a\r\nb\r")
    assert path.read_bytes() == b"a\nb\n", path.read_bytes()

def read_strips_bom():
    path = tmp / "bom.txt"
    path.write_bytes(b"\xef\xbb\xbf" + "\u4e2d\u6587".encode("utf-8"))
    assert utf8.read_text(path) == "\u4e2d\u6587"

def read_strict_bad_bytes():
    path = tmp / "bad.txt"
    path.write_bytes(b"a\xff")
    try:
        utf8.read_text(path)
    except UnicodeDecodeError:
        return
    raise AssertionError("bad bytes were accepted")

def dump_json_keeps_unicode():
    text = utf8.dump_json({"k": "\u4e2d\u6587\U0001f600"})
    assert "\u4e2d\u6587" in text, text
    assert "\U0001f600" in text, text

def display_replaces_bad_bytes():
    assert utf8.display_text(b"a\xff") == "a\ufffd"

def run_text_decodes_utf8():
    env = os.environ.copy()
    env["PYTHONUTF8"] = "0"
    env["PYTHONIOENCODING"] = "gbk"
    child = [sys.executable, "-c",
             "import sys;sys.stdout.buffer.write('\u4e2d\u6587'.encode('utf-8'))"]
    result = utf8.run_text(child, env=env)
    assert result.returncode == 0, result.returncode
    assert result.stdout == "\u4e2d\u6587", result.stdout

for name, fn in [
    ("write_text normalizes newlines, no BOM", write_normalizes),
    ("read_text strips one BOM", read_strips_bom),
    ("read_text rejects undecodable bytes", read_strict_bad_bytes),
    ("dump_json keeps non-ASCII literal", dump_json_keeps_unicode),
    ("display_text degrades to U+FFFD", display_replaces_bad_bytes),
    ("run_text decodes hostile-env child UTF-8", run_text_decodes_utf8),
]:
    check(name, fn)

print("SUMMARY: %d ok, %d failed" % (6 - len(fails), len(fails)))
sys.exit(1 if fails else 0)
PY
rc=$?
cat "$log"
assert_rc 0 "$rc" "utf8_text_io contract holds under PYTHONUTF8=0 + gbk stdio"
assert_eq "" "$(grep '^FAIL:' "$log" || true)" "no failing contract check"
ut_report
