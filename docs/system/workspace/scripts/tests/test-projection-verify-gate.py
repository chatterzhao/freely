#!/usr/bin/env python3
"""Regression: projection record --sync heals copies; verify gates block drift."""
import json
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[5]
VERIFY = ROOT / "docs/system/workspace/scripts/quality/projection_verify.py"
PRE_COMMIT = ROOT / "docs/system/workspace/hooks/pre-commit.sh"
PR_MERGE = ROOT / "docs/system/workspace/scripts/worktree/pr-merge-guarded"


class ProjectionGateTests(unittest.TestCase):
    def test_record_sync_heals_copy(self):
        with tempfile.TemporaryDirectory(prefix="freely-proj-sync-") as td:
            root = Path(td)
            truth_dir = root / "docs/system/workspace/hooks"
            truth_dir.mkdir(parents=True)
            truth = truth_dir / "pre-commit.sh"
            truth.write_text("#!/usr/bin/env bash\necho truth\n")
            copy = root / ".githooks/pre-commit"
            copy.parent.mkdir(parents=True)
            copy.write_text("#!/usr/bin/env bash\necho old\n")
            lock = {
                "schema_version": 1, "entries": [{
                    "kind": "hooks", "source": "docs/system/workspace/hooks/pre-commit.sh",
                    "target": ".githooks/pre-commit", "mode": "copy",
                    "sha256": __import__("hashlib").sha256(truth.read_bytes()).hexdigest(),
                }],
            }
            (root / "projection.lock").write_text(json.dumps(lock), encoding="utf-8")
            bad = subprocess.run(["python3", str(VERIFY), "verify", "--project", str(root)],
                                 capture_output=True, text=True)
            self.assertEqual(bad.returncode, 1, bad.stderr)
            import importlib.util
            spec = importlib.util.spec_from_file_location("pv", VERIFY)
            pv = importlib.util.module_from_spec(spec); spec.loader.exec_module(pv)
            self.assertEqual(pv.sync_projections(root), 1)
            ok = subprocess.run(["python3", str(VERIFY), "verify", "--project", str(root)],
                                capture_output=True, text=True)
            self.assertEqual(ok.returncode, 0, ok.stderr)

    def test_pre_commit_and_pr_merge_call_verify(self):
        self.assertIn("projection_verify.py", PRE_COMMIT.read_text(encoding="utf-8"))
        self.assertIn("projection_verify.py", PR_MERGE.read_text(encoding="utf-8"))


if __name__ == "__main__": unittest.main()
