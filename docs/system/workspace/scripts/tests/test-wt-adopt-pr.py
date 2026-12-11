#!/usr/bin/env python3
"""Behavioral contract: wt-adopt-pr reproduces the PR head branch (raw-20261211T055438Z).

Old tests asserted source strings; this file runs the script against a real
temporary git repo with a stub platform-adapter and asserts observable
behaviour: the local branch keeps the PR head name, only that PR is touched,
divergence fails closed, resume reuses the worktree, and claim transfer leaves
an audit record.
"""
import json
import os
import shutil
import subprocess
import tempfile
import textwrap
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[5]
SCRIPT = ROOT / "docs/system/workspace/scripts/worktree/wt-adopt-pr"
COMMON = ROOT / "docs/system/workspace/scripts/worktree/worktree-common.sh"

RAW = "20260101T000000Z"
HEAD_REF = f"fix/raw-{RAW}-adopt-target"
PR_NUMBER = "101"


def _git(*args, cwd):
    return subprocess.run(["git", *args], cwd=str(cwd), check=True,
                          capture_output=True, text=True).stdout.strip()


class AdoptFixture:
    """A tiny repo + fake adapter that drives the real wt-adopt-pr script."""

    def __init__(self, tmp, *, fork=False, claim_blocked=False, duplicate=False,
                 separate_roots=False):
        self.tmp = Path(tmp)
        self.project = self.tmp / ("user_project" if separate_roots else "project")
        self.project.mkdir()
        # In the user-project scenario Freely's install root differs from the
        # git project under development. The tool scaffolding lives in the
        # install root; only git state lives in the project root.
        self.install_root = self.tmp / "install_root" if separate_roots else self.project
        self.remote = self.tmp / "remote.git"
        subprocess.run(["git", "init", "--bare", str(self.remote)], check=True, capture_output=True)
        subprocess.run(["git", "init", "-b", "develop", str(self.project)], check=True, capture_output=True)
        _git("config", "user.email", "t@t", cwd=self.project)
        _git("config", "user.name", "t", cwd=self.project)
        (self.project / "base.txt").write_text("base\n")
        _git("add", "-A", cwd=self.project)
        _git("commit", "-m", "base", cwd=self.project)
        _git("remote", "add", "github", str(self.remote), cwd=self.project)
        _git("push", "-u", "github", "develop", cwd=self.project)
        _git("checkout", "-b", HEAD_REF, cwd=self.project)
        (self.project / "head.txt").write_text("head\n")
        _git("add", "-A", cwd=self.project)
        _git("commit", "-m", "head", cwd=self.project)
        self.head_sha = _git("rev-parse", "HEAD", cwd=self.project)
        _git("push", "-u", "github", HEAD_REF, cwd=self.project)
        _git("checkout", "develop", cwd=self.project)

        # Minimal tool scaffolding the script consults. It lives in the Freely
        # install root, not necessarily in the git project root.
        tool = self.install_root
        (tool / "bin").mkdir(parents=True, exist_ok=True)
        scripts = tool / "docs/system/workspace/scripts/worktree"
        scripts.mkdir(parents=True, exist_ok=True)
        shutil.copy(COMMON, scripts / "worktree-common.sh")
        (scripts / "worktree-common.sh").chmod(0o644)
        (scripts / "worktree_seed.py").write_text("# no-op seed for contract test\n")
        (tool / "bin/worktree-common.sh").write_text(
            '#!/usr/bin/env bash\nsource "$(dirname "${BASH_SOURCE[0]}")/../docs/system/workspace/scripts/worktree/worktree-common.sh" "$@"\n'
        )
        (tool / "bin/freely").write_text('#!/usr/bin/env bash\nexit 0\n')
        for p in (tool / "bin/worktree-common.sh", tool / "bin/freely"):
            p.chmod(0o755)
        (self.project / ".freely/run").mkdir(parents=True)

        self.adapter = self.tmp / "adapter.py"
        self.adapter.write_text(textwrap.dedent(f'''
            import json, os, sys
            a = sys.argv
            action = a[1] if len(a) > 1 else ""
            if action == "fetch-pr":
                print(json.dumps({{
                    "status": "ok", "number": "{PR_NUMBER}", "state": "open",
                    "head_ref": "{HEAD_REF}", "head_sha": "{self.head_sha}",
                    "head_repo": {json.dumps('contrib/freely' if fork else 'owner/freely')},
                    "head_clone_url": {json.dumps(str(self.remote))},
                    "head_fork": {fork!r},
                    "base_ref": "develop", "base_repo": "owner/freely",
                    "title": "adopt me", "labels": [], "body": "",
                }}))
            elif action == "find-prs-by-raw":
                dup = [{{"number": 999, "title": "other", "state": "open"}}] if {duplicate!r} else []
                print(json.dumps({{"ok": True, "matches": dup}}))
            elif action == "remote-name":
                print("github")
            elif action == "wt-claim-decision":
                print(json.dumps({{"decision": "blocked"}}))
                raise SystemExit(3 if {claim_blocked!r} else 0)
            elif action in ("doing-abandon", "release-doing"):
                print(json.dumps({{"status": "ok"}}))
            else:
                print(json.dumps({{"status": "error", "error": "unknown " + action}}))
        '''))

    def run(self, *extra):
        env = dict(os.environ,
                   FREELY_ROOT=str(self.install_root),
                   FREELY_PLATFORM_ADAPTER=str(self.adapter))
        return subprocess.run(
            ["bash", str(SCRIPT), f"github:{PR_NUMBER}", *extra],
            cwd=str(self.project), env=env, capture_output=True, text=True)

    def branches(self):
        return _git("for-each-ref", "--format=%(refname:short)", "refs/heads",
                    cwd=self.project).splitlines()

    def worktree_branches(self):
        raw = _git("worktree", "list", "--porcelain", cwd=self.project)
        return [line.split(" ", 1)[1].removeprefix("refs/heads/")
                for line in raw.splitlines() if line.startswith("branch ")]

    def worktree_for_branch(self, branch):
        raw = _git("worktree", "list", "--porcelain", cwd=self.project)
        wt = ""
        for line in raw.splitlines():
            if line.startswith("worktree "):
                wt = line.split(" ", 1)[1]
            elif line == "branch refs/heads/" + branch:
                return wt
        raise AssertionError(f"no worktree for {branch}")


class WtAdoptPrTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)

    def test_help_documents_pr_head_semantics(self):
        out = subprocess.run([str(ROOT / "bin/freely"), "wt-adopt-pr", "--help"],
                             capture_output=True, text=True)
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertIn("ORIGINAL name", out.stdout)
        self.assertNotIn("pr-create-guarded", out.stdout)

    def test_never_calls_platform_api_directly(self):
        src = SCRIPT.read_text(encoding="utf-8")
        for bad in ("gh api", "curl -fsS", "gitee.com/api/v5"):
            self.assertNotIn(bad, src)

    def test_adopts_with_pr_head_branch_name(self):
        f = AdoptFixture(self.tmp.name)
        out = f.run()
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertIn(HEAD_REF, f.branches(), f"local branch must equal PR head ref; got {f.branches()}")
        self.assertFalse([b for b in f.branches() if b.endswith("-adopt")],
                         "no second *-adopt branch may be created")
        self.assertIn(HEAD_REF, f.worktree_branches())
        self.assertTrue(any(b.startswith("test-pre-merge-") for b in f.worktree_branches()))
        self.assertIn("do NOT re-run pr-create-guarded", out.stdout)

    def test_resume_reuses_existing_worktree(self):
        f = AdoptFixture(self.tmp.name)
        self.assertEqual(f.run().returncode, 0)
        out = f.run()
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertIn("resuming existing dev worktree", out.stderr)

    def test_unpushed_divergence_fails_closed(self):
        f = AdoptFixture(self.tmp.name)
        self.assertEqual(f.run().returncode, 0)
        dev = f.worktree_for_branch(HEAD_REF)
        (Path(dev) / "unpushed.txt").write_text("local only\n")
        _git("add", "-A", cwd=dev)
        _git("commit", "-m", "unpushed", cwd=dev)
        out = f.run()
        self.assertNotEqual(out.returncode, 0)
        self.assertIn("not pushed to the PR", out.stderr)
        self.assertIn("fail-closed", out.stderr)

    def test_take_over_writes_audit(self):
        f = AdoptFixture(self.tmp.name, claim_blocked=True)
        out = f.run("--take-over", "--reason", "owner resumed after interruption")
        self.assertEqual(out.returncode, 0, out.stderr)
        audit = (f.project / ".freely/doing-claims/audit.jsonl").read_text()
        rec = json.loads(audit.strip().splitlines()[-1])
        self.assertEqual(rec["action"], "take_over")
        self.assertIn("owner resumed", rec["reason"])

    def test_foreign_claim_blocks_without_take_over(self):
        f = AdoptFixture(self.tmp.name, claim_blocked=True)
        out = f.run()
        self.assertNotEqual(out.returncode, 0)
        self.assertIn("--take-over", out.stderr)

    def test_duplicate_pr_blocks_adoption(self):
        f = AdoptFixture(self.tmp.name, duplicate=True)
        out = f.run()
        self.assertNotEqual(out.returncode, 0)
        self.assertIn("duplicate", out.stderr)

    def test_fork_pr_uses_head_clone_url(self):
        f = AdoptFixture(self.tmp.name, fork=True)
        out = f.run()
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertIn(HEAD_REF, f.branches())

    def test_worktree_lands_in_user_project(self):
        # raw-20261210T080526Z: with install root != project root, worktrees
        # must be created beside the user project, never inside the install
        # root. Before the fix ROOT_DIR pointed at the install root for git
        # operations, so this failed with "cannot fetch ...".
        f = AdoptFixture(self.tmp.name, separate_roots=True)
        out = f.run()
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertIn(HEAD_REF, f.branches())
        dev = f.worktree_for_branch(HEAD_REF)
        self.assertTrue(
            str(dev).startswith(str(f.project)),
            f"worktree {dev} must live under user project {f.project}",
        )
        self.assertNotIn(str(f.install_root), dev)


if __name__ == "__main__":
    unittest.main()
