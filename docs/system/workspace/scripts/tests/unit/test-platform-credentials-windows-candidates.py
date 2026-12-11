#!/usr/bin/env python3
"""Fix RED/GREEN: platform_credentials must use freely_user_env candidates.

raw-20261210T082623Z: platform_credentials hardcodes POSIX-only candidate
paths, so `freely auth` reports ready=false on Windows where the canonical
credential file lives at %APPDATA%/Freely/credentials.env.

Usage: python3 <this> [--root <repo-root>]
"""
from __future__ import annotations

import argparse
import os
import sys
import tempfile
from pathlib import Path


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default="")
    args = ap.parse_args()
    root = Path(args.root).resolve() if args.root else Path(__file__).resolve().parents[6]
    sync = root / "docs" / "system" / "workspace" / "scripts" / "sync"
    runtime = root / "docs" / "system" / "workspace" / "scripts" / "runtime"
    sys.path.insert(0, str(runtime))
    sys.path.insert(0, str(sync))

    import freely_user_env
    import platform_credentials

    with tempfile.TemporaryDirectory() as td:
        appdata = Path(td) / "AppData" / "Roaming"
        cred = appdata / "Freely" / "credentials.env"
        cred.parent.mkdir(parents=True)
        cred.write_text("GITEE_ACCESS_TOKEN=test-windows-token\n", encoding="utf-8")

        old_is_windows = freely_user_env.is_windows
        old_appdata = os.environ.get("APPDATA")
        old_env_file = os.environ.get("FREELY_ENV_FILE")
        old_home = os.environ.get("HOME")
        old_userprofile = os.environ.get("USERPROFILE")
        try:
            freely_user_env.is_windows = lambda: True
            os.environ["APPDATA"] = str(appdata)
            os.environ["HOME"] = str(Path(td) / "home")
            os.environ["USERPROFILE"] = str(Path(td) / "home")
            os.environ.pop("FREELY_ENV_FILE", None)
            values = platform_credentials._env_file_values()
        finally:
            freely_user_env.is_windows = old_is_windows
            for key, old in (("APPDATA", old_appdata), ("HOME", old_home),
                             ("USERPROFILE", old_userprofile),
                             ("FREELY_ENV_FILE", old_env_file)):
                if old is None:
                    os.environ.pop(key, None)
                else:
                    os.environ[key] = old

    ok = values.get("GITEE_ACCESS_TOKEN") == "test-windows-token"
    print(f"{'ok' if ok else 'FAIL'}: Windows APPDATA credential discovered "
          f"(GITEE_ACCESS_TOKEN present={bool(values.get('GITEE_ACCESS_TOKEN'))})")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
