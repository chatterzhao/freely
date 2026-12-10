#!/usr/bin/env python3
"""Pre-test for raw-20261210T133005Z.

config.toml may cache the binary path of ANY ACP tool as FREELY_ACP_<TOOL>_BIN
(runtime derives the key dynamically in runtime/freely). The config schema
validator must accept that pattern instead of rejecting it as an unknown key.

RED on baseline: FREELY_ACP_HWCLOUD_BIN is reported as `unknown key`.
GREEN after fix: the dynamic key validates (as str) while truly unknown keys
and type mismatches on built-in ACP bin keys still fail closed.

Usage:
  python3 test-config-schema-dynamic-acp-bin.py [--source-dir DIR] [--json]
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
DEFAULT_SOURCE = HERE.parents[4]  # tests -> scripts -> workspace -> system -> docs -> root
VALIDATOR_REL = Path("docs/system/workspace/scripts/quality/config_schema.py")
SCHEMA_REL = Path("contracts/config/schema.yaml")

results: list[tuple[str, bool, str]] = []


def check(name: str, ok: bool, detail: str = "") -> None:
    results.append((name, bool(ok), detail))


def base_config(root: Path) -> str:
    return "\n".join([
        f'PROJECT_ROOT = "{root}"',
        f'INTENT_FILE = "{root}/docs/PROJECT_INTENT.md"',
        f'CONSTITUTION_FILE = "{root}/docs/CONSTITUTION.md"',
        f'FREELY_HOME = "{root}"',
        "FREELY_REPO_PLATFORMS = \"gitee,github\"",
        "",
    ])


def run_validator(validator: Path, schema: Path, root: Path, body: str):
    (root / ".freely").mkdir(parents=True, exist_ok=True)
    (root / ".freely" / "config.toml").write_text(body, encoding="utf-8")
    return subprocess.run(
        [sys.executable, str(validator), "--project", str(root), "--schema", str(schema)],
        cwd=str(DEFAULT_SOURCE), capture_output=True, text=True, timeout=60,
    )


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--source-dir", default=str(DEFAULT_SOURCE))
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()
    src = Path(args.source_dir).resolve()
    validator = src / VALIDATOR_REL
    schema = src / SCHEMA_REL

    check("T0 validator exists", validator.is_file(), str(validator))
    check("T0b schema exists", schema.is_file(), str(schema))
    if not validator.is_file() or not schema.is_file():
        return report(args.json)

    with tempfile.TemporaryDirectory(prefix="cfg-schema-acp-bin-") as td:
        root = Path(td)

        # T1: dynamic custom-tool bin key must validate (no unknown key).
        r1 = run_validator(validator, schema, root,
                           base_config(root) + 'FREELY_ACP_HWCLOUD_BIN = "/root/.freely/bin/hwcloud-acp"\n')
        o1 = r1.stdout + r1.stderr
        check("T1 dynamic FREELY_ACP_HWCLOUD_BIN accepted",
              r1.returncode == 0 and "unknown key" not in o1.lower()
              and "config_schema: ok" in o1.lower(),
              f"rc={r1.returncode} out={o1.strip()[:300]}")

        # T2: a non-matching unknown key is still rejected (fail-closed).
        r2 = run_validator(validator, schema, root,
                           base_config(root) + 'FREELY_ACP_HWCLOUD_FOO = "x"\n')
        o2 = r2.stdout + r2.stderr
        check("T2 unknown key still rejected",
              r2.returncode == 1 and "unknown key" in o2.lower()
              and "FREELY_ACP_HWCLOUD_FOO" in o2,
              f"rc={r2.returncode} out={o2.strip()[:300]}")

        # T3: built-in ACP bin key with a wrong type is still detected.
        r3 = run_validator(validator, schema, root,
                           base_config(root) + 'FREELY_ACP_CLAUDE_BIN = 123\n')
        o3 = r3.stdout + r3.stderr
        check("T3 built-in ACP bin type mismatch detected",
              r3.returncode == 1 and "FREELY_ACP_CLAUDE_BIN" in o3 and "expected str" in o3,
              f"rc={r3.returncode} out={o3.strip()[:300]}")

        # T4: dynamic key with a wrong type is detected too.
        r4 = run_validator(validator, schema, root,
                           base_config(root) + 'FREELY_ACP_HWCLOUD_BIN = 456\n')
        o4 = r4.stdout + r4.stderr
        check("T4 dynamic ACP bin type mismatch detected",
              r4.returncode == 1 and "FREELY_ACP_HWCLOUD_BIN" in o4 and "expected str" in o4,
              f"rc={r4.returncode} out={o4.strip()[:300]}")

    return report(args.json)


def report(as_json: bool) -> int:
    passed = sum(1 for _, ok, _ in results if ok)
    if as_json:
        print(json.dumps({"passed": passed, "total": len(results),
                          "checks": [{"name": n, "ok": ok, "detail": d} for n, ok, d in results]},
                         ensure_ascii=False, indent=2))
    else:
        for n, ok, d in results:
            print(f"[{'PASS' if ok else 'FAIL'}] {n}" + (f" -- {d}" if d and not ok else ""))
        print(f"\n{passed}/{len(results)} passed")
    return 0 if passed == len(results) else 1


if __name__ == "__main__":
    sys.exit(main())
