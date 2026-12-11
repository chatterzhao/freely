#!/usr/bin/env python3
"""RED/GREEN tests for milestone closeout governance (raw-20261210T050048Z).

AT-001: alignment detector reads frontmatter phase_state and uses the
        effective-queue model (committed+status:completed == completion index).
AT-002: freely milestone-close writes back atomically and fails closed.
AT-003: governance-merge-gate blocks queue drift via --milestone-queue-only.
"""
import os
import pathlib
import re
import subprocess
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parents[5]
ALIGN = ROOT / "docs/system/workspace/scripts/quality/milestone_queue_alignment.py"
CLOSE = ROOT / "docs/system/workspace/scripts/lifecycle/milestone_close.py"
GATE = ROOT / "docs/system/workspace/scripts/quality/governance-merge-gate"

ISSUE_DIR = "docs/B2-docs/sample/story/issues"


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def issue(path, issue_id, phase, platform_state="closed"):
    write(path, (
        "---\n"
        "schema_version: '1'\n"
        f"issue_id: {issue_id}\n"
        f"phase_state: {phase}\n"
        f"platform_state: {platform_state}\n"
        "---\n\n"
        f"# {issue_id}\n\n"
        "## 背景\n\nfixture\n"
    ))


def milestone_entry(issue_path, issue_id, milestone, status=None, completed_at=None):
    lines = [f"1. `{issue_id}`", f"- milestone: {milestone}"]
    if status:
        lines.append(f"- status: {status}")
    if completed_at:
        lines.append(f"- completed_at: '{completed_at}'")
    lines.append(f"- issue_path: {issue_path}")
    return "\n".join(lines)


def make_repo(tmp, name, *, committed_status=False, completed_queue=True,
              issue_phase="completed", platform_state="closed", with_completed_at=True):
    repo = tmp / name
    repo.mkdir(parents=True)
    ipath = f"{ISSUE_DIR}/I-{name}.md"
    issue(repo / ipath, f"I-{name}", issue_phase, platform_state)
    m = f"M-{name}"
    sections = [
        f"## {m}", f"- title: fixture {name}", "- status: active",
        "### candidate_issues", f"1. `C-{name}`", "### committed_issues",
    ]
    if issue_phase == "completed" and completed_queue and not committed_status:
        # 40-style: only completed_issues, no committed entry at all.
        pass
    elif issue_phase == "completed" and completed_queue and committed_status:
        # 133-style: committed(status: completed) + completed_issues.
        sections.append(milestone_entry(
            ipath, f"I-{name}", m,
            status="completed",
            completed_at="2026-12-10T00:00:00Z" if with_completed_at else None,
        ))
    else:
        # Active issue or intentional drift: committed entry only.
        sections.append(milestone_entry(ipath, f"I-{name}", m))
    sections.append("### completed_issues")
    if completed_queue:
        sections.append(milestone_entry(
            ipath, f"I-{name}", m,
            status="completed",
            completed_at="2026-12-10T00:00:00Z" if with_completed_at else None,
        ))
    write(repo / "docs/milestones.md", "\n".join(sections) + "\n")
    subprocess.run(["git", "init", "-q", "-b", "develop"], cwd=repo, check=True)
    subprocess.run(["git", "add", "-A"], cwd=repo, check=True)
    env = dict(os.environ, GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@t",
               GIT_COMMITTER_NAME="t", GIT_COMMITTER_EMAIL="t@t")
    subprocess.run(["git", "commit", "-q", "-m", "init"], cwd=repo, check=True, env=env)
    return repo


def run(cmd, cwd=None):
    p = subprocess.run([str(x) for x in cmd], cwd=cwd, capture_output=True, text=True)
    return p.returncode, p.stdout + p.stderr


def at001():
    with tempfile.TemporaryDirectory(prefix="freely-mc-at001-") as td:
        tmp = pathlib.Path(td)
        # 133-style: committed(status:completed) + completed_issues, frontmatter-only phase.
        a = make_repo(tmp, "AAA", committed_status=True, completed_queue=True)
        # 40-style: only completed_issues.
        b = make_repo(tmp, "BBB", committed_status=False, completed_queue=True)
        # Active: only committed_issues.
        c = make_repo(tmp, "CCC", issue_phase="in_dev", completed_queue=False)
        # Drift: completed issue only in committed_issues without status:completed.
        d = make_repo(tmp, "DDD", committed_status=False, completed_queue=False)
        for repo, expected in ((a, 0), (b, 0), (c, 0), (d, 1)):
            rc, out = run([sys.executable, ALIGN, str(repo)])
            assert rc == expected, f"AT-001 {repo.name}: rc={rc} expected={expected}\n{out}"
        print("[ok] AT-001 frontmatter phase_state + effective queue model")


def at002():
    with tempfile.TemporaryDirectory(prefix="freely-mc-at002-") as td:
        tmp = pathlib.Path(td)
        good = make_repo(tmp, "GOOD", committed_status=False, completed_queue=False)
        bad = make_repo(tmp, "BAD", issue_phase="in_dev", completed_queue=False,
                        platform_state="closed")
        before = (good / "docs/milestones.md").read_text(encoding="utf-8")
        rc, out = run([sys.executable, CLOSE, str(good), "I-GOOD"])
        assert rc == 0, f"AT-002 good close rc={rc}\n{out}"
        after = (good / "docs/milestones.md").read_text(encoding="utf-8")
        assert "- status: completed" in after and "### completed_issues\n1. `I-GOOD`" in after, (
            f"AT-002 good close did not write back\n{after}"
        )
        assert re.search(
            r"## M-GOOD.*?### completed_issues\s*1\. `I-GOOD`", after, re.DOTALL
        ), "AT-002 completed_issues entry must be under the owning milestone"
        bad_before = (bad / "docs/milestones.md").read_text(encoding="utf-8")
        rc2, out2 = run([sys.executable, CLOSE, str(bad), "I-BAD"])
        assert rc2 != 0, f"AT-002 bad close should fail closed, rc={rc2}\n{out2}"
        bad_after = (bad / "docs/milestones.md").read_text(encoding="utf-8")
        assert bad_before == bad_after, "AT-002 bad close mutated milestones.md"
        print("[ok] AT-002 milestone-close write-back + fail-closed")


def at003():
    with tempfile.TemporaryDirectory(prefix="freely-mc-at003-") as td:
        tmp = pathlib.Path(td)
        drift = make_repo(tmp, "DDD", committed_status=False, completed_queue=False)
        clean = make_repo(tmp, "AAA", committed_status=True, completed_queue=True)
        rc, out = run([sys.executable, GATE, "--milestone-queue-only", "--project", str(drift)])
        assert rc != 0, f"AT-003 gate should block drift, rc={rc}\n{out}"
        rc2, out2 = run([sys.executable, GATE, "--milestone-queue-only", "--project", str(clean)])
        assert rc2 == 0, f"AT-003 gate should pass clean fixture, rc={rc2}\n{out2}"
        print("[ok] AT-003 governance-merge-gate blocks queue drift")


def main():
    selected = set(sys.argv[1:])
    tests = {"AT-001": at001, "AT-002": at002, "AT-003": at003}
    failed = 0
    for key, fn in tests.items():
        if selected and key not in selected:
            continue
        try:
            fn()
        except Exception as exc:  # noqa: BLE001 - test runner reports all
            failed += 1
            print(f"[FAIL] {key}: {exc}")
    print(f"SUMMARY: {len(tests) - (len(selected) if selected else 0) - failed} ok, {failed} failed")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
