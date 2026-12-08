#!/usr/bin/env python3
"""AT-001: wt-create must honour claim-doing's exit codes (raw-20261206T003924Z).

`platform-adapter.py claim-doing` contracts: 0 = acquired, 3 = already claimed,
1 = degraded (a platform was unreadable). Under `set -euo pipefail`,
`_claim_out="$(...)"` inherits the substitution's exit status, so rc=3 and rc=1
aborted the script before `if [[ $_claim_rc -eq 3 ]]` / the degraded `else`
could run. Both branches were dead code.

This test executes the REAL claim block extracted from
`docs/system/workspace/scripts/worktree/wt-create` in a throwaway bash process,
with a stub `python3` that returns the requested rc. It asserts process-level
behaviour (message block, exit code, whether the flow continued), which the
existing Python-only `test-wt-create-doing-claim.py` cannot see.

RED on develop baseline:
  rc=3 -> no message block at all, exit 3 (script dies at the assignment)
  rc=1 -> no message, exit 1, flow never continues
"""
from __future__ import annotations

import os
import subprocess
import tempfile
import unittest
from pathlib import Path

import windows_test_support as wbs  # raw-20261207T095011Z: never spawn the WSL shim

ROOT = Path(__file__).resolve().parents[5]
WT_CREATE = ROOT / "docs/system/workspace/scripts/worktree/wt-create"

CLAIM_HEADER = "# ── Doing-label claim"
CLAIM_GUARD = 'if [[ "$using_new" -eq 1 && "$resume_mode" -eq 0 ]]; then'


def extract_claim_block(source: str) -> str:
    """Return the real outer claim `if ... fi` block from wt-create."""
    lines = source.splitlines()
    start = None
    for i, line in enumerate(lines):
        if line.startswith(CLAIM_HEADER):
            start = i
            break
    if start is None:
        raise AssertionError("claim block marker not found in wt-create")
    for j in range(start, len(lines)):
        if lines[j].strip() == CLAIM_GUARD:
            block = []
            for line in lines[j:]:
                block.append(line)
                # The outer block ends at the first column-0 `fi`; inner
                # branches are indented and the heredoc text never equals fi.
                if line == "fi":
                    return "\n".join(block)
            break
    raise AssertionError("claim block guard/fi not found in wt-create")


STUB = """#!/usr/bin/env bash
set -u
case "${STUB_MODE:-acquired}" in
  claimed)
    echo '{{"claimed": true, "acquired": false, "holders": ["gitee"]}}'
    exit 3 ;;
  degraded)
    echo '{{"claimed": false, "acquired": false, "degraded": ["github"]}}'
    exit 1 ;;
  acquired)
    echo '{{"claimed": false, "acquired": true, "registered": ["gitee", "github"]}}'
    exit 0 ;;
  *)
    echo "unknown STUB_MODE" >&2
    exit 99 ;;
esac
"""


class WtCreateClaimExitTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.block = extract_claim_block(WT_CREATE.read_text(encoding="utf-8"))

    def _run(self, mode: str, extra_env: dict | None = None):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        base = Path(tmp.name)
        stub_dir = base / "bin"
        stub_dir.mkdir()
        stub = stub_dir / "python3"
        stub.write_text(STUB, encoding="utf-8")
        stub.chmod(0o755)

        harness = base / "harness.sh"
        harness.write_text(
            "set -euo pipefail\n"
            f'ROOT_DIR={str(ROOT)!r}\n'
            'raw_key="20261206T003924Z"\n'
            "using_new=1\n"
            "resume_mode=0\n"
            f"{self.block}\n"
            'echo "SENTINEL_CONTINUED"\n',
            encoding="utf-8",
        )
        env = dict(os.environ)
        env["PATH"] = f"{stub_dir}{os.pathsep}{env.get('PATH', '')}"
        env["STUB_MODE"] = mode
        env.update(extra_env or {})
        proc = subprocess.run(
            wbs.bash_args(harness),
            capture_output=True, text=True, errors="replace", timeout=60, env=env,
        )
        return proc.returncode, proc.stdout + proc.stderr

    def test_claimed_rc3_prints_actionable_block_and_refuses(self):
        rc, out = self._run("claimed")
        self.assertIn("已被其他会话/设备认领", out)
        self.assertIn("release-doing", out)
        self.assertIn("wt-close", out)
        self.assertNotIn("SENTINEL_CONTINUED", out)
        self.assertEqual(rc, 1, out)

    def test_degraded_rc1_reports_and_continues(self):
        rc, out = self._run("degraded")
        self.assertIn("认领检查未完", out)
        self.assertIn("不阻塞", out)
        self.assertIn("SENTINEL_CONTINUED", out)
        self.assertEqual(rc, 0, out)

    def test_acquired_rc0_continues(self):
        rc, out = self._run("acquired")
        self.assertIn("已认领", out)
        self.assertIn("SENTINEL_CONTINUED", out)
        self.assertEqual(rc, 0, out)


if __name__ == "__main__":
    unittest.main(verbosity=2)
