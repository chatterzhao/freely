#!/usr/bin/env python3
"""Regression: workcell state must be written atomically with provenance.

raw-20261104T080132Z: write_workcell_state used bare `cat >`, leaving half
written env files on crash and giving readers no way to detect corruption.
"""
import os
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[5]
HELPER = ROOT / "docs/system/workspace/scripts/runtime/atomic-env.sh"
FREELY = ROOT / "docs/system/workspace/scripts/runtime/freely"


def _bash(script: str) -> subprocess.CompletedProcess:
    return subprocess.run(["bash", "-c", script], capture_output=True,
                          text=True, env=dict(os.environ))


class WorkcellStateAtomicTests(unittest.TestCase):
    def test_atomic_write_fields(self):
        self.assertTrue(HELPER.is_file(), "atomic-env.sh truth script must exist")
        with tempfile.TemporaryDirectory(prefix="freely-env-") as td:
            path = Path(td) / "state.env"
            r = _bash(f'source "{HELPER}"; atomic_write_env "{path}" \'LAST_AI_STATE="down"\'')
            self.assertEqual(r.returncode, 0, r.stderr)
            text = path.read_text(encoding="utf-8")
            self.assertIn('SCHEMA_VERSION="1"', text)
            self.assertIn('WRITER_PID="', text)
            self.assertIn('UPDATED_AT="', text)
            self.assertIn('LAST_AI_STATE="down"', text)
            self.assertEqual(list(Path(td).glob("state.env.tmp.*")), [],
                             "no temp file may survive a successful write")

    def test_corrupt_detection(self):
        self.assertTrue(HELPER.is_file(), "atomic-env.sh truth script must exist")
        with tempfile.TemporaryDirectory(prefix="freely-env-") as td:
            path = Path(td) / "state.env"
            path.write_text('SCHEMA_VERSION="9"\nLAST_AI_STATE="down"\n', encoding="utf-8")
            r = _bash(f'source "{HELPER}"; env_state_status "{path}"')
            self.assertEqual(r.stdout.strip(), "corrupt")
            path.write_text('SCHEMA_VERSION="1"\nLAST_AI_STATE="down"\n', encoding="utf-8")
            r = _bash(f'source "{HELPER}"; env_state_status "{path}"')
            self.assertEqual(r.stdout.strip(), "ok")

    def test_workcell_writer_uses_atomic_helper(self):
        text = FREELY.read_text(encoding="utf-8")
        start = text.index("write_workcell_state()")
        end = text.find("\n}", start)
        body = text[start:end if end > start else start + 2000]
        self.assertIn("atomic_write_env", body,
                      "write_workcell_state must use the atomic env helper")
        self.assertNotIn('cat >"$state_file"', body,
                         "no bare redirect write in workcell state")


if __name__ == "__main__":
    unittest.main(verbosity=2)
