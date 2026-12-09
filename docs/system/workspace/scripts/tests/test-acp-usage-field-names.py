#!/usr/bin/env python3
"""AT-001..004 — raw-20261209T080930Z / Gitee IL1N4M (ACP usage 字段命名兼容).

The ACP `session/prompt` result carries a `usage` object, but its key naming is
not standardized: snake_case (Anthropic), OpenAI aliases (`prompt_tokens`...)
and camelCase (qoder: `inputTokens`/`totalTokens`/`cachedReadTokens`/
`modelContextWindow`) all exist in the wild. Before this fix only the first two
families were read, so camelCase tools silently reported zero context usage and
session rotation by context ratio never triggered.

Layers under test (no real ACP server, no network):
  * acp_usage.normalize_usage(): single naming source for all families (AT-001),
    legacy families + zero-usage fallback unchanged (AT-003).
  * acp-bridge.AcpBridge._track_context_ratio(): camelCase usage still writes the
    context-ratio marker file (AT-002, behavior via a fake bridge object).
  * acp-bridge.py / run-acp-prompt.py wiring: both read usage through the shared
    normalizer instead of hardcoded snake_case keys (AT-004, static).

Run:
  python3 test-acp-usage-field-names.py [--source-dir DIR]
Exit 0 iff zero failures; prints "SUMMARY: N ok, M failed".
"""
import importlib.util
import os
import sys
import tempfile
from pathlib import Path

PASS = 0
FAIL = 0

DEFAULT_SRC = str(Path(__file__).resolve().parent.parent / "runtime")


def ok(name, cond, detail=""):
    global PASS, FAIL
    if cond:
        PASS += 1
        print(f"[PASS] {name}" + (f" — {detail}" if detail else ""))
    else:
        FAIL += 1
        print(f"[FAIL] {name}" + (f" — {detail}" if detail else ""))


def load_module(name, src_dir, filename):
    path = Path(src_dir) / filename
    spec = importlib.util.spec_from_file_location(name, str(path))
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def check_camel_case(usage_mod):
    """AT-001: camelCase usage maps to canonical keys; total derived if absent."""
    full = usage_mod.normalize_usage({
        "inputTokens": 120,
        "outputTokens": 30,
        "totalTokens": 150,
        "cachedReadTokens": 40,
        "cachedWriteTokens": 10,
        "modelContextWindow": 200000,
    })
    ok("AT-001 totalTokens", full.get("total_tokens") == 150, str(full.get("total_tokens")))
    ok("AT-001 inputTokens", full.get("input_tokens") == 120, str(full.get("input_tokens")))
    ok("AT-001 outputTokens", full.get("output_tokens") == 30, str(full.get("output_tokens")))
    ok("AT-001 cachedReadTokens", full.get("cache_read_input_tokens") == 40,
       str(full.get("cache_read_input_tokens")))
    ok("AT-001 cachedWriteTokens", full.get("cache_creation_input_tokens") == 10,
       str(full.get("cache_creation_input_tokens")))
    ok("AT-001 modelContextWindow", full.get("model_context_window") == 200000,
       str(full.get("model_context_window")))

    no_total = usage_mod.normalize_usage({"inputTokens": 120, "outputTokens": 30})
    ok("AT-001 total derived from input+output when missing",
       no_total.get("total_tokens") == 150, str(no_total.get("total_tokens")))

    zeros = usage_mod.normalize_usage({
        "inputTokens": 0, "outputTokens": 0, "totalTokens": 0,
        "cachedReadTokens": 0, "cachedWriteTokens": 0,
    })
    ok("AT-001 all-zero camelCase stays zero (no crash)",
       all(zeros.get(k) == 0 for k in (
           "input_tokens", "output_tokens", "total_tokens",
           "cache_read_input_tokens", "cache_creation_input_tokens")))


def check_legacy_and_fallback(usage_mod):
    """AT-003: snake_case / OpenAI aliases keep working; empty usage stays empty."""
    snake = usage_mod.normalize_usage({
        "input_tokens": 1000, "output_tokens": 200, "total_tokens": 1234,
        "cache_read_input_tokens": 7, "cache_creation_input_tokens": 3,
        "model_context_window": 10000,
    })
    ok("AT-003 snake_case total", snake.get("total_tokens") == 1234)
    ok("AT-003 snake_case input", snake.get("input_tokens") == 1000)
    ok("AT-003 snake_case cache read", snake.get("cache_read_input_tokens") == 7)
    ok("AT-003 snake_case cache write", snake.get("cache_creation_input_tokens") == 3)
    ok("AT-003 snake_case context window", snake.get("model_context_window") == 10000)

    openai = usage_mod.normalize_usage({
        "prompt_tokens": 11, "completion_tokens": 5,
        "prompt_cache_hit_tokens": 2, "prompt_cache_miss_tokens": 1,
    })
    ok("AT-003 openai input", openai.get("input_tokens") == 11)
    ok("AT-003 openai output", openai.get("output_tokens") == 5)
    ok("AT-003 openai cache hit", openai.get("cache_read_input_tokens") == 2)
    ok("AT-003 openai cache miss", openai.get("cache_creation_input_tokens") == 1)
    ok("AT-003 openai total derived", openai.get("total_tokens") == 16)

    empty = usage_mod.normalize_usage({})
    ok("AT-003 empty usage → zeros", all(v == 0 for v in empty.values()), str(empty))


def check_bridge_ratio(src_dir, usage_mod):
    """AT-002: AcpBridge._track_context_ratio writes the marker for camelCase usage."""
    bridge_mod = load_module("acp_bridge_at002", src_dir, "acp-bridge.py")

    class FakeBridge:
        def __init__(self, project):
            self.project = project
            self.logs = []

        def log(self, message):
            self.logs.append(str(message))

    with tempfile.TemporaryDirectory() as tmp:
        fake = FakeBridge(tmp)
        bridge_mod.AcpBridge._track_context_ratio(fake, {
            "usage": {
                "inputTokens": 1000,
                "outputTokens": 500,
                "totalTokens": 1500,
                "modelContextWindow": 10000,
            }
        })
        marker = Path(tmp) / ".freely" / "run" / "bridge-context-ratio.txt"
        ok("AT-002 ratio marker written for camelCase usage", marker.is_file())
        if marker.is_file():
            value = marker.read_text(encoding="utf-8").strip()
            ok("AT-002 ratio value = 0.1500", value == "0.1500", value)
        else:
            ok("AT-002 ratio value = 0.1500", False, "marker missing")


def check_wiring(src_dir):
    """AT-004: both runtime readers use the shared normalizer, not hardcoded keys."""
    bridge_src = (Path(src_dir) / "acp-bridge.py").read_text(encoding="utf-8")
    client_src = (Path(src_dir) / "run-acp-prompt.py").read_text(encoding="utf-8")
    try:
        usage_src = (Path(src_dir) / "acp_usage.py").read_text(encoding="utf-8")
    except OSError:
        usage_src = ""

    ok("AT-004 acp_usage.py is the declared single source",
       "def normalize_usage" in usage_src)
    ok("AT-004 bridge imports normalize_usage",
       "from acp_usage import normalize_usage" in bridge_src)
    ok("AT-004 client imports normalize_usage",
       "from acp_usage import normalize_usage" in client_src)
    ok("AT-004 bridge calls normalize_usage", "normalize_usage(" in bridge_src)
    ok("AT-004 client calls normalize_usage", "normalize_usage(" in client_src)
    ok("AT-004 bridge no longer hardcodes usage.get(\"total_tokens\")",
       'usage.get("total_tokens")' not in bridge_src)
    ok("AT-004 client no longer hardcodes prompt_cache_hit_tokens fallback",
       'usage.get("prompt_cache_hit_tokens")' not in client_src)
    ok("AT-004 client no longer hardcodes cache_read_input_tokens fallback",
       'usage.get("cache_read_input_tokens")' not in client_src)


def main(argv):
    src_dir = DEFAULT_SRC
    only = ""
    rest = []
    i = 0
    while i < len(argv):
        if argv[i] == "--source-dir" and i + 1 < len(argv):
            src_dir = argv[i + 1]
            i += 2
            continue
        if argv[i] == "--only" and i + 1 < len(argv):
            only = argv[i + 1].lower()
            i += 2
            continue
        rest.append(argv[i])
        i += 1
    if rest or only not in ("", "at001", "at002", "at003", "at004"):
        print(f"usage: {sys.argv[0]} [--source-dir DIR] [--only at001|at002|at003|at004]",
              file=sys.stderr)
        return 2

    if src_dir not in sys.path:
        sys.path.insert(0, src_dir)
    print(f"raw-20261209T080930Z source-dir: {src_dir} only={only or 'all'}")

    usage_mod = None
    if only in ("", "at001", "at002", "at003"):
        try:
            usage_mod = load_module("acp_usage_at", src_dir, "acp_usage.py")
        except (FileNotFoundError, ModuleNotFoundError, ImportError) as exc:
            ok("AT-001 acp_usage.py exists", False, f"{type(exc).__name__}: {exc}")

    if only in ("", "at001"):
        if usage_mod is not None:
            check_camel_case(usage_mod)
        else:
            ok("AT-001 camelCase mapping", False, "normalizer module missing")
    if only in ("", "at003"):
        if usage_mod is not None:
            check_legacy_and_fallback(usage_mod)
        else:
            ok("AT-003 legacy regression", False, "normalizer module missing")
    if only in ("", "at002"):
        if usage_mod is not None:
            check_bridge_ratio(src_dir, usage_mod)
        else:
            ok("AT-002 bridge ratio write", False, "normalizer module missing")
    if only in ("", "at004"):
        check_wiring(src_dir)

    print(f"SUMMARY: {PASS} ok, {FAIL} failed")
    return 0 if FAIL == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
