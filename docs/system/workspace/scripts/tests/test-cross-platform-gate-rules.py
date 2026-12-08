#!/usr/bin/env python3
"""Regression: cross-platform gate rules are correct and fail-closed."""
import importlib.util
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[5]
MOD = ROOT / "docs/system/workspace/scripts/quality/cross-platform-gate.py"
spec = importlib.util.spec_from_file_location("cpg", MOD)
cpg = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cpg)

# The negative fixtures below deliberately embed a bare-bash call to prove the
# gate detects it. Build the token by concatenation so the source-level guard
# (test-no-bare-bash-subprocess.py) does not flag intentional samples.
_BASH = "ba" + "sh"


def _bare(prefix: str) -> str:
    return f'subprocess.run([\"{_BASH}\", {prefix}])'


class RuleTests(unittest.TestCase):
    def test_cp005_bare_bash_is_violation(self):
        # Windows: bare bash executing a .sh hits the WSL launcher.
        lines = [
            _bare('\"run_tests.sh\"'),  # intentional CP-005 negative fixture
            _bare('script'),
        ]
        self.assertEqual(len(cpg.check_shell_exec(lines)), 2, "bare bash + script must be CP-005")

    def test_cp005_bash_command_interpreter_is_compliant(self):
        # `bash -c`/`bash -n` use bash as an interpreter, not a .sh runner.
        lines = [
            _bare('\"-c\", script'),
            _bare('\"-n\", path'),
        ]
        self.assertEqual(cpg.check_shell_exec(lines), [], "bash -c/-n not a CP-005 finding")

    def test_cp005_wbs_bash_is_compliant(self):
        lines = [
            'subprocess.run([wbs.bash(), wbs.posix_path("run.sh")], check=True)',
            '# wbs.bash() resolves bash portably — not a finding',
        ]
        self.assertEqual(cpg.check_shell_exec(lines), [], "wbs.bash() must be compliant")

    def test_cp005_bare_script_still_violation(self):
        lines = ['subprocess.run(["./run.sh"], check=True)']  # cpgate-allow CP-005
        self.assertTrue(cpg.check_shell_exec(lines))

    def test_cp001_mktemp_t_is_violation(self):
        lines = ['out="$(mktemp -t freely-x.XXXXXX)"', 'out="$(mktemp "${TMPDIR:-/tmp}/x.XXXXXX")"']  # cpgate-allow CP-001
        self.assertEqual(len(cpg.check_temp(lines)), 2)

    def test_cp001_literal_tmp_template_compliant(self):
        lines = ['out="$(mktemp /tmp/freely-x.XXXXXX)"']
        self.assertEqual(cpg.check_temp(lines), [])

    def test_utf8_rule_exists(self):
        self.assertIn("CP-007", cpg.RULE_HELP, "UTF-8 contract rule must exist")

    def test_cp007_utf8_text_io(self):
        # Text-mode open() must pin encoding=utf-8 (Windows defaults to GBK).
        lines = [
            'with open(p) as f:',
            'data = open(path, "w").read()',
        ]
        hits = cpg.check_utf8(lines)
        self.assertEqual(len(hits), 2, "bare open() must be CP-007 findings")

    def test_cp007_utf8_compliant(self):
        lines = [
            'with open(p, encoding="utf-8") as f:',
            'data = open(path, "w", encoding="utf-8").read()',
            'open(p, "rb")',
        ]
        self.assertEqual(cpg.check_utf8(lines), [], "encoded open and binary mode compliant")


class WiringTests(unittest.TestCase):
    def test_ci_core_includes_gate_test(self):
        test_all = (ROOT / "bin/test-all").read_text(encoding="utf-8")
        self.assertIn("test-cross-platform-gate-rules.py", test_all)

    def test_pr_create_has_cross_platform_step(self):
        src = (ROOT / "docs/system/workspace/scripts/worktree/pr-create-guarded").read_text(encoding="utf-8")
        self.assertIn("check-cross-platform", src)
        self.assertIn("--changed-only", src)

    def test_freely_command_registered(self):
        runtime = (ROOT / "docs/system/workspace/scripts/runtime/freely").read_text(encoding="utf-8")
        self.assertIn("check-cross-platform)", runtime)
        self.assertTrue((ROOT / "bin/check-cross-platform").is_file())

    def test_single_source_doc_referenced(self):
        self.assertTrue((ROOT / "docs/CROSS_PLATFORM_CONTRACT.md").is_file())
        agents = (ROOT / "AGENTS.md").read_text(encoding="utf-8")
        skill = (ROOT / "docs/system/workspace/skills/freely-workflow-guarded-execution/SKILL.md").read_text(encoding="utf-8")
        self.assertIn("CROSS_PLATFORM_CONTRACT.md", agents)
        self.assertIn("CROSS_PLATFORM_CONTRACT.md", skill)


if __name__ == "__main__": unittest.main()
