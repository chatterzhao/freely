#!/usr/bin/env python3
"""Static gate for known Windows/macOS/Linux boundary anti-patterns (#4808).

Read-only. Reports file:line + rule id + the correct form. Exit codes:
  0 = no violation, 1 = violations found, 2 = usage error.

Rules are intentionally conservative: they fire only on patterns already
confirmed to break Windows in raw-20261201T054157Z / raw-20261202T060341Z.
A compliant OS-branch implementation must NOT be reported.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import dataclass
from pathlib import Path

EXCLUDED_PARTS = {
    ".git", "node_modules", "versions", "__pycache__",
    "code-reviews", "test-evidence", "test-results",
}
# The gate's own rule descriptions contain the anti-patterns as literals.
EXCLUDED_NAMES = {"cross-platform-gate.py"}
ALLOW_MARKER = "# cpgate-allow"

RULE_HELP = {
    "CP-001": "shell temp files must use a literal /tmp template, not mktemp -t or ${TMPDIR:-/tmp}",
    "CP-002": "PYTHONPATH concatenation must branch by OS (Windows ';', POSIX ':')",
    "CP-003": "import fcntl must have an ImportError fallback (e.g. msvcrt) and fail closed",
    "CP-004": "MSYS pids must be checked with ps -p / process_alive, not bare os.kill(pid, 0)",
    "CP-005": "shell scripts must be executed as `bash <posix-path>`, not subprocess.run([script])",
    "CP-006": "subprocess output decoding must specify errors= (e.g. errors='replace')",
}


@dataclass(frozen=True)
class Finding:
    rule: str
    path: str
    line: int
    text: str

    def as_dict(self) -> dict:
        return {"rule": self.rule, "path": self.path, "line": self.line,
                "message": RULE_HELP[self.rule], "source": self.text.strip()}


def iter_files(project: Path):
    roots = [project / "bin", project / "docs/system/workspace/scripts"]
    seen: set[Path] = set()
    for root in roots:
        if not root.is_dir():
            continue
        for path in root.rglob("*"):
            if not path.is_file() or any(part in EXCLUDED_PARTS for part in path.parts):
                continue
            name = path.name
            if name in EXCLUDED_NAMES:
                continue
            if path.suffix in {".py", ".sh"} or (root.name == "bin" and "." not in name):
                resolved = path.resolve()
                if resolved not in seen:
                    seen.add(resolved)
                    yield path


def read_lines(path: Path) -> list[str]:
    # errors=replace is itself the cross-platform contract for MSYS output.
    return path.read_text(encoding="utf-8", errors="replace").splitlines()


def check_temp(lines: list[str]) -> list[int]:
    hits = []
    for i, line in enumerate(lines, 1):
        stripped = line.strip()
        if stripped.startswith("#"):
            continue
        if re.search(r"\bmktemp\s+(?:-t\b|\"\$\{?TMPDIR|\$\{?TMPDIR)", line):
            hits.append(i)
    return hits


def check_pythonpath(lines: list[str]) -> list[int]:
    text = "\n".join(lines)
    # A colon-only PYTHONPATH is valid on POSIX; it is only a defect when the
    # same file also acknowledges Windows (cygpath / os.name == "nt" / ';').
    windows_aware = "cygpath" in text or 'os.name == "nt"' in text or "os.name=='nt'" in text
    if not windows_aware:
        return []
    hits = []
    for i, line in enumerate(lines, 1):
        if line.strip().startswith("#"):
            continue
        if re.search(r"\bPYTHONPATH\s*=", line):
            segment = line.split("=", 1)[1]
            # A literal ":" separator is a defect on Windows; the POSIX
            # default-expansion form (":+") and any explicit ";" branch are
            # the compliant OS-aware forms.
            if re.search(r"['\"]:", segment) and ";" not in segment and ":+" not in segment:
                hits.append(i)
    return hits


def check_fcntl(lines: list[str]) -> list[int]:
    text = "\n".join(lines)
    if "msvcrt" in text or "import fcntl" not in text:
        return []
    protected = re.search(r"try:\s*\n(?:\s+.*\n){0,4}\s*import fcntl", text)
    if protected:
        return []
    return [i for i, line in enumerate(lines, 1)
            if re.match(r"^\s*import fcntl\b", line) and not line.strip().startswith("#")]


def check_kill(lines: list[str]) -> list[int]:
    text = "\n".join(lines)
    if "process_alive" in text or "ps -p" in text:
        return []
    if "MSYS" not in text and "msys" not in text:
        return []
    return [i for i, line in enumerate(lines, 1)
            if re.search(r"os\.kill\([^)]*,\s*0\s*\)", line) and not line.strip().startswith("#")]


def check_shell_exec(lines: list[str]) -> list[int]:
    hits = []
    for i, line in enumerate(lines, 1):
        if line.strip().startswith("#"):
            continue
        if re.search(r"subprocess\.(?:run|Popen)\(\s*\[[^\]]*\.sh", line) and '"bash"' not in line and "'bash'" not in line:
            hits.append(i)
    return hits


def check_decode(lines: list[str]) -> list[int]:
    # Plain `.decode()` is UTF-8 under the repo-wide utf8-env.sh contract and
    # must NOT be reported. Only an explicit GBK/CP936 decode without an
    # errors= policy is the confirmed MSYS failure mode.
    hits = []
    for i, line in enumerate(lines, 1):
        if line.strip().startswith("#"):
            continue
        for match in re.finditer(r"\.decode\(([^)]*)\)", line):
            args = match.group(1)
            if re.search(r"gbk|cp936", args, re.IGNORECASE) and "errors=" not in args:
                hits.append(i)
    return hits


CHECKS = (
    ("CP-001", check_temp),
    ("CP-002", check_pythonpath),
    ("CP-003", check_fcntl),
    ("CP-004", check_kill),
    ("CP-005", check_shell_exec),
    ("CP-006", check_decode),
)


def changed_paths(project: Path, base: str) -> set[str]:
    import subprocess
    result: set[str] = set()
    for args in (["diff", "--name-only", f"{base}...HEAD"],
                 ["diff", "--cached", "--name-only"]):
        proc = subprocess.run(["git", "-C", str(project), *args],
                              capture_output=True, text=True, errors="replace")
        if proc.returncode == 0:
            result.update(line.strip() for line in proc.stdout.splitlines() if line.strip())
    return result


def scan(project: Path, only: set[str] | None = None) -> list[Finding]:
    findings: list[Finding] = []
    for path in iter_files(project):
        # Blank out deliberately allowed lines while preserving line numbers.
        lines = ["" if ALLOW_MARKER in line else line for line in read_lines(path)]
        rel = path.relative_to(project).as_posix()
        if only is not None and rel not in only:
            continue
        for rule, check in CHECKS:
            for line_no in check(lines):
                findings.append(Finding(rule, rel, line_no,
                                        lines[line_no - 1] if line_no <= len(lines) else ""))
    return sorted(findings, key=lambda item: (item.path, item.line, item.rule))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project", required=True)
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--changed-only", action="store_true",
                        help="scan only paths changed vs --base (plus staged paths)")
    parser.add_argument("--base", default="develop")
    args = parser.parse_args(argv)
    project = Path(args.project).resolve()
    if not project.is_dir():
        print(f"ERROR: project not found: {project}", file=sys.stderr)
        return 2
    only = changed_paths(project, args.base) if args.changed_only else None
    findings = scan(project, only)
    payload = {"ok": not findings, "count": len(findings),
               "findings": [item.as_dict() for item in findings]}
    if args.json:
        print(json.dumps(payload, indent=2, ensure_ascii=False))
    else:
        if findings:
            print(f"[cross-platform-gate] {len(findings)} violation(s)")
            for item in findings:
                print(f"  {item.path}:{item.line} [{item.rule}] {RULE_HELP[item.rule]}")
                print(f"      {item.text.strip()}")
        else:
            print("[cross-platform-gate] ok: no known cross-platform anti-pattern found")
    return 1 if findings else 0


if __name__ == "__main__":
    raise SystemExit(main())
