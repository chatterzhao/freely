#!/usr/bin/env python3
"""Function-level tests for Windows long-path-safe I/O (raw-20261209T080853Z).

RED on baseline: no util/longpath_io module and no CP-008 gate rule.
GREEN: prefix logic, deep real-path I/O, and targeted gate detection work.
"""
import importlib.util
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[6]
UTIL = ROOT / "docs/system/workspace/scripts/util/longpath_io.py"
GATE = ROOT / "docs/system/workspace/scripts/quality/cross-platform-gate.py"


def _load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    assert spec and spec.loader
    sys.modules[name] = mod  # dataclasses resolves types via sys.modules
    spec.loader.exec_module(mod)
    return mod


class TestLongPathIO(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.io = _load(UTIL, "longpath_io_under_test")
        cls.gate = _load(GATE, "cross_platform_gate_under_test")

    def test_windows_prefix_on_long_path(self):
        p = "C:\\repo\\" + ("segment\\" * 40) + "deep.md"
        with mock.patch.object(self.io.os, "name", "nt"):
            self.assertTrue(self.io.to_long_path(p).startswith("\\\\?\\"))

    def test_posix_passthrough(self):
        p = "/repo/" + ("segment/" * 40) + "deep.md"
        self.assertEqual(self.io.to_long_path(p), p)

    def test_deep_real_path_io(self):
        with tempfile.TemporaryDirectory(prefix="freely-longpath-") as tmp:
            deep = Path(tmp)
            for i in range(12):
                deep = deep / ("segment_%02d_long_name" % i)
            deep.mkdir(parents=True, exist_ok=True)
            f = deep / ("file_" + "x" * 160 + ".md")
            self.io.write_text(f, "long-path-ok")
            self.assertTrue(self.io.exists(f))
            self.assertTrue(self.io.is_file(f))
            self.assertEqual(self.io.read_text(f), "long-path-ok")

    def test_cp008_rule_detects_direct_io(self):
        rel = "docs/system/workspace/scripts/quality/docs-migrate.py"
        hits = self.gate.check_longpath_io(["text = p.read_text(encoding='utf-8')\n"], rel)
        self.assertEqual(len(hits), 1)
        self.assertEqual(self.gate.check_longpath_io(["text = safe_io.read_text(p)\n"], rel), [])


if __name__ == "__main__":
    unittest.main()
