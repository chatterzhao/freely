#!/usr/bin/env python3
"""Regression: closeout gate must accept committed B1 + closed platform replicas.

raw-20261208T113006Z: strict gate demanded a develop merge or open PR, while
pr-create demanded the platform replicas be closed -> mutual deadlock.
"""
import importlib.util
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[5]
MOD = ROOT / "docs/system/workspace/scripts/lifecycle/raw_closeout_gate.py"
spec = importlib.util.spec_from_file_location("raw_closeout_gate", MOD)
gate = importlib.util.module_from_spec(spec)
spec.loader.exec_module(gate)

KEY = "20261208T113006Z"


def _git(cwd, *args):
    return subprocess.run(["git", "-c", "user.email=t@t", "-c", "user.name=t", *args],
                          cwd=cwd, capture_output=True, text=True)


class CloseoutDeadlockTests(unittest.TestCase):
    def setUp(self):
        self._orig_verify = gate._replicas_closed_on_platform
        gate._replicas_closed_on_platform = lambda *a, **k: False
        self._orig_pr = gate._open_pr_to_develop
        gate._open_pr_to_develop = lambda *a, **k: False
        self.td = tempfile.TemporaryDirectory(prefix="freely-deadlock-")
        self.root = Path(self.td.name)
        _git(self.root, "init", "-q")
        _git(self.root, "checkout", "-q", "-b", "fix/raw-" + KEY)
        self.d = self.root / "docs" / "B1-docs" / ("raw-" + KEY)
        self.d.mkdir(parents=True)
        (self.d / "brainstorms.md").write_text(
            "## 0. 设计意图审计\n\nDecision: 继续\n\n证据: https://github.com/x/y/issues/1\n"
        )
        (self.d / "candidates.md").write_text("---\ncandidate_id: C-" + KEY + "-A\n---\n")
        canon = self.root / ("docs/B2-docs/x/issues/I-" + KEY + "-A.md")
        canon.parent.mkdir(parents=True, exist_ok=True)
        canon.write_text("---\nissue_id: I-" + KEY + "-A\n---\n# owner\n")

    def tearDown(self):
        gate._replicas_closed_on_platform = self._orig_verify
        gate._open_pr_to_develop = self._orig_pr
        self.td.cleanup()

    def _write_issue(self, platform_state, platform_ids):
        ids = ("""platform_ids:
  github:
    issue_id: '5044'
    url: https://github.com/x/y/issues/5044
    synced_at: '2026-12-08T11:30:00Z'""" if platform_ids else "platform_ids: {}")
        body = "\n".join([
            "schema_version: '1'", "local_id: raw-" + KEY, "kind: raw",
            "phase_state: absorbed", "absorbed_into: I-" + KEY + "-A",
            ids, "primary_platform: github",
            "canonical_issue_path: docs/B2-docs/x/issues/I-" + KEY + "-A.md",
            "last_synced_comment_at: {}", "hash: ''",
            "created_at: '2026-12-08T11:30:00Z'",
            "updated_at: '2026-12-08T11:30:00Z'",
            "intake_id: ''", "author: platform", "channel: gitee",
            "session_refs: []", "platform_state: " + platform_state,
            "promoted_children: []", "source_candidate: ''",
            "completed_at: '2026-12-08T11:35:00Z'", "closeout_note: ''", "severity: P1",
        ])
        (self.d / "issue.md").write_text("---\n" + body + "\n---\n\n# title\n")

    def _commit(self):
        _git(self.root, "add", "docs")
        _git(self.root, "commit", "-qm", "governance")

    def test_committed_with_closed_replicas_passes(self):
        """Committed B1 + platform replicas declared closed is a legal terminal state."""
        self._write_issue("closed", True)
        self._commit()
        gate.assert_legal_raw_close(KEY, self.root, require_committed=True)

    def test_committed_with_open_replicas_still_blocks(self):
        """Open platform replicas must not be treated as a legal terminal state."""
        self._write_issue("open", True)
        self._commit()
        with self.assertRaises(Exception):
            gate.assert_legal_raw_close(KEY, self.root, require_committed=True)

    def test_unknown_replica_state_still_blocks(self):
        """Unreadable/unknown replica state is debt, never a confirmed absence."""
        self._write_issue("open", False)
        self._commit()
        with self.assertRaises(Exception):
            gate.assert_legal_raw_close(KEY, self.root, require_committed=True)

    def test_platform_verified_closed_passes(self):
        """Live platform verification (no OPEN replica, all readable) is legal."""
        self._write_issue("open", True)
        self._commit()
        gate._replicas_closed_on_platform = lambda *a, **k: True
        gate.assert_legal_raw_close(KEY, self.root, require_committed=True)

    def test_batch_skips_already_closed_raw(self):
        """batch must skip close for absorbed raw whose replicas are already closed."""
        src = (ROOT / "bin/issue-sync.d/cmd-batch.sh").read_text(encoding="utf-8")
        self.assertIn("_no_open_replicas", src)
        # raw branch must consult platform_state before calling cmd_close
        raw_start = src.index("case \"$kind\" in")
        raw_end = src.index("linked)", raw_start)
        raw_branch = src[raw_start:raw_end]
        self.assertIn("platform_state", raw_branch)
        self.assertIn("_no_open_replicas", raw_branch)


if __name__ == "__main__":
    unittest.main()
