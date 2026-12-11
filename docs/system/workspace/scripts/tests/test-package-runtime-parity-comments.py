#!/usr/bin/env python3
"""Behavioral contract: comments are not runtime references (raw-20261211T072052Z).

RED: old checker flagged a doc-only file mentioned only in a `#` comment in
bin/, aborting packaging after every successful merge. GREEN: comment-only
mentions are ignored, while genuine non-comment references are still detected.
"""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[5]
CHECKER = ROOT / "docs/system/workspace/scripts/quality/package-runtime-file-parity.py"


class ParityCommentTests(unittest.TestCase):
    def make_project(self, tmp):
        root = Path(tmp)
        ws = root / "docs/system/workspace"
        ws.mkdir(parents=True)
        (ws / "package-allowlist.txt").write_text(
            "docs/system/workspace/package-allowlist.txt\n", encoding="utf-8")
        (ws / "commands.md").write_text("# doc only\n", encoding="utf-8")
        (ws / "runtime-needed.txt").write_text("data\n", encoding="utf-8")
        (root / "bin").mkdir()
        (root / "bin/freely").write_text(
            "#!/usr/bin/env bash\n"
            "# public flags contract: docs/system/workspace/commands.md\n"
            "cat docs/system/workspace/runtime-needed.txt\n",
            encoding="utf-8")
        return root

    def run_checker(self, root):
        p = subprocess.run(
            [sys.executable, str(CHECKER), "--project", str(root), "--json"],
            capture_output=True, text=True)
        return p.returncode, json.loads(p.stdout or "{}")

    def test_comment_only_doc_file_not_flagged(self):
        with tempfile.TemporaryDirectory() as tmp:
            rc, out = self.run_checker(self.make_project(tmp))
            self.assertEqual(rc, 1, out)
            self.assertIn("docs/system/workspace/runtime-needed.txt", out["undeclared"])
            self.assertNotIn("docs/system/workspace/commands.md", out["undeclared"],
                             "a doc-only file mentioned only in a # comment must not be undeclared")

    def test_doc_only_file_not_in_referenced(self):
        with tempfile.TemporaryDirectory() as tmp:
            _, out = self.run_checker(self.make_project(tmp))
            self.assertNotIn("docs/system/workspace/commands.md", out["referenced"])


if __name__ == "__main__":
    unittest.main()
