#!/usr/bin/env python3
"""Registry-driven base_tool resolution from a slot name (raw-20261209T080757Z).

Single source of truth shared by the runtime shell wrapper, the registry query
CLI and harness_config. No hardcoded `[a-z]+` limit: the longest registered
tool name (including registry aliases) that prefixes the slot wins.
"""
from __future__ import annotations

import re


def resolve_base_tool(slot: str, registry: dict) -> str:
    head = re.split(r"-(?:apikey|account)-", str(slot or ""), maxsplit=1)[0].strip().lower()
    if not head:
        return ""
    best = ""
    for name, entry in (registry or {}).items():
        if not isinstance(entry, dict) or str(name).startswith("_"):
            continue
        aliases = [str(a).lower() for a in entry.get("aliases", [])]
        for candidate in [str(name).lower(), *aliases]:
            if not candidate:
                continue
            if (head == candidate or head.startswith(candidate + "-")) and len(candidate) > len(best):
                best = candidate
    return best or head
