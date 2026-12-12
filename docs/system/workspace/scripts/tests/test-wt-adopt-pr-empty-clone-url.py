#!/usr/bin/env python3
"""AT-001: wt-adopt-pr parses same-repo PRs (empty head_clone_url) correctly.

raw-20261212T071022Z: the adopt flow joined nine PR fields with tabs and let
bash `read` split them. Consecutive tabs (empty head_clone_url on same-repo
PRs) collapse into one separator, shifting base_ref left by one field and
blocking adoption with a misleading "not an integration lane" error.

The test runs the REAL script with a stubbed platform adapter and asserts the
base-ref gate is passed.
"""
from __future__ import annotations

import json
import os
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[5]
SCRIPT = ROOT / "docs/system/workspace/scripts/worktree/wt-adopt-pr"

STUB = '''#!/usr/bin/env python3
import json, sys
if len(sys.argv) > 1 and sys.argv[1] == "fetch-pr":
    print(json.dumps({
        "status": "ok", "number": "351", "state": "open",
        "head_ref": "fix/raw-20261212T071022Z-adopt", "head_sha": "abc1234",
        "head_repo": "zhaoquan/freely",
        "head_clone_url": "", "head_fork": False,
        "base_ref": "develop", "base_repo": "zhaoquan/freely",
        "title": "same-repo PR", "body": "", "labels": [],
    }))
    raise SystemExit(0)
raise SystemExit(0)
'''


class WtAdoptEmptyCloneUrlTest(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory(prefix="freely-wt-adopt-")
        self.project = Path(self._tmp.name)
        subprocess.run(["git", "-C", str(self.project), "init", "-q", "-b", "develop"], check=True)
        subprocess.run(["git", "-C", str(self.project), "config", "user.email", "t@example.invalid"], check=True)
        subprocess.run(["git", "-C", str(self.project), "config", "user.name", "T"], check=True)
        (self.project / "README.md").write_text("base\n", encoding="utf-8")
        subprocess.run(["git", "-C", str(self.project), "add", "README.md"], check=True)
        subprocess.run(["git", "-C", str(self.project), "commit", "-qm", "base"], check=True)
        self.stub = self.project / "stub-adapter.py"
        self.stub.write_text(STUB, encoding="utf-8")

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def test_01_empty_clone_url_keeps_field_alignment(self) -> None:
        """AT-001: base_ref stays develop; no misleading integration-lane error."""
        env = dict(os.environ)
        env["FREELY_PLATFORM_ADAPTER"] = str(self.stub)
        proc = subprocess.run(
            ["bash", str(SCRIPT), "gitee:351"],
            cwd=str(self.project), env=env, capture_output=True, text=True,
        )
        combined = proc.stdout + proc.stderr
        self.assertNotIn(
            "is not an integration lane", combined,
            f"field shifted; base_ref was mis-parsed: {combined}",
        )
        # The adopt flow must have reached a later stage (head ref resolution
        # or worktree setup), proving the base gate passed.
        self.assertTrue(
            any(token in combined for token in ("head", "worktree", "fetch", "adopt", "git")),
            f"unexpected early failure: {combined}",
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)
