#!/usr/bin/env python3
"""Unit test — raw-20261210T082916Z: upsert_config_toml must preserve the
annotated template's comments instead of rewriting the whole file."""
from __future__ import annotations

import importlib.util
import tempfile
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[6]
MODULE = ROOT / "docs/system/workspace/scripts/runtime/freely_config.py"

PASS = 0
FAIL = 0


def check(name: str, cond: bool, detail: str = "") -> None:
    global PASS, FAIL
    if cond:
        PASS += 1
        print(f"[ok] {name}")
    else:
        FAIL += 1
        print(f"[FAIL] {name}" + (f" — {detail}" if detail else ""))


def main() -> int:
    spec = importlib.util.spec_from_file_location("fc", MODULE)
    mod = importlib.util.module_from_spec(spec)
    assert spec and spec.loader
    spec.loader.exec_module(mod)

    original = (
        "# header comment\n"
        "FREELY_REPO_PLATFORMS = \"gitee\"\n"
        "# role section\n"
        "FREELY_PRIMARY_PLATFORM = \"gitee\"\n"
        "\n"
        "# trailing comment\n"
    )
    with tempfile.TemporaryDirectory() as td:
        project = Path(td)
        (project / ".freely").mkdir()
        cfg = project / ".freely" / "config.toml"
        cfg.write_text(original, encoding="utf-8")

        mod.upsert_config_toml(str(project), "FREELY_INTAKE_PLATFORMS", "github")
        out = cfg.read_text(encoding="utf-8")

        check("header comment preserved", "# header comment" in out)
        check("role comment preserved", "# role section" in out)
        check("trailing comment preserved", "# trailing comment" in out)
        data = tomllib.loads(out)
        check("new key written", data.get("FREELY_INTAKE_PLATFORMS") == "github")
        check("existing values unchanged", data.get("FREELY_REPO_PLATFORMS") == "gitee")

    print(f"SUMMARY: {PASS} ok, {FAIL} failed")
    return 0 if FAIL == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
