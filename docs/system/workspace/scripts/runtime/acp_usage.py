#!/usr/bin/env python3
"""acp_usage.py — single source of truth for ACP `usage` field naming.

ACP does not standardize the `usage` object returned by `session/prompt`.
Real tools return at least three naming families:

  * snake_case (Anthropic):   input_tokens / cache_read_input_tokens / ...
  * OpenAI aliases:           prompt_tokens / completion_tokens / prompt_cache_hit_tokens
  * camelCase (qoder etc.):   inputTokens / totalTokens / cachedReadTokens / modelContextWindow

Before raw-20261209T080930Z each reader (`acp-bridge._track_context_ratio` and
`run-acp-prompt.send_prompt`) hardcoded its own subset, so camelCase tools
silently reported zero usage: the context-ratio marker was never written and
`[CACHE]` evidence was all zeros, disabling context-window based session
rotation.

This module is the ONE place that maps those families to canonical keys. Both
readers import it; do not re-introduce per-call-site alias tables.
"""

from __future__ import annotations

from typing import Any, Mapping

# Canonical keys returned by normalize_usage(). Consumers read only these.
CANONICAL_FIELDS = (
    "input_tokens",
    "output_tokens",
    "total_tokens",
    "cache_read_input_tokens",
    "cache_creation_input_tokens",
    "model_context_window",
)

# Alias order = precedence. The first non-zero value wins, preserving the
# legacy "Anthropic first, then OpenAI" preference used before this module.
USAGE_ALIASES = {
    "input_tokens": ("input_tokens", "inputTokens", "prompt_tokens", "promptTokens"),
    "output_tokens": ("output_tokens", "outputTokens", "completion_tokens", "completionTokens"),
    "total_tokens": ("total_tokens", "totalTokens", "total"),
    "cache_read_input_tokens": (
        "cache_read_input_tokens",
        "cacheReadInputTokens",
        "cachedReadTokens",
        "prompt_cache_hit_tokens",
        "promptCacheHitTokens",
    ),
    "cache_creation_input_tokens": (
        "cache_creation_input_tokens",
        "cacheCreationInputTokens",
        "cachedWriteTokens",
        "prompt_cache_miss_tokens",
        "promptCacheMissTokens",
    ),
    "model_context_window": (
        "model_context_window",
        "modelContextWindow",
        "contextWindow",
        "context_window",
    ),
}


def _as_int(value: Any) -> int:
    """Best-effort non-negative integer. Never raises on unknown payloads."""
    if isinstance(value, bool):
        return 0
    if isinstance(value, int):
        return value if value > 0 else 0
    if isinstance(value, float):
        return int(value) if value > 0 else 0
    if isinstance(value, str):
        try:
            parsed = int(value.strip())
        except (TypeError, ValueError):
            return 0
        return parsed if parsed > 0 else 0
    return 0


def get_usage_int(usage: Mapping[str, Any] | None, canonical_field: str) -> int:
    """First non-zero alias value for a canonical field (0 when absent)."""
    if not isinstance(usage, Mapping):
        return 0
    for alias in USAGE_ALIASES.get(canonical_field, (canonical_field,)):
        value = _as_int(usage.get(alias))
        if value > 0:
            return value
    return 0


def normalize_usage(usage: Mapping[str, Any] | None) -> dict:
    """Map any known naming family to the canonical keys.

    `total_tokens` is derived from input+output when the tool omits it (camelCase
    tools often report only per-direction counters). Every canonical key is
    always present as an int, so consumers can compare/arithmetic without None
    checks and keep their existing "no usage → 0" fallback semantics.
    """
    normalized = {field: 0 for field in CANONICAL_FIELDS}
    if not isinstance(usage, Mapping):
        return normalized
    for field in CANONICAL_FIELDS:
        normalized[field] = get_usage_int(usage, field)
    if normalized["total_tokens"] <= 0:
        derived = normalized["input_tokens"] + normalized["output_tokens"]
        if derived > 0:
            normalized["total_tokens"] = derived
    return normalized
