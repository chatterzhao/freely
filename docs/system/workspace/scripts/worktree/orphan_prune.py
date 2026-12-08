#!/usr/bin/env python3
"""Audited cleanup for unregistered worktree residue.

A failed/interrupted `sync-tooling` can leave a directory under
`<project>-worktrees/` after the branch and git registration are gone. Such a
directory is invisible to `git worktree list` and to branch-centric `wt-close`,
so it survives forever. This module classifies only directories that carry the
raw key and contain nothing but tooling residue, then removes them behind an
explicit `--force --reason` (default is dry-run).

Kept as a helper instead of a new bin projection: `wt-close` remains the only
worktree-retirement entry point.
"""
from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
from dataclasses import dataclass, field
from pathlib import Path

ALLOWED_TOP_LEVEL = {".freely", ".githooks"}
RAW_KEY_RE = re.compile(r"(\d{8}T\d{4,6}Z|\d{8}-\d{4})")


def normalize_raw_key(raw_key: str) -> str:
    match = RAW_KEY_RE.search(raw_key or "")
    if not match:
        raise ValueError(f"cannot extract raw key from {raw_key!r}")
    return match.group(1)


def _canonical(path: Path) -> Path:
    try:
        return path.resolve()
    except OSError:
        return path.absolute()


def registered_worktrees(project_root: Path) -> set[Path]:
    result = subprocess.run(
        ["git", "-C", str(project_root), "worktree", "list", "--porcelain"],
        capture_output=True, text=True, errors="replace",
    )
    if result.returncode != 0:
        raise RuntimeError(f"git worktree list failed: {result.stderr.strip()}")
    paths: set[Path] = set()
    for line in result.stdout.splitlines():
        if line.startswith("worktree "):
            paths.add(_canonical(Path(line[len("worktree "):].strip())))
    return paths


@dataclass
class Candidate:
    path: Path
    status: str
    reason: str = ""
    files: list[str] = field(default_factory=list)

    @property
    def removable(self) -> bool:
        return self.status == "orphan"


def _relative_files(path: Path, limit: int = 40) -> list[str]:
    files: list[str] = []
    for child in sorted(path.rglob("*")):
        files.append(child.relative_to(path).as_posix())
        if len(files) >= limit:
            files.append("...")
            break
    return files


def classify(path: Path, key: str, registered: set[Path]) -> Candidate:
    name = path.name
    if key not in name:
        return Candidate(path, "foreign-key", f"directory name does not contain raw-{key}")
    if _canonical(path) in registered:
        return Candidate(path, "registered", "path is still a registered git worktree")
    if (path / ".git").exists():
        return Candidate(path, "has-git", "directory contains .git")
    entries = {child.name for child in path.iterdir()}
    unexpected = sorted(entries - ALLOWED_TOP_LEVEL)
    if unexpected:
        return Candidate(
            path, "business-files",
            "unexpected top-level entries: " + ", ".join(unexpected),
            _relative_files(path),
        )
    return Candidate(path, "orphan", "only .freely/.githooks tooling residue", _relative_files(path))


def discover(worktrees_root: Path, key: str, registered: set[Path]) -> list[Candidate]:
    if not worktrees_root.is_dir():
        return []
    return [
        classify(path, key, registered)
        for path in sorted(worktrees_root.iterdir())
        if path.is_dir() and key in path.name
    ]


def apply(candidates: list[Candidate], *, force: bool, reason: str, dry_run: bool) -> int:
    removed = 0
    refused = 0
    for candidate in candidates:
        label = f"{candidate.path} [{candidate.status}]"
        if not candidate.removable:
            refused += 1
            print(f"prune: refused {label}: {candidate.reason}")
            continue
        if dry_run or not force:
            print(f"prune: DRY-RUN would remove {label}: {candidate.reason}")
            for item in candidate.files:
                print(f"prune:   - {item}")
            continue
        if not reason.strip():
            print("prune: refusing --force without --reason", file=sys.stderr)
            return 2
        shutil.rmtree(candidate.path)
        removed += 1
        print(f"prune: removed {label}: {reason.strip()}")
    if force and not dry_run:
        print(f"prune: removed={removed} refused={refused}")
        return 0 if refused == 0 else 1
    print(f"prune: dry-run candidates={len(candidates)} removable={sum(c.removable for c in candidates)}")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="audited orphan worktree prune")
    parser.add_argument("--project", default=".")
    parser.add_argument("--worktrees-root", default="")
    parser.add_argument("--raw-key", required=True)
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--force", action="store_true")
    parser.add_argument("--reason", default="")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)

    try:
        key = normalize_raw_key(args.raw_key)
        project_root = Path(args.project).resolve()
        worktrees_root = Path(args.worktrees_root).resolve() if args.worktrees_root else Path(f"{project_root}-worktrees")
        registered = registered_worktrees(project_root)
    except (ValueError, RuntimeError) as error:
        print(f"prune: {error}", file=sys.stderr)
        return 1

    candidates = discover(worktrees_root, key, registered)
    if args.json:
        print(json.dumps({
            "key": key,
            "worktrees_root": str(worktrees_root),
            "candidates": [
                {"path": str(c.path), "status": c.status,
                 "reason": c.reason, "files": c.files}
                for c in candidates
            ],
        }, ensure_ascii=False, indent=2))
        return 0

    print(f"prune: raw={key} worktrees_root={worktrees_root}")
    if not candidates:
        print(f"prune: no directory carries raw-{key}")
        return 0
    if args.force and not args.reason.strip():
        print("prune: --force requires --reason", file=sys.stderr)
        return 2
    return apply(
        candidates,
        force=args.force,
        reason=args.reason,
        dry_run=args.dry_run or not args.force,
    )


if __name__ == "__main__":
    raise SystemExit(main())
