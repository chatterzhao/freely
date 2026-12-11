#!/usr/bin/env python3
"""AT-001/AT-002 (raw-20261210T081913Z): package-runtime-file-parity must
detect runtime-referenced files in docs/system/workspace/tools/ subdir.

Baseline (unfixed) fails: checker only looks at top-level files.
"""
import importlib.util
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[6]
CHECKER = ROOT / "docs" / "system" / "workspace" / "scripts" / "quality" / "package-runtime-file-parity.py"
spec = importlib.util.spec_from_file_location("pkg_parity_tools", str(CHECKER))
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)

REL = "docs/system/workspace/tools/tool-registry.toml"
ALLOW = ROOT / "docs" / "system" / "workspace" / "package-allowlist.txt"


def main() -> int:
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        ws = root / "docs" / "system" / "workspace"
        (ws / "tools").mkdir(parents=True)
        (root / "bin").mkdir()
        (ws / "tools" / "tool-registry.toml").write_text("[tool]\n", encoding="utf-8")
        (root / "bin" / "consumer.sh").write_text(
            "# runtime reference\nregistry=" + REL + "\n", encoding="utf-8")
        # allowlist without tools/ -> must be flagged
        (ws / "package-allowlist.txt").write_text("bin/\ncontracts/\n", encoding="utf-8")
        _, undeclared, _ = mod.check(root)
        assert REL in undeclared, ("tools file must be flagged undeclared", undeclared)
        # now declare tools/ -> no longer undeclared
        (ws / "package-allowlist.txt").write_text(
            "bin/\ndocs/system/workspace/tools/\n", encoding="utf-8")
        _, undeclared, _ = mod.check(root)
        assert REL not in undeclared, ("declared tools file must pass", undeclared)

    # Real project must be ok after the fix.
    real_ref, real_undeclared, _ = mod.check(ROOT)
    assert not real_undeclared, ("real project has undeclared runtime files", real_undeclared)
    assert REL in real_ref, ("real project must detect tools registry reference", real_ref)
    print("all package tools parity assertions passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
