#!/usr/bin/env python3
"""RED/GREEN for raw-20261210T082831Z.

ACP binary discovery/download must not depend on the final adapter decision.
In default init, adapter resolution yields `direct`, so a setup call nested
inside `if [[ "$tool_adapter" == "acp" ]]` never runs and FREELY_ACP_*_BIN stay
empty. The SDK preflight may stay ACP-only; binary setup must be unconditional.
"""
from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[6]
FREELY = ROOT / "docs/system/workspace/scripts/runtime/freely"


def _acp_guard_block(source: str) -> tuple[str, str]:
    start = source.index("# ACP SDK pre-flight check")
    if_line = source.index('if [[ "$tool_adapter" == "acp" ]]; then', start)
    end = source.index("\n  fi\n", if_line) + len("\n  fi\n")
    return source[if_line:end], source[end:end + 1400]


def main() -> None:
    source = FREELY.read_text(encoding="utf-8")
    guard, after = _acp_guard_block(source)

    assert "from acp import Agent" in guard, "SDK preflight lost from ACP guard"
    assert "_init_acp_tool_setup" not in guard, (
        "ACP binary setup is still gated by adapter==acp; default init resolves "
        "direct and never discovers/downloads ACP binaries"
    )
    assert "_init_acp_tool_setup" in after, (
        "ACP binary setup must run unconditionally right after the ACP guard"
    )
    # Sanity: the default adapter path still resolves direct (no regression
    # in policy resolution), but setup is no longer tied to it.
    assert "tool_default_adapter_for_runtime()" in source

    print("OK_SDK_GUARD_PRESERVED")
    print("OK_BINARY_SETUP_DECOUPLED")
    print("OK_DEFAULT_POLICY_UNCHANGED")


if __name__ == "__main__":
    main()
