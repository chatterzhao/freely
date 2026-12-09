#!/usr/bin/env python3
"""Regression: raw platform close requires committed B1 terminal record."""
import importlib.util
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[5]
MOD = ROOT / "docs/system/workspace/scripts/lifecycle/raw_closeout_gate.py"
spec = importlib.util.spec_from_file_location("raw_closeout_gate", MOD) if MOD.is_file() else None
gate = importlib.util.module_from_spec(spec) if spec else None
if spec:
    spec.loader.exec_module(gate)

KEY = "20261208T074051Z"


def _git(cwd, *args):
    return subprocess.run(["git", "-c", "user.email=t@t", "-c", "user.name=t", *args],
                          cwd=cwd, capture_output=True, text=True)


class CloseoutGateTests(unittest.TestCase):
    def setUp(self):
        self.td = tempfile.TemporaryDirectory(prefix="freely-closeout-")
        self.root = Path(self.td.name)
        _git(self.root, "init", "-q")
        _git(self.root, "checkout", "-q", "-b", "fix/raw-" + KEY)
        d = self.root / "docs" / "B1-docs" / ("raw-" + KEY)
        d.mkdir(parents=True)
        (d / "issue.md").write_text(
            "---\nschema_version: '1'\nlocal_id: raw-" + KEY +
            "\nkind: raw\nphase_state: absorbed\nabsorbed_into: I-" + KEY +
            "-A\ncanonical_issue_path: docs/B2-docs/x/issues/I-" + KEY + "-A.md\n---\n\n# title\n"
        )
        (d / "brainstorms.md").write_text(
            "## 0. 设计意图审计\n\nDecision: 继续\n\n证据: https://github.com/x/y/issues/1\n"
        )
        (d / "candidates.md").write_text("---\ncandidate_id: C-" + KEY + "-A\n---\n")
        _git(self.root, "add", "docs")

    def tearDown(self):
        self.td.cleanup()

    def test_uncommitted_artifacts_block(self):
        # artifacts staged but not committed -> must fail closed
        if gate is None:
            self.skipTest("gate module not implemented")
        with self.assertRaises(Exception):
            gate.assert_legal_raw_close(KEY, self.root, require_committed=True)

    def test_committed_no_pr_and_not_develop_blocks(self):
        if gate is None:
            self.skipTest("gate module not implemented")
        _git(self.root, "commit", "-qm", "governance")
        with self.assertRaises(Exception):
            gate.assert_legal_raw_close(KEY, self.root, require_committed=True)

    def test_missing_brainstorms_blocks(self):
        if gate is None:
            self.skipTest("gate module not implemented")
        (self.root / ("docs/B1-docs/raw-" + KEY) / "brainstorms.md").unlink()
        _git(self.root, "add", "-A"); _git(self.root, "commit", "-qm", "governance")
        with self.assertRaises(Exception):
            gate.assert_legal_raw_close(KEY, self.root, require_committed=False)

    def test_dropped_needs_closeout_note(self):
        if gate is None:
            self.skipTest("gate module not implemented")
        p = self.root / ("docs/B1-docs/raw-" + KEY) / "issue.md"
        s = p.read_text().replace("phase_state: absorbed", "phase_state: dropped")
        s = s.replace("absorbed_into: I-" + KEY + "-A\n", "")
        s = s.replace("canonical_issue_path: docs/B2-docs/x/issues/I-" + KEY + "-A.md\n", "")
        p.write_text(s)
        _git(self.root, "add", "-A"); _git(self.root, "commit", "-qm", "governance")
        with self.assertRaises(Exception):
            gate.assert_legal_raw_close(KEY, self.root, require_committed=False)

    def test_error_message_has_reason_and_skill_pointer(self):
        if gate is None:
            self.skipTest("gate module not implemented")
        try:
            gate.assert_legal_raw_close(KEY, self.root, require_committed=False)
        except Exception as exc:
            msg = str(exc)
            self.assertIn("关闭拒绝", msg)
            self.assertIn("freely-doc-B1_IBM-execution", msg)
            self.assertIn("修复路径", msg)


if __name__ == "__main__": unittest.main()
