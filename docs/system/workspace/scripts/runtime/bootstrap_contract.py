#!/usr/bin/env python3
from __future__ import annotations

import argparse
import os
from pathlib import Path, PurePosixPath, PureWindowsPath
import re
import shutil
import sys


def is_supported_absolute_path(value: str | os.PathLike[str]) -> bool:
    text = os.fspath(value)
    return PurePosixPath(text).is_absolute() or PureWindowsPath(text).is_absolute()


def canonical_path(value: str | os.PathLike[str]) -> Path:
    text = os.fspath(value)
    if os.name == "nt":
        match = re.match(r"^/([A-Za-z])/(.*)$", text)
        if match:
            text = f"{match.group(1).upper()}:/{match.group(2)}"
    return Path(text).expanduser().resolve(strict=False)


def output_within_versions(home: str | os.PathLike[str], output: str | os.PathLike[str]) -> bool:
    versions_root = canonical_path(home) / "versions"
    try:
        canonical_path(output).relative_to(versions_root)
    except ValueError:
        return False
    return True


def symlink_failure_guidance(exc: OSError) -> str:
    winerror = getattr(exc, "winerror", None)
    message = str(exc).lower()
    if os.name == "nt" and (winerror == 1314 or "winerror 1314" in message or "privilege" in message):
        return (
            "Windows symlink creation is not permitted. Enable Developer Mode "
            "(Settings > Privacy & security > For developers > Developer Mode) "
            "or run in an elevated shell, then retry. Freely will not silently "
            "copy agent-table.toml because that would break its single-source-of-truth semantics."
        )
    return f"Unable to create required symlink: {exc}"


def windows_bash_executable() -> str:
    explicit = os.environ.get("FREELY_WINDOWS_BASH")
    if explicit and Path(explicit).is_file():
        return explicit
    for entry in os.environ.get("PATH", "").split(os.pathsep):
        for relative in ("bin/bash.exe", "usr/bin/bash.exe"):
            candidate = Path(entry) / relative
            if candidate.is_file():
                return str(candidate)
    return shutil.which("bash") or "bash"


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", choices=("canonical", "check-output"))
    parser.add_argument("value")
    parser.add_argument("--home")
    args = parser.parse_args()
    if args.mode == "canonical":
        print(canonical_path(args.value).as_posix())
        return 0
    if not args.home:
        parser.error("--home is required for check-output")
    if not output_within_versions(args.home, args.value):
        print(f"refusing output outside versions root: {args.value}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
