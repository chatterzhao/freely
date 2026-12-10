#!/usr/bin/env bash
# Function-level unit regression (raw-20261210T120250Z): explicit --project must
# drive ACP registry overlay resolution regardless of the caller's cwd.
set -uo pipefail
source "$(dirname "${BASH_SOURCE[0]}")/harness.sh"
ROOT="$(git rev-parse --show-toplevel)"
TRQ="$ROOT/docs/system/workspace/scripts/runtime/tool-registry-query.py"
REG="$ROOT/docs/system/workspace/tools/tool-registry.toml"

TMP="$(ut_sandbox)"
mkdir -p "$TMP/project/.freely" "$TMP/foreign"
cat > "$TMP/project/.freely/acp-tool-config.toml" <<'TOML'
[testoverlay]
display_name = "Test Overlay ACP"
binary_resolution = "path"
aliases = []
[testoverlay.acp]
binary = "hwcloud"
args = ["serve", "--acp"]
[testoverlay.adapters]
supported = ["acp"]
default = "acp"
[testoverlay.adapters.launch_kinds]
acp = "fresh,resume,fork,fresh_with_handoff,prompt"
TOML

python3 - "$TRQ" "$REG" "$TMP" <<'PY' && ut_ok "explicit project resolves ACP overlay from foreign cwd" || ut_bad "explicit project resolves ACP overlay from foreign cwd"
import importlib.util, os, sys
trq_path, reg_path, tmp = sys.argv[1:4]
spec = importlib.util.spec_from_file_location("trq_under_test", trq_path)
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)
project = os.path.join(tmp, "project")

os.environ.pop("FREELY_PROJECT", None)
old = os.getcwd()
os.chdir(os.path.join(tmp, "foreign"))
try:
    # AT-001: explicit project wins over cwd
    found = m._find_project_root(reg_path, project=project)
    assert os.path.realpath(found) == os.path.realpath(project), (found, project)
    # AT-002: overlay is merged from the explicit project
    resolved = m._resolve_registry(reg_path, project=project)
    assert "testoverlay" in resolved, sorted(resolved)
    assert resolved["testoverlay"]["acp"]["binary"] == "hwcloud", resolved["testoverlay"]
finally:
    os.chdir(old)
print("project overlay unit: 3 assertions OK")
PY

ut_report
