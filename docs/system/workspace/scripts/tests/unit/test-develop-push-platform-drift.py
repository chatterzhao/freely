#!/usr/bin/env python3
"""RED/GREEN regression for raw-20261211T075636Z.

When followthrough state is clean but platform develop refs differ by a pure
fast-forward, `freely develop-push attempt` must converge them instead of
skipping (which deadlocks the next wt-create).
"""
import os
import shutil
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[6]
FREELY = ROOT / "bin/freely"


def run(args, cwd, env=None):
    return subprocess.run(args, cwd=str(cwd), env=env, text=True,
                          capture_output=True, timeout=60)


def git(repo, *args):
    r = run(["git", "-C", str(repo), *args], repo)
    if r.returncode != 0:
        raise RuntimeError(f"git {args} failed: {r.stderr[:400]}")
    return r.stdout.strip()


def main():
    td = Path(tempfile.mkdtemp(prefix="devpush-drift-"))
    try:
        repo = td / "repo"
        repo.mkdir()
        run(["git", "init", "-q", "-b", "develop", str(repo)], repo)
        git(repo, "config", "user.name", "tester")
        git(repo, "config", "user.email", "tester@example.com")
        for d in ("docs", ".freely/run", ".githooks"):
            (repo / d).mkdir(parents=True, exist_ok=True)
        for name in ("PROJECT_INTENT.md", "CONSTITUTION.md", "LAWS.md"):
            (repo / "docs" / name).write_text("# test\n", encoding="utf-8")
        (repo / "AGENTS.md").write_text("# test\n", encoding="utf-8")
        cfg = (ROOT / ".freely/config.toml").read_text(encoding="utf-8")
        cfg = cfg.replace("PROJECT_ROOT = ", f"PROJECT_ROOT = \"{repo}\" #")
        # Write a minimal config to avoid path coupling.
        (repo / ".freely/config.toml").write_text(
            '# minimal\nPROJECT_ROOT = "' + str(repo) + '"\n'
            'INTENT_FILE = "' + str(repo / "docs/PROJECT_INTENT.md") + '"\n'
            'CONSTITUTION_FILE = "' + str(repo / "docs/CONSTITUTION.md") + '"\n'
            'FREELY_HOME = "' + str(repo) + '"\n'
            'FREELY_REPO_PLATFORMS = "gitee,github"\n'
            'FREELY_PRIMARY_PLATFORM = "gitee"\n'
            'FREELY_INTAKE_PLATFORMS = "github"\n',
            encoding="utf-8")
        (repo / "README.md").write_text("base\n", encoding="utf-8")
        git_add = run(["git", "-C", str(repo), "add", "README.md"], repo)
        assert git_add.returncode == 0
        git(repo, "commit", "-q", "-m", "init")

        remotes = {}
        for name in ("origin", "github"):
            bare = td / f"{name}.git"
            run(["git", "init", "-q", "--bare", str(bare)], repo)
            git(repo, "remote", "add", name, str(bare))
            git(repo, "push", "-q", name, "develop")
            remotes[name] = bare

        # origin advances (primary merge); github stays behind; local stays behind.
        (repo / "advance.txt").write_text("advance\n", encoding="utf-8")
        run(["git", "-C", str(repo), "add", "advance.txt"], repo)
        git(repo, "commit", "-q", "-m", "primary merge result")
        winner = git(repo, "rev-parse", "HEAD")
        git(repo, "push", "-q", "origin", f"{winner}:refs/heads/develop")
        git(repo, "fetch", "-q", "origin", "develop")
        git(repo, "fetch", "-q", "github", "develop")

        before_origin = git(repo, "rev-parse", "refs/remotes/origin/develop")
        before_github = git(repo, "rev-parse", "refs/remotes/github/develop")
        assert before_origin != before_github, "test setup: remotes must differ"

        out = run([str(FREELY), "develop-push", "attempt", "--project", str(repo)], repo)
        combined = out.stdout + out.stderr
        assert "attempt_status: skipped" in combined, combined[-800:]
        assert "develop_push_followthrough_platform_sync:" in combined, combined[-800:]

        after_origin = git(repo, "rev-parse", "refs/remotes/origin/develop")
        after_github = git(repo, "rev-parse", "refs/remotes/github/develop")
        assert after_origin == after_github, \
            f"platform develop refs did not converge: {after_origin} vs {after_github}"
        print("OK_PLATFORM_DRIFT_REPAIRED")
        print("OK_FOLLOWTHROUGH_STAYED_CLEAN")
    finally:
        shutil_rmtree(td)


def shutil_rmtree(path):
    import shutil
    shutil.rmtree(path, ignore_errors=True)


if __name__ == "__main__":
    main()
