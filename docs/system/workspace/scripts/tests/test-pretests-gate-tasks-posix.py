#!/usr/bin/env python3
"""Contract tests for raw-20261201T050323Z: staged tasks path must be POSIX."""
import sys
import types
import unittest
from pathlib import Path as RealPath

ROOT = RealPath(__file__).resolve().parents[5]
GATE = ROOT / "docs/system/workspace/scripts/quality/pretests-gate"
text = GATE.read_text(encoding="utf-8").splitlines()
start = next(i for i, line in enumerate(text) if "<<'PY'" in line) + 1
end = next(i for i in range(start, len(text)) if text[i].strip() == "PY")
source = "\n".join(text[start:end])
sys.argv = [str(GATE), "", "", "0", "0", "", ""]
mod = types.ModuleType("pretests_gate_under_test")
mod.__file__ = str(GATE)
try:
    exec(compile(source, str(GATE), "exec"), mod.__dict__)
except SystemExit:
    pass  # module-level CLI exits; function definitions are already loaded


sys.argv = [str(RealPath(__file__))]


class WinPath:
    """Minimal WindowsPath stand-in: str() uses backslash, as_posix() uses slash."""

    def __init__(self, p):
        self.p = str(p).replace(chr(92), "/")

    def with_name(self, name):
        parent = self.p.rsplit("/", 1)[0] if "/" in self.p else ""
        return WinPath(f"{parent}/{name}" if parent else name)

    def as_posix(self):
        return self.p

    def __str__(self):
        return self.p.replace("/", chr(92))


class DeriveTasksPathTests(unittest.TestCase):
    def setUp(self):
        self._Path = mod.Path

    def tearDown(self):
        mod.Path = self._Path

    def test_AT001_derived_path_is_posix_on_windows(self):
        mod.Path = WinPath
        out = mod.derive_tasks_path("", "docs/B2-docs/x/verification/pre-tests.md")
        self.assertEqual(out, "docs/B2-docs/x/verification/tasks.md")
        self.assertNotIn(chr(92), out)

    def test_AT002_explicit_tasks_path_unchanged(self):
        mod.Path = WinPath
        out = mod.derive_tasks_path("- tasks_path: docs/B2-docs/x/verification/tasks.md\n",
                                    "docs/B2-docs/x/verification/pre-tests.md")
        self.assertEqual(out, "docs/B2-docs/x/verification/tasks.md")


if __name__ == "__main__":
    unittest.main(verbosity=2)
