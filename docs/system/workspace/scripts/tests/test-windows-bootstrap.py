#!/usr/bin/env python3
from __future__ import annotations

import importlib.util
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import tomllib
import unittest

ROOT = Path(__file__).resolve().parents[5]
RUNTIME = ROOT / "docs/system/workspace/scripts/runtime"


def bash_executable() -> str:
    for entry in os.environ.get("PATH", "").split(os.pathsep):
        for relative in ("bin/bash.exe", "usr/bin/bash.exe"):
            candidate = Path(entry) / relative
            if candidate.is_file():
                return str(candidate)
    return shutil.which("bash") or "bash"


BASH_EXE = bash_executable()


def load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def run_text(*args: str, cwd: Path | None = None) -> subprocess.CompletedProcess[str]:
    env = dict(os.environ)
    env["PYTHONUTF8"] = "1"
    env["PYTHONIOENCODING"] = "utf-8"
    env["LC_ALL"] = "C.UTF-8"
    return subprocess.run(
        args,
        cwd=cwd,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        env=env,
    )


def make_project(path: Path) -> None:
    path.mkdir(parents=True, exist_ok=True)
    (path / "docs").mkdir(parents=True)
    for name in ("PROJECT_INTENT.md", "CONSTITUTION.md", "LAWS.md"):
        (path / "docs" / name).write_text(f"# {name}\n", encoding="utf-8")
    (path / "AGENTS.md").write_text("# AGENTS\n", encoding="utf-8")
    run_text("git", "init", "-q", str(path))
    run_text("git", "-C", str(path), "config", "user.email", "test@example.invalid")
    run_text("git", "-C", str(path), "config", "user.name", "Freely Test")


class WindowsBootstrapTests(unittest.TestCase):
    def test_abs_path_or_fail_accepts_drive_letter(self):
        source = (RUNTIME / "freely").read_text(encoding="utf-8")
        match = re.search(r"(?ms)^abs_path_or_fail\(\) \{.*?^\}", source)
        self.assertIsNotNone(match)
        script = "set -euo pipefail\nlog_error(){ echo \"$*\" >&2; }\n" + match.group(0) + '\nabs_path_or_fail "D:/code/my-freely/freely"\n'
        result = run_text(BASH_EXE, "-c", script)
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_doctor_uninitialized_does_not_read_unset_candidate(self):
        with tempfile.TemporaryDirectory() as tmp:
            project = Path(tmp) / "project"
            make_project(project)
            result = run_text(BASH_EXE, str(ROOT / "bin/freely"), "doctor", cwd=project)
            self.assertNotIn("candidate: unbound variable", result.stderr + result.stdout)

    def test_init_creates_state_directory_and_config(self):
        with tempfile.TemporaryDirectory() as tmp:
            project = Path(tmp) / "project"
            make_project(project)
            result = run_text(
                BASH_EXE,
                str(ROOT / "bin/freely"),
                "init",
                "--project",
                project.as_posix(),
                "--intent",
                (project / "docs/PROJECT_INTENT.md").as_posix(),
                "--constitution",
                (project / "docs/CONSTITUTION.md").as_posix(),
                cwd=project,
            )
            self.assertTrue((project / ".freely/config.toml").is_file(), result.stderr + result.stdout)

    def test_toml_writer_preserves_list_type(self):
        module = load_module("freely_config", RUNTIME / "freely_config.py")
        rendered = module.dict_to_toml({"skip_ibm_gate": {"allowed_paths": ["docs/B1-docs/", "bin/"]}})
        parsed = tomllib.loads(rendered)
        self.assertEqual(parsed["skip_ibm_gate"]["allowed_paths"], ["docs/B1-docs/", "bin/"])

    def test_bootstrap_contract_helpers_exist(self):
        module = load_module("bootstrap_contract", RUNTIME / "bootstrap_contract.py")
        self.assertTrue(module.is_supported_absolute_path("D:/code/my-freely/freely"))
        self.assertTrue(module.is_supported_absolute_path("/d/code/my-freely/freely"))
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp) / "home"
            output = home / "versions" / "20261130T0000Z-nightly"
            self.assertTrue(module.output_within_versions(home, output))
            self.assertFalse(module.output_within_versions(home, Path(tmp) / "outside"))
        self.assertIn("Developer Mode", module.symlink_failure_guidance(OSError("WinError 1314")))


if __name__ == "__main__":
    unittest.main(verbosity=2)
