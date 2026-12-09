#!/usr/bin/env python3
"""AT-001..AT-006 — raw-20261130T100418Z / I-20261130T100418Z-A.

Pin the invariant that every user-facing ``*.example`` file stays in sync with
the runtime truth it projects:

  config.toml.example     -> contracts/config/schema.yaml
  AGENTS.md.example       -> AGENTS.md
  ai-auth/*                -> runtime/ai-cli alias + slot config generation
  zshrc-aliases.example    -> runtime/ai-cli:1445-1454
  .env.example             -> retired mechanism (TOML-only, no config.env)

SAFETY: this test reads ONLY repository files and files it creates itself in a
temporary directory. It never reads ~/.ai-auth/, ~/.codex/ or ~/.claude/ real
credentials; example values are placeholders.

Usage:
  python3 test-example-runtime-parity.py [--check <name>] [--source-dir <root>]

Exit 0 iff all requested checks pass; prints "SUMMARY: N ok, M failed".
"""
from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parents[4]
SRC = PROJECT
for _i, _arg in enumerate(sys.argv):
    if _arg == "--source-dir" and _i + 1 < len(sys.argv):
        SRC = Path(sys.argv[_i + 1]).resolve()

CHECKS = ("config-keys", "guidance", "agents", "ai-auth", "e2e-config", "wired")
requested = []
for _i, _arg in enumerate(sys.argv):
    if _arg == "--check" and _i + 1 < len(sys.argv):
        requested.append(sys.argv[_i + 1])
if not requested:
    requested = list(CHECKS)

results: list[tuple[str, bool, str]] = []


def report(name: str, ok: bool, message: str) -> None:
    results.append((name, ok, message))
    print(f"[{name}] {'ok' if ok else 'FAIL'} — {message}")


def read(rel: str) -> str:
    return (SRC / rel).read_text(encoding="utf-8", errors="replace")


# ── AT-001: config.toml.example key parity with schema ───────────────────
def check_config_keys() -> None:
    schema = json.loads(read("contracts/config/schema.yaml"))
    schema_keys = set(schema["keys"])
    for section in schema.get("sections", {}).values():
        schema_keys |= set(section["keys"])

    def example_keys(text: str) -> set[str]:
        keys: set[str] = set()
        for raw in text.splitlines():
            line = raw.strip()
            if line.startswith("#") or line.startswith("["):
                continue
            m = re.match(r"^([A-Za-z_][A-Za-z0-9_]*)\s*=", line)
            if m:
                keys.add(m.group(1))
        return keys

    ex_keys = example_keys(read("templates/config.toml.example"))
    missing = sorted(schema_keys - ex_keys)
    extra = sorted(ex_keys - schema_keys)
    ok = not missing and not extra
    detail = f"schema={len(schema_keys)} example={len(ex_keys)}"
    if missing:
        detail += f" missing={missing}"
    if extra:
        detail += f" unknown={extra}"
    if ok:
        detail = f"config.example parity: ok ({len(ex_keys)} keys matched)"
    report("config-keys", ok, detail)


# ── AT-002: no retired command/skill syntax in any user-facing example ───
def check_guidance() -> None:
    targets = [
        "docs/system/workspace/AGENTS.md.example",
        "templates/config.toml.example",
        "templates/agent-table.toml.example",
        "templates/ai-auth/README.md",
        "templates/ai-auth/zshrc-aliases.example",
    ]
    patterns = {
        "feedback --repo": re.compile(r"freely\s+feedback\s+--repo\b"),
        "--skill": re.compile(r"--skill\b"),
        "ghost skill": re.compile(r"freely-(fix|feature|feat)-execution"),
    }
    findings: list[str] = []
    scanned = 0
    for rel in targets:
        path = SRC / rel
        if not path.exists():
            findings.append(f"{rel}: MISSING")
            continue
        scanned += 1
        for lineno, line in enumerate(path.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
            for label, pat in patterns.items():
                if pat.search(line):
                    findings.append(f"{rel}:{lineno} {label}")
    ok = not findings
    detail = f"guidance parity: ok ({scanned} files)" if ok else "guidance parity: FAIL " + "; ".join(findings[:10])
    report("guidance", ok, detail)


# ── AT-003: AGENTS.md.example H2 + content anchors + exact parity ────────
def check_agents() -> None:
    runtime = read("AGENTS.md")
    example = read("docs/system/workspace/AGENTS.md.example")
    h2 = lambda text: {ln.strip()[3:].strip() for ln in text.splitlines() if ln.startswith("## ")}
    missing_h2 = sorted(h2(runtime) - h2(example))
    anchors = [
        "freely pr-create-guarded",
        "指导开发 Freely 的目录",
        "core.hooksPath",
        "IBM Framework 路由",
    ]
    missing_anchor = [a for a in anchors if a not in example]
    # raw-20261209T032410Z: example must be a byte-for-byte copy of the root
    # AGENTS.md (older rule only pin H2 headings + a few anchors, which let a
    # 4-line content drift plus a duplicate directory line slip through silent).
    exact = runtime == example
    dup_runtime = runtime.count("- `docs/B2-docs/`")
    dup_example = example.count("- `docs/B2-docs/`")
    ok = (not missing_h2 and not missing_anchor and exact
          and dup_runtime <= 1 and dup_example <= 1)
    detail = (
        f"agents.example parity: ok missing_headings=0 missing_anchors=0 "
        f"exact=ok dup={(dup_runtime, dup_example)}"
        if ok
        else f"agents.example parity: FAIL missing_headings={len(missing_h2)} "
             f"{missing_h2[:5]} missing_anchors={missing_anchor} "
             f"exact={'ok' if exact else 'FAIL'} dup_runtime={dup_runtime} dup_example={dup_example}"
    )
    report("agents", ok, detail)


# ── AT-004: ai-auth example structures match ai-cli generation ───────────
def check_ai_auth() -> None:
    findings: list[str] = []

    claude_path = SRC / "templates/ai-auth/claude-apikey-EXAMPLE/settings.json.example"
    opencode_path = SRC / "templates/ai-auth/opencode-apikey-EXAMPLE/settings.json.example"
    codex_path = SRC / "templates/ai-auth/codex-account-EXAMPLE/config.toml.example"
    aliases_path = SRC / "templates/ai-auth/zshrc-aliases.example"

    # claude: only runtime-supported keys (see real slot structure)
    try:
        claude = json.loads(claude_path.read_text(encoding="utf-8"))
    except Exception as exc:  # malformed example
        claude = {}
        findings.append(f"claude json invalid: {exc}")
    forbidden_claude = {"apiKeyHelper", "statusLine", "hooks", "autoUpdatesChannel",
                        "skipDangerousModePermissionPrompt", "theme", "editor"}
    for key in sorted(forbidden_claude & set(claude)):
        findings.append(f"claude=unsupported key {key}")
    for key in ("model", "env", "permissionMode", "permissions"):
        if key not in claude:
            findings.append(f"claude=missing {key}")

    # opencode: current schema uses $schema + permission + provider.models
    try:
        opencode = json.loads(opencode_path.read_text(encoding="utf-8"))
    except Exception as exc:
        opencode = {}
        findings.append(f"opencode json invalid: {exc}")
    for key in ("$schema", "permission", "provider", "model"):
        if key not in opencode:
            findings.append(f"opencode=missing {key}")
    if "providerConfig" in opencode:
        findings.append("opencode=legacy providerConfig")
    provider = opencode.get("provider", {})
    if not isinstance(provider, dict) or not any(
        isinstance(v, dict) and "models" in v for v in provider.values()
    ):
        findings.append("opencode=missing provider.*.models")

    # codex: valid approval_policy enum + runtime-critical fields
    codex = codex_path.read_text(encoding="utf-8", errors="replace")
    m = re.search(r'^approval_policy\s*=\s*"([^"]+)"', codex, re.M)
    valid_policy = {"never", "on-failure", "on-request", "always"}
    if not m or m.group(1) not in valid_policy:
        findings.append(f"codex=approval_policy invalid: {m.group(1) if m else 'missing'}")
    for token in ("sandbox_mode", "model_context_window", "writable_roots",
                  "[sandbox_workspace_write]", "network_access"):
        if token not in codex:
            findings.append(f"codex=missing {token}")
    mm = re.search(r'^model\s*=\s*"([^"]+)"', codex, re.M)
    if mm and mm.group(1).startswith("claude-"):
        findings.append("codex=wrong vendor model name")

    # aliases: each must carry slot binding
    alias_text = aliases_path.read_text(encoding="utf-8", errors="replace")
    bindings = {
        "claude": "--settings",
        "opencode": "OPENCODE_CONFIG=",
        "codex": "CODEX_HOME=",
    }
    alias_lines = [ln for ln in alias_text.splitlines() if ln.startswith("alias ")]
    for tool, token in bindings.items():
        if not any(token in ln for ln in alias_lines):
            findings.append(f"alias={tool} unbound (missing {token})")
    if len(alias_lines) < 3:
        findings.append(f"alias count={len(alias_lines)} < 3")

    ok = not findings
    detail = "ai-auth parity: ok (3 configs + 3 aliases)" if ok else "ai-auth parity: FAIL " + "; ".join(findings[:12])
    report("ai-auth", ok, detail)


# ── AT-005: end-to-end config validation in a fresh temp project ─────────
def check_e2e_config() -> None:
    validator = SRC / "docs/system/workspace/scripts/quality/config_schema.py"
    schema = json.loads(read("contracts/config/schema.yaml"))
    expected = len(schema["keys"]) + len(schema.get("sections", {}))
    with tempfile.TemporaryDirectory(prefix="example-parity-") as td:
        project = Path(td)
        (project / ".freely").mkdir()
        (project / "contracts/config").mkdir(parents=True)
        cfg = project / ".freely/config.toml"
        shutil.copy(SRC / "templates/config.toml.example", cfg)
        shutil.copy(SRC / "contracts/config/schema.yaml", project / "contracts/config/schema.yaml")

        # A fresh user copies the example and fills the [init代填] identity paths.
        # Do this with placeholder values only — no real credentials are read.
        content = cfg.read_text(encoding="utf-8")
        content = (content
                   .replace('PROJECT_ROOT = ""', f'PROJECT_ROOT = "{project.as_posix()}"')
                   .replace('INTENT_FILE = ""', 'INTENT_FILE = "docs/PROJECT_INTENT.md"')
                   .replace('CONSTITUTION_FILE = ""', 'CONSTITUTION_FILE = "docs/CONSTITUTION.md"')
                   .replace('FREELY_HOME = ""', f'FREELY_HOME = "{project.as_posix()}"'))
        cfg.write_text(content, encoding="utf-8")

        proc = subprocess.run(
            [sys.executable, str(validator), "--project", str(project)],
            capture_output=True, text=True, errors="replace",
        )
        out = proc.stdout.strip()

        # config_schema.py is deliberately fail-open for OPTIONAL missing keys
        # (it only reports unknown keys / type mismatch / missing REQUIRED keys).
        # Therefore the E2E assertion must also verify the bootstrapped config
        # declares every schema-defined key — otherwise a new user gets a config
        # that validates but silently omits runtime behaviour.
        declared = set(re.findall(r"^\s*([A-Za-z_][A-Za-z0-9_]*)\s*=", content, re.M))
        schema_keys = set(schema["keys"])
        for section in schema.get("sections", {}).values():
            schema_keys |= set(section["keys"])
        missing = sorted(schema_keys - declared)

        ok = proc.returncode == 0 and not missing
        detail = f"e2e config_schema: ok ({expected} keys)" if ok else (
            f"e2e config_schema: FAIL rc={proc.returncode} missing_optional={missing} out={out[:160]!r}"
        )
        report("e2e-config", ok, detail)


# ── AT-006: test wired into bin/test-all CORE + ci ────────────────────────
def check_wired() -> None:
    test_all = read("bin/test-all")
    name = Path(__file__).name
    occurrences = test_all.count(name)
    ok = occurrences >= 2  # CORE + ci arrays
    detail = f"wired: ok occurrences={occurrences}" if ok else f"wired: FAIL occurrences={occurrences} (need CORE + ci)"
    report("wired", ok, detail)


HANDLERS = {
    "config-keys": check_config_keys,
    "guidance": check_guidance,
    "agents": check_agents,
    "ai-auth": check_ai_auth,
    "e2e-config": check_e2e_config,
    "wired": check_wired,
}

unknown = [c for c in requested if c not in HANDLERS]
if unknown:
    print(f"unknown check(s): {unknown}; available: {list(CHECKS)}", file=sys.stderr)
    sys.exit(2)

for check in requested:
    HANDLERS[check]()

ok_count = sum(1 for _, ok, _ in results if ok)
fail_count = len(results) - ok_count
print(f"SUMMARY: {ok_count} ok, {fail_count} failed")
sys.exit(1 if fail_count else 0)
