#!/usr/bin/env bash
# Function-level unit regression for the ACP tool overlay (raw-20261205T071215Z).
# Asserts the merge/find/overlay helpers in tool-registry-query.py directly.
set -uo pipefail
source "$(dirname "${BASH_SOURCE[0]}")/harness.sh"
ROOT="$(git rev-parse --show-toplevel)"
TRQ="$ROOT/docs/system/workspace/scripts/runtime/tool-registry-query.py"

TMP="$(ut_sandbox)"
mkdir -p "$TMP/.freely"
cat > "$TMP/.freely/acp-tool-config.toml" <<'TOML'
[demo-acp]
binary = "demo"
TOML

python3 - "$TRQ" "$TMP" <<'PY' && ut_ok "acp tool config overlay helpers" || ut_bad "acp tool config overlay helpers"
import importlib.util, os, sys
path, root = sys.argv[1], sys.argv[2]
spec = importlib.util.spec_from_file_location("trq", path)
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)

# whole-block override: user wins for a shared tool, user-only tools are added
system = {"opencode": {"binary": "sys", "mode": "sys-only"}, "claude": {"binary": "c"}}
user = {"opencode": {"binary": "usr"}}
merged = m._merge_registries(system, user)
assert merged["opencode"] == {"binary": "usr"}, merged
assert "mode" not in merged["opencode"], merged
assert merged["claude"] == {"binary": "c"}, merged

# project root discovery from cwd ancestor when FREELY_PROJECT is unset
os.environ.pop("FREELY_PROJECT", None)
old = os.getcwd()
os.chdir(os.path.join(root, "subdir") if os.path.isdir(os.path.join(root, "subdir")) else root)
try:
    found = m._find_project_root(path)
finally:
    os.chdir(old)
assert found == root, (found, root)

# overlay loads a project-local acp-tool-config.toml into the registry
data = m._overlay({"system": {"binary": "s"}}, os.path.join(root, ".freely/acp-tool-config.toml"))
assert data["demo-acp"]["binary"] == "demo", data

# corrupt overlay is skipped without crashing
bad = os.path.join(root, ".freely/bad.toml")
open(bad, "w").write("[broken\n")
assert m._overlay({"system": {"binary": "s"}}, bad) == {"system": {"binary": "s"}}
print("overlay helpers: 4 assertions OK")
PY

ut_report
