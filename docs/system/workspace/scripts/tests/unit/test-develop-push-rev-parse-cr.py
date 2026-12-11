#!/usr/bin/env python3
"""RED/GREEN regression for raw-20261211T080613Z.

A trailing CR in `git rev-parse` output must not break the clean-state platform
develop convergence (raw-20261211T075636Z fix). A git wrapper appends CR to
rev-parse stdout to reproduce the sandbox artifact deterministically.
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
                          capture_output=True, timeout=90)


def git_cmd(repo, *args, env=None):
    r = run(["git", "-C", str(repo), *args], repo, env=env)
    if r.returncode != 0:
        raise RuntimeError(f"git {args} failed: {r.stderr[:400]}")
    return r.stdout.strip()


def main():
    td = Path(tempfile.mkdtemp(prefix="devpush-cr-"))
    try:
        repo = td / "repo"
        repo.mkdir()
        run(["git", "init", "-q", "-b", "develop", str(repo)], repo)
        git_cmd(repo, "config", "user.name", "tester")
        git_cmd(repo, "config", "user.email", "tester@example.com")
        for d in ("docs", ".freely/run", ".githooks"):
            (repo / d).mkdir(parents=True, exist_ok=True)
        for name in ("PROJECT_INTENT.md", "CONSTITUTION.md", "LAWS.md"):
            (repo / "docs" / name).write_text("# test\n", encoding="utf-8")
        (repo / "AGENTS.md").write_text("# test\n", encoding="utf-8")
        (repo / ".freely/config.toml").write_text(
            '# minimal\nPROJECT_ROOT = "' + str(repo) + '"\n'
            'INTENT_FILE = "' + str(repo / "docs/PROJECT_INTENT.md") + '"\n'
            'CONSTITUTION_FILE = "' + str(repo / "docs/CONSTITUTION.md") + '"\n'
            'FREELY_HOME = "' + str(repo) + '"\n'
            'FREELY_REPO_PLATFORMS = "gitee,github"\n'
            'FREELY_PRIMARY_PLATFORM = "gitee"\n'
            'FREELY_INTAKE_PLATFORMS = "github"\n', encoding="utf-8")
        (repo / "README.md").write_text("base\n", encoding="utf-8")
        run(["git", "-C", str(repo), "add", "README.md"], repo)
        git_cmd(repo, "commit", "-q", "-m", "init")

        remotes = {}
        for name in ("origin", "github"):
            bare = td / f"{name}.git"
            run(["git", "init", "-q", "--bare", str(bare)], repo)
            git_cmd(repo, "remote", "add", name, str(bare))
            git_cmd(repo, "push", "-q", name, "develop")
            remotes[name] = bare

        (repo / "advance.txt").write_text("advance\n", encoding="utf-8")
        run(["git", "-C", str(repo), "add", "advance.txt"], repo)
        git_cmd(repo, "commit", "-q", "-m", "primary merge")
        winner = git_cmd(repo, "rev-parse", "HEAD")
        git_cmd(repo, "push", "-q", "origin", f"{winner}:refs/heads/develop")
        git_cmd(repo, "fetch", "-q", "origin", "develop")
        git_cmd(repo, "fetch", "-q", "github", "develop")

        # git wrapper: append a carriage return to every rev-parse stdout line.
        mock = td / "mock-bin"
        mock.mkdir()
        real_git = shutil.which("git")
        (mock / "git").write_text(
            "#!/usr/bin/env bash\n"
            f'REAL="{real_git}"\n'
            'if [[ "${1:-}" == "rev-parse" ]]; then\n'
            '  "$REAL" "$@" | sed \'s/$/\\r/\'\n'
            'else\n'
            '  exec "$REAL" "$@"\n'
            'fi\n', encoding="utf-8")
        (mock / "git").chmod(0o755)
        env = dict(os.environ)
        env["PATH"] = f"{mock}{os.pathsep}{env.get('PATH','')}"

        out = run([str(FREELY), "develop-push", "attempt", "--project", str(repo)],
                  repo, env=env)
        combined = out.stdout + out.stderr
        assert "develop_push_followthrough_platform_sync:" in combined, combined[-900:]

        o = git_cmd(repo, "rev-parse", "refs/remotes/origin/develop").strip()
        g = git_cmd(repo, "rev-parse", "refs/remotes/github/develop").strip()
        assert o == g, f"refs diverged: {o!r} vs {g!r}"
        print("OK_CR_TOLERANT_CONVERGENCE")
        print("OK_PLATFORM_REFS_EQUAL")
    finally:
        shutil.rmtree(td, ignore_errors=True)


if __name__ == "__main__":
    main()
