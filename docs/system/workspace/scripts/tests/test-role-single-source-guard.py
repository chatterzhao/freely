#!/usr/bin/env python3
"""raw-20261211T164925Z: role resolution must have a single runtime source.

The origin-URL derivation (detect_repo_platform_roles) is permitted ONLY as
an init bootstrap for fresh repos. Runtime guarded commands must resolve roles
via platform_roles.py / role_env_with_config, never re-derive from origin URL.
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[5]
S = ROOT / "docs/system/workspace/scripts"
P = F = 0
def ok(n):
    global P; P += 1; print("  [ok]", n)
def bad(n, x=""):
    global F; F += 1; print("  [FAIL]", n, x)

print("=== 164925Z role single-source guard ===")
# 1. runtime guarded commands must NOT call the init-only origin derivation
runtime = [
    S / "worktree/pr-create-guarded",
    S / "worktree/pr-review-guarded",
    S / "worktree/pr-merge-guarded",
    S / "worktree/wt-create",
    ROOT / "bin/wt-close",
]
for f in runtime:
    if not f.exists():
        continue
    txt = f.read_text(encoding="utf-8", errors="replace")
    ok(f"no origin derivation in {f.name}") if "detect_repo_platform_roles" not in txt else bad(f"{f.name} calls init-only derivation")

# 2. Python runtime has the single role source and config-aware env
pr = S / "sync/platform_roles.py"
pa = S / "sync/platform-adapter.py"
ok("platform_roles.py is single truth") if "def resolve_roles" in pr.read_text(encoding="utf-8") else bad("no resolve_roles")
ok("adapter uses config-aware role env") if "role_env_with_config" in pa.read_text(encoding="utf-8") else bad("no role_env_with_config")

# 3. init bootstrap is explicitly marked init-only (so it won't be reused at runtime)
common = S / "runtime/lib/common.sh"
ctxt = common.read_text(encoding="utf-8")
ok("origin derivation marked init-only") if "INIT-ONLY bootstrap" in ctxt else bad("no init-only marker")

# 4. init caller only upserts when no explicit primary (does not override config)
freely = (S / "runtime/freely").read_text(encoding="utf-8")
ok("init respects explicit primary") if "z \"$_configured_primary\"" in freely or '-z "$_configured_primary"' in freely else bad("init may override explicit primary")

print(f"\nRESULT: {P} ok / {F} failed")
raise SystemExit(1 if F else 0)
