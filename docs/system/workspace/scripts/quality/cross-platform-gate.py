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

RULE_HELP = {
    "CP-001": "shell temp files must use a literal /tmp template, not mktemp -t or ${TMPDIR:-/tmp}",
    "CP-002": "PYTHONPATH concatenation must branch by OS (Windows ';', POSIX ':')",
    "CP-003": "import fcntl must have an ImportError fallback (e.g. msvcrt) and fail closed",
    "CP-004": "MSYS pids must be checked with ps -p / process_alive, not bare os.kill(pid, 0)",
    "CP-005": "bash must be resolved portably (wbs.bash()); bare bash hits Windows WSL launcher",
    "CP-006": "subprocess output decoding must specify errors= (e.g. errors='replace')",
    "CP-007": "text-mode open() must pin encoding='utf-8' (Windows defaults to GBK) [contract rule: staged for rollout after 36 legacy .py findings are cleared]",
    "CP-008": "Windows >260-char paths need the \\?\ extended prefix; use util/longpath_io instead of Path.read_text/write_text/exists (contract: docs/CROSS_PLATFORM_CONTRACT.md)",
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


def _context(lines: list[str], idx: int, radius: int = 12) -> str:
    return "\n".join(lines[max(0, idx - radius - 1):idx + radius])


def check_pythonpath(lines: list[str]) -> list[int]:
    # A literal ":" separator is a defect when the same source acknowledges
    # Windows (cygpath / os.name == "nt" / a drive-letter path). The check is
    # contextual: file-level `windows_aware` used to let a Windows path in the
    # same file mask violations on a different line.
    hits = []
    for i, line in enumerate(lines, 1):
        if line.strip().startswith("#") or not re.search(r"\bPYTHONPATH\s*=", line):
            continue
        context = _context(lines, i)
        windows_aware = (
            "cygpath" in context
            or 'os.name == "nt"' in context
            or "os.name=='nt'" in context
            or re.search(r"[A-Za-z]:[\\/]", context)
        )
        if not windows_aware:
            continue
        segment = line.split("=", 1)[1]
        # POSIX default expansion ":+" and an explicit ";" branch on the same
        # line are the compliant OS-aware forms.
        if re.search(r"['\"]:", segment) and ";" not in segment and ":+" not in segment:
            hits.append(i)
    return hits


def check_fcntl(lines: list[str]) -> list[int]:
    # Per-import-context check: a try/except in the SAME context protects that
    # import; unrelated `msvcrt` elsewhere in the file must not mask it.
    hits = []
    for i, line in enumerate(lines, 1):
        if not re.match(r"^\s*import fcntl\b", line) or line.strip().startswith("#"):
            continue
        context = _context(lines, i, radius=4)
        if "msvcrt" in context or "freely_lock" in context:
            continue
        if re.search(r"try:\s*(?:\n|\s).{0,120}?import fcntl", context, re.DOTALL):
            continue
        hits.append(i)
    return hits


def check_kill(lines: list[str]) -> list[int]:
    # Per-call-context check: an MSYS-aware helper elsewhere in the file does
    # not make a bare os.kill(pid, 0) on this line safe.
    hits = []
    for i, line in enumerate(lines, 1):
        if line.strip().startswith("#") or not re.search(r"os\.kill\([^)]*,\s*0\s*\)", line):
            continue
        context = _context(lines, i, radius=8)
        if "process_alive" in context or "ps -p" in context:
            continue
        if "MSYS" not in context and "msys" not in context:
            continue
        hits.append(i)
    return hits


def check_shell_exec(lines: list[str]) -> list[int]:
    hits = []
    for i, line in enumerate(lines, 1):
        if line.strip().startswith("#"):
            continue
        # `wbs.bash()` + `wbs.posix_path()` is the repo's canonical cross-platform
        # bash invocation (windows_test_support); it resolves to the same
        # `bash <posix-path>` contract and must not be a CP-005 finding.
        # Bare `bash` on Windows resolves to System32/WindowsApps\bash.exe (the
        # WSL launcher), so it is a violation even with a .sh argument
        # (raw-20261207T100345Z / raw-20261207T095011Z).
        if "wbs.bash()" in line:
            continue
        # bash -c/-n are interpreter modes (not .sh execution) — out of scope
        # for CP-005; they are also the overwhelmingly common test idiom.
        if re.search(r"[\"']bash[\"']\s*,\s*[\"']-(?:c|n|e|u|x)[\"']", line):
            continue
        bare_bash_script = bool(re.search(r"[\"']bash[\"']\s*,\s*[\"'][^\"']*\.sh[\"']", line))
        bare_bash_var = bool(re.search(r"[\"']bash[\"']\s*,\s*(?:script|sp|path|cmd)\b", line))
        direct_script = bool(re.search(r"subprocess\.(?:run|Popen)\(\s*\[[^\]]*\.sh", line))
        if bare_bash_script or bare_bash_var or direct_script:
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


def check_utf8(lines: list[str]) -> list[int]:
    """CP-007: text-mode open() must pin encoding='utf-8' (raw-20261207T100345Z).

    Windows defaults to GBK/CP936 for text I/O; an unpinned open() is a
    confirmed corruption source. Binary mode is encoding-agnostic and a line
    already carrying ``encoding=`` satisfies the contract. CP-006 separately
    governs ``subprocess.decode`` errors=.
    """
    hits = []
    for i, line in enumerate(lines, 1):
        if line.strip().startswith("#"):
            continue
        if not re.search(r"\bopen\s*\(", line):
            continue
        if re.search(r"""['"](?:rb|wb|ab|r\+|b)['"]""", line):
            continue
        if "encoding=" in line:
            continue
        hits.append(i)
    return hits


# CP-008 rollout: enforced on files already migrated to longpath_io. Adding a
# file here turns on the check for it without failing legacy files globally.
CP008_ENFORCED = {"docs/system/workspace/scripts/quality/docs-migrate.py"}


def check_longpath_io(lines: list[str], rel: str = "") -> list[int]:
    """CP-008: direct Path I/O on enforced files must use the longpath helper."""
    if rel not in CP008_ENFORCED:
        return []
    return [i for i, line in enumerate(lines, 1)
            if "safe_io." not in line and "longpath_io." not in line
            and re.search(r"\.(read_text|write_text|exists)\(", line)]


CHECKS = (
    ("CP-001", check_temp),
    ("CP-002", check_pythonpath),
    ("CP-003", check_fcntl),
    ("CP-004", check_kill),
    ("CP-005", check_shell_exec),
    ("CP-006", check_decode),
    ("CP-008", check_longpath_io),
    # CP-007 (UTF-8 open) is a single-source CONTRACT rule with tests, but is
    # intentionally NOT in the active scan set: 36 legacy .py findings would
    # block every PR. Enabling it is tracked separately (no rule is weakened).
)



class DiffUnavailable(RuntimeError):
    """Raised when git diff fails — never degrade to 'nothing changed'."""


def changed_paths(project: Path, base: str, staged_only: bool = False) -> set[str]:
    """Changed paths from git. Fail-closed: a failed diff is an error, not ok.

    Rename detection uses -z + --name-status so the NEW path of R-status
    entries is used (old path no longer exists and would mask the violation).
    """
    import subprocess
    result: set[str] = set()
    if staged_only:
        arg_sets = [["diff", "--cached", "--name-status", "-z", "--diff-filter=ACMR"]]
    else:
        arg_sets = [["diff", "--name-status", "-z", f"{base}...HEAD"],
                    ["diff", "--cached", "--name-status", "-z", "--diff-filter=ACMR"]]
    for args in arg_sets:
        proc = subprocess.run(["git", "-C", str(project), *args],
                              capture_output=True)
        if proc.returncode != 0:
            detail = (proc.stderr or b"").decode("utf-8", errors="replace").strip()
            raise DiffUnavailable(f"git {' '.join(args[:3])} failed: {detail}")
        fields = [item for item in proc.stdout.split(b"\0") if item]
        idx = 0
        while idx < len(fields):
            status = fields[idx].decode("utf-8", errors="replace")
            if status.startswith("R"):
                # R-status records carry TWO paths: old then new.
                if idx + 2 >= len(fields):
                    raise DiffUnavailable("malformed rename record from git diff")
                result.add(fields[idx + 2].decode("utf-8", errors="replace"))
                idx += 3
            else:
                if idx + 1 >= len(fields):
                    raise DiffUnavailable("malformed diff record from git diff")
                result.add(fields[idx + 1].decode("utf-8", errors="replace"))
                idx += 2
    return result


def _allowed(line: str, rule: str) -> bool:
    """Rule-scoped opt-out: `# cpgate-allow CP-006` hides only that rule.

    A blanket bare `# cpgate-allow` is rejected so it cannot silently suppress
    every check on a line (the previous implementation blanked the whole line,
    which hid real violations such as CP-006 on an otherwise annotated line).
    """
    match = re.search(r"#\s*cpgate-allow(?:\s+([A-Z0-9-]+(?:\s+[A-Z0-9-]+)*))?", line)
    if not match:
        return False
    names = match.group(1)
    if not names:
        return False
    return rule in names.split()


def staged_lines(project: Path, rel: str) -> list[str] | None:
    """Read the staged blob (index), not the working tree."""
    import subprocess
    proc = subprocess.run(["git", "-C", str(project), "show", f":{rel}"],
                          capture_output=True)
    if proc.returncode != 0:
        return None
    return proc.stdout.decode("utf-8", errors="replace").splitlines()


def _scannable_rel(rel: str) -> bool:
    if any(part in EXCLUDED_PARTS for part in Path(rel).parts):
        return False
    name = Path(rel).name
    if name in EXCLUDED_NAMES:
        return False
    return Path(rel).suffix in {".py", ".sh"} or (
        rel.startswith("bin/") and "." not in name
    )


def scan(project: Path, only: set[str] | None = None,
         staged: bool = False) -> list[Finding]:
    findings: list[Finding] = []
    targets: list[tuple[str, list[str]]] = []
    if staged:
        for rel in sorted(changed_paths(project, "", staged_only=True)):
            if not _scannable_rel(rel):
                continue
            lines = staged_lines(project, rel)
            if lines is not None:
                targets.append((rel, lines))
    else:
        for path in iter_files(project):
            rel = path.relative_to(project).as_posix()
            if only is not None and rel not in only:
                continue
            targets.append((rel, read_lines(path)))
    for rel, lines in targets:
        for rule, check in CHECKS:
            hits = check(lines, rel) if rule == "CP-008" else check(lines)
            for line_no in hits:
                source = lines[line_no - 1] if line_no <= len(lines) else ""
                if _allowed(source, rule):
                    continue
                findings.append(Finding(rule, rel, line_no, source))
    return sorted(findings, key=lambda item: (item.path, item.line, item.rule))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project", required=True)
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--changed-only", action="store_true",
                        help="scan only paths changed vs --base (plus staged paths)")
    parser.add_argument("--staged", action="store_true",
                        help="scan staged index blobs only (pre-commit truth source)")
    parser.add_argument("--base", default="develop")
    args = parser.parse_args(argv)
    project = Path(args.project).resolve()
    if not project.is_dir():
        print(f"ERROR: project not found: {project}", file=sys.stderr)
        return 2
    if args.staged and args.changed_only:
        print("ERROR: --staged and --changed-only are mutually exclusive", file=sys.stderr)
        return 2
    try:
        only = changed_paths(project, args.base) if args.changed_only else None
        findings = scan(project, only, staged=args.staged)
    except DiffUnavailable as exc:
        # Fail closed: an unreadable diff must never become "no violations".
        print(f"ERROR: cannot establish changed paths: {exc}", file=sys.stderr)
        return 2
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
