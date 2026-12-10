#!/usr/bin/env python3
"""Controlled repair of a stale absolute PROJECT_ROOT after project relocation.

Reads the project's config.toml (via --config). If PROJECT_ROOT points to a
non-existent directory and --project resolves to a valid Freely project,
rewrite PROJECT_ROOT through freely_config.py's single upsert channel and
append an audit record. Healthy configs are a strict no-op; a missing or
invalid candidate is reported as `failed` without writing anything.

Output markers: `noop`, `repaired:<abs-path>`, `failed:<reason>`.
"""
from __future__ import annotations

import argparse
import datetime
import json
import pathlib
import subprocess
import sys

try:
    import tomllib
except ModuleNotFoundError:  # pragma: no cover - guarded by bin/freely preflight
    print("failed:python-tomllib-required", file=sys.stderr)
    sys.exit(2)


def _read_configured_root(cfg: pathlib.Path) -> str:
    with cfg.open("rb") as fh:
        data = tomllib.load(fh)
    root = data.get("PROJECT_ROOT")
    return str(root) if root else ""


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project", required=True, help="Resolved project directory (repair candidate)")
    parser.add_argument("--config", "--configured-root", dest="config", required=True,
                        help="Path to the project's .freely/config.toml")
    args = parser.parse_args()

    cfg = pathlib.Path(args.config).resolve()
    if not cfg.is_file():
        print("failed:config-missing")
        return 0

    configured_root = _read_configured_root(cfg)
    if not configured_root:
        print("failed:project-root-unset")
        return 0

    # Healthy config: never touch anything.
    if pathlib.Path(configured_root).is_dir():
        print("noop")
        return 0

    candidate = pathlib.Path(args.project).resolve()
    candidate_cfg = candidate / ".freely" / "config.toml"
    if not candidate_cfg.is_file():
        print("failed:no-valid-candidate")
        return 0
    if str(candidate) == str(pathlib.Path(configured_root).resolve()):
        print("noop")
        return 0

    upsert = pathlib.Path(__file__).resolve().parent / "freely_config.py"
    proc = subprocess.run(
        [sys.executable, str(upsert), "upsert", "--project", str(candidate),
         "--key", "PROJECT_ROOT", "--value", str(candidate)],
        capture_output=True,
        text=True,
    )
    if proc.returncode != 0:
        print(f"failed:upsert-error:{proc.stderr.strip()[:200]}")
        return 0

    run_dir = candidate / ".freely" / "run"
    run_dir.mkdir(parents=True, exist_ok=True)
    record = {
        "timestamp": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z"),
        "reason": "project_relocation",
        "from": configured_root,
        "to": str(candidate),
        "config": str(cfg),
    }
    with (run_dir / "project-root-repair-audit.jsonl").open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(record, ensure_ascii=False) + "\n")

    print(f"repaired:{candidate}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
