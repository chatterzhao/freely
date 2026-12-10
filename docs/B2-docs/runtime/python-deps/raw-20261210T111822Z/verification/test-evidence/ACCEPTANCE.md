# Acceptance Evidence: I-20261210T111822Z-A

## RED (2026-12-10, fix worktree, before implementation)

Command:
```
cd <fix worktree> && python3 -m venv /tmp/freely-preflight-venv && \
PATH="/tmp/freely-preflight-venv/bin:$PATH" ./bin/freely task-source-scan --project "$PWD" > /tmp/scan-red-out.txt 2>&1; echo "rc=$?"
```

Observed (rc=1):
```
  ▸ freely [dev]
[title] skip: github:5298: raw key is only a body reference, not this issue's identity
[title] skip: gitee:IL1YFB: raw key is only a body reference, not this issue's identity
Traceback (most recent call last):
  File ".../docs/system/workspace/scripts/runtime/task-lifecycle-scan.py", line 30, in <module>
    import yaml
ModuleNotFoundError: No module named 'yaml'
```

Verdict: RED confirmed — raw traceback, no install hint, no structured JSON. AT-001/AT-002 RED.

## GREEN (2026-12-10, fix worktree / feature-local lane)

AT-001 — clean venv, normal mode:
```
rc=2
[ERROR] task-source-scan: missing Python runtime dependencies:
  - PyYAML (module: yaml)
Install with: python3 -m pip install -r requirements.txt
```
No `Traceback`. PASS.

AT-002 — clean venv, `--json`:
```
rc=2
{ "ok": false, "missing": [{"package":"PyYAML","module":"yaml"}],
  "install_hint": "python3 -m pip install -r requirements.txt",
  "error": "missing Python runtime dependencies" }
```
JSON parses (dev banner from CLI wrapper is stderr; captured output parsed from first `{`). PASS.

AT-003 — normal deps, `--json`: rc=0, JSON has `items` (114) and `generated_at`. PASS.

Unit — `preflight()` ok=True (normal) / ok=False with `yaml` in missing (clean venv). PASS.
Integration — latest.json mtime unchanged after failed clean-venv scan (1796902056 → 1796902056). PASS.
Cross-platform — `freely check-cross-platform` ok. PASS.
