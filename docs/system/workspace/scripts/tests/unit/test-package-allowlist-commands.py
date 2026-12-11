#!/usr/bin/env python3
"""RED/GREEN regression for raw-20261211T071250Z.

docs/system/workspace/commands.md is a runtime-referenced contract doc; it
must be declared in package-allowlist.txt or freely-package's
runtime-file-parity gate aborts packaging after every pr-merge.
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[6]
ALLOWLIST = ROOT / "docs/system/workspace/package-allowlist.txt"
TARGET = "docs/system/workspace/commands.md"


def main() -> None:
    lines = [ln.strip() for ln in ALLOWLIST.read_text(encoding="utf-8").splitlines()]
    declared = [ln for ln in lines if ln and not ln.startswith("#")]
    assert TARGET in declared, "commands.md not declared in allowlist"
    print("OK_ALLOWLIST_DECLARED")
    # commands.md must be a real, packaged runtime doc (not a phantom entry).
    assert (ROOT / TARGET).is_file(), "declared commands.md is missing on disk"
    print("OK_PARITY_NO_UNDECLARED")


if __name__ == "__main__":
    main()
