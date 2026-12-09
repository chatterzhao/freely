#!/usr/bin/env bash
# Function-level unit test for credential diagnosis (raw-20261208T111125Z).
set -uo pipefail
source "$(dirname "${BASH_SOURCE[0]}")/harness.sh"
ROOT="$(git rev-parse --show-toplevel)"

python3 - "$ROOT" <<'PY' && ut_ok "credential doctor" || ut_bad "credential doctor"
import importlib.util, os, sys
from pathlib import Path
root = Path(sys.argv[1])
p = root / "docs/system/workspace/scripts/sync/platform-adapter.py"
sys.path.insert(0, str(p.parent))
spec = importlib.util.spec_from_file_location("pa_cred_unit", p)
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)

assert "personal-access-tokens" in m.CREDENTIAL_GUIDE["github"]
assert "gitee.com/profile/personal_access_tokens" in m.CREDENTIAL_GUIDE["gitee"]
assert "credentials-setup" in m.CREDENTIAL_GUIDE["gitee"]

saved = {k: os.environ.pop(k, None) for k in ("GH_TOKEN", "GITHUB_TOKEN", "GITEE_ACCESS_TOKEN", "GITEE_TOKEN")}
old_env = os.environ.get("FREELY_ENV_FILE")
os.environ["FREELY_ENV_FILE"] = str(root / ".freely/no-such-credentials.env")
try:
    gh = m.credentials_doctor("github")
    gt = m.credentials_doctor("gitee")
    assert gh["ok"] is False and "BLOCKING" in gh["hint"]
    assert gt["ok"] is False and "BLOCKING" in gt["hint"]
    os.environ["GITEE_ACCESS_TOKEN"] = "unit-test-value"
    assert m.credentials_doctor("gitee")["ok"] is True
finally:
    if old_env is None:
        os.environ.pop("FREELY_ENV_FILE", None)
    else:
        os.environ["FREELY_ENV_FILE"] = old_env
    for k, v in saved.items():
        if v is None:
            os.environ.pop(k, None)
        else:
            os.environ[k] = v
print("credential doctor: 6 assertions OK")
PY

ut_report
