#!/usr/bin/env python3
"""Regression tests for raw-20261210T111642Z: `freely task-scan` must be dispatched.

RED baseline: runtime/freely advertises task-scan in usage but has no dispatch
case, so invoking it returns `unknown command: task-scan`.
GREEN: task-scan delegates to cmd_task_source_scan and emits scan JSON.
"""
from __future__ import annotations

import json
import os
import subprocess
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[6]
assert (ROOT / "AGENTS.md").is_file(), f"unexpected repo root: {ROOT}"
RUNTIME = ROOT / "docs" / "system" / "workspace" / "scripts" / "runtime" / "freely"
CLI = ROOT / "bin" / "freely"


class TaskScanDispatchTest(unittest.TestCase):
    def test_usage_and_dispatch_are_consistent(self):
        src = RUNTIME.read_text(encoding="utf-8")
        self.assertIn("freely task-scan", src, "usage must advertise task-scan")
        self.assertIn(
            "task-scan)",
            src,
            "runtime dispatch must register a task-scan command",
        )

    def test_task_source_scan_preserved(self):
        src = RUNTIME.read_text(encoding="utf-8")
        self.assertIn("task-source-scan) cmd_task_source_scan", src)
        self.assertIn("cmd_task_source_scan()", src)

    def test_task_scan_cli_runs_without_unknown_command(self):
        env = dict(os.environ)
        # Avoid contacting platforms for the dispatch assertion; JSON scan is
        # still exercised, but with a bounded timeout.
        proc = subprocess.run(
            ["bash", str(CLI), "task-scan", "--json", "--project", str(ROOT)],
            cwd=str(ROOT),
            env=env,
            capture_output=True,
            text=True,
            timeout=60,
        )
        combined = proc.stdout + proc.stderr
        self.assertNotIn(
            "unknown command: task-scan",
            combined,
            "task-scan must not fall through to the unknown-command branch",
        )
        self.assertEqual(proc.returncode, 0, combined)
        payload = None
        decoder = json.JSONDecoder()
        start = proc.stdout.find("{")
        if start >= 0:
            try:
                payload, _ = decoder.raw_decode(proc.stdout[start:])
            except json.JSONDecodeError:
                payload = None
        self.assertIsNotNone(payload, "task-scan should emit a JSON object in --json mode")
        self.assertIn("summary", payload)


if __name__ == "__main__":
    unittest.main(verbosity=2)
