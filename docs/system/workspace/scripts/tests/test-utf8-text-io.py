#!/usr/bin/env python3
"""RED/GREEN contract for the cross-platform UTF-8 text I/O boundary.

Machine data must be decoded strictly as UTF-8; only terminal display may
degrade with replacement characters. The helper is the single encoding truth:
files, JSON, subprocess and stdio must not depend on the host locale.
"""
from __future__ import annotations

import importlib.util
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[5]
RUNTIME = ROOT / "docs/system/workspace/scripts/runtime"
MODULE = RUNTIME / "utf8_text_io.py"
ENV_FRAGMENT = RUNTIME / "utf8-env.sh"
TEXT = "中文😀e\u0301"


def load():
    spec = importlib.util.spec_from_file_location("utf8_text_io", MODULE)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def hostile_env() -> dict:
    env = dict(os.environ)
    env["PYTHONUTF8"] = "0"
    env["PYTHONIOENCODING"] = ""
    env["LC_ALL"] = "C"
    env["LANG"] = "C"
    return env


def bashi() -> str:
    import shutil
    return shutil.which("bash") or "bash"


class Utf8TextIoTests(unittest.TestCase):
    def setUp(self):
        self.subject = load()
        self.dir = tempfile.TemporaryDirectory()

    def tearDown(self):
        self.dir.cleanup()

    def test_env_fragment_exports_utf8(self):
        self.assertTrue(ENV_FRAGMENT.is_file(), ENV_FRAGMENT)
        result = subprocess.run(
            [bashi(), "-c", 'source "$1"; printf "%s|%s" "$PYTHONUTF8" "$PYTHONIOENCODING"',
             "bash", str(ENV_FRAGMENT)],
            capture_output=True, text=True, encoding="utf-8", errors="replace",
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, "1|utf-8")

    def test_file_roundtrip_is_utf8_without_bom(self):
        target = Path(self.dir.name) / "note.md"
        self.subject.write_text(target, TEXT)
        raw = target.read_bytes()
        self.assertFalse(raw.startswith(b"\xef\xbb\xbf"))
        self.assertEqual(raw, TEXT.encode("utf-8"))
        self.assertEqual(self.subject.read_text(target), TEXT)

    def test_read_text_strips_only_boundary_bom(self):
        target = Path(self.dir.name) / "bom.txt"
        target.write_bytes(b"\xef\xbb\xbf" + TEXT.encode("utf-8"))
        self.assertEqual(self.subject.read_text(target), TEXT)

    def test_read_text_is_strict_on_invalid_bytes(self):
        target = Path(self.dir.name) / "broken.txt"
        target.write_bytes(b"\xff\xfeab")
        with self.assertRaises(UnicodeDecodeError):
            self.subject.read_text(target)

    def test_dump_json_keeps_unicode_and_roundtrips(self):
        rendered = self.subject.dump_json({"title": TEXT})
        self.assertIn(TEXT, rendered)
        self.assertEqual(json.loads(rendered), {"title": TEXT})

    def test_display_text_replaces_invalid_bytes(self):
        self.assertEqual(self.subject.display_text(b"ok\xff"), "ok\ufffd")
        self.assertEqual(self.subject.display_text(TEXT), TEXT)

    def test_run_text_decodes_utf8_under_hostile_locale(self):
        code = "import sys; sys.stdout.buffer.write(%r)" % (TEXT.encode("utf-8") + b"\n")
        result = self.subject.run_text([sys.executable, "-c", code], env=hostile_env())
        self.assertEqual(result.stdout, TEXT + "\n")

    def test_run_text_is_strict_on_invalid_bytes(self):
        code = "import sys; sys.stdout.buffer.write(b'\\xff\\n')"
        with self.assertRaises(UnicodeDecodeError):
            self.subject.run_text([sys.executable, "-c", code], env=hostile_env())

    def test_run_text_tolerates_result_doubles_without_args(self):
        class FakeResult:
            returncode = 0
            stdout = TEXT + "\n"
            stderr = ""

        original = self.subject.subprocess.run
        self.subject.subprocess.run = lambda *a, **k: FakeResult()
        try:
            result = self.subject.run_text(["git", "status"])
        finally:
            self.subject.subprocess.run = original
        self.assertEqual(result.stdout, TEXT + "\n")
        self.assertEqual(result.returncode, 0)

    def test_configure_stdio_makes_gbk_hostile_locale_print_unicode(self):
        script = (
            "import importlib.util, sys\n"
            "spec = importlib.util.spec_from_file_location('utf8_text_io', r'%s')\n"
            "m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)\n"
            "m.configure_stdio()\n"
            "print(sys.stdout.encoding.lower())\n"
            "print(%r)\n" % (str(MODULE), TEXT)
        )
        # Feed the script over stdin: non-ASCII argv cannot be decoded under a
        # C locale, so a `-c` source would test argv, not stdio, on POSIX.
        result = subprocess.run(
            [sys.executable, "-"],
            input=script,
            capture_output=True, text=True, encoding="utf-8", errors="strict",
            env=hostile_env(),
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        lines = result.stdout.splitlines()
        self.assertEqual(lines[0], "utf-8")
        self.assertEqual(lines[1], TEXT)


if __name__ == "__main__":
    unittest.main(verbosity=2)
