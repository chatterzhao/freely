#!/usr/bin/env python3
"""Regression: daemon stop base-tool derivation is safe under `set -u`.

raw-20261207T034257Z: `local _stop_base_tool="${AGENT_AI_TOOL%%-*}"` expanded
an unset AGENT_AI_TOOL and aborted `freely daemon stop` with an unbound
variable error. The fix initializes from `${AGENT_AI_TOOL:-}` before deriving
the base tool name.
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[5]
src = (ROOT / "docs/system/workspace/scripts/runtime/freely").read_text(encoding="utf-8")

init = '_stop_base_tool="${AGENT_AI_TOOL:-}"'
derive = '_stop_base_tool="${_stop_base_tool%%-*}"'
i_init = src.find(init)
i_derive = src.find(derive, i_init + 1) if i_init >= 0 else -1
ok = i_init >= 0 and i_derive > i_init
print(f"  [{'ok' if ok else 'FAIL'}] AT-001 base tool initialized before derivation")
print(f"SUMMARY: {1 if ok else 0} ok, {0 if ok else 1} failed")
sys.exit(0 if ok else 1)
