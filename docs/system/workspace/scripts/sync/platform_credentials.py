#!/usr/bin/env python3
"""Per-platform credential discovery (raw-20261208T163522Z).

Only source labels are reported; token values are never printed or returned.
"""
from __future__ import annotations

import importlib.util
import json
import os
import subprocess
import sys
from pathlib import Path

_ROOT = Path(__file__).resolve().parents[5]
_RUNTIME_DIR = Path(__file__).resolve().parents[1] / "runtime"
if str(_RUNTIME_DIR) not in sys.path:
    sys.path.insert(0, str(_RUNTIME_DIR))
from freely_user_env import default_credentials_env_candidates  # noqa: E402

_ADAPTER: object | None = None


def _adapter():
    """The handler registry is the only owner of platform identity.

    raw-20261212T045433Z §A: this module used to keep its own platform→token
    table, so a newly registered platform was silently un-discoverable. Ask
    the registry instead (same module the adapter CLI uses).
    """
    global _ADAPTER
    if _ADAPTER is None:
        path = Path(__file__).resolve().parent / "platform-adapter.py"
        spec = importlib.util.spec_from_file_location("platform_adapter", path)
        module = importlib.util.module_from_spec(spec)
        assert spec and spec.loader
        spec.loader.exec_module(module)
        _ADAPTER = module
    return _ADAPTER


def _platform_names() -> list[str]:
    return [handler.name for handler in _adapter()._registry]


def _env_keys(platform: str) -> tuple[str, ...]:
    for handler in _adapter()._registry:
        if handler.name == platform:
            return tuple(str(key) for key in (handler.credential_env_keys or ()))
    return ()


def _credential_cli(platform: str) -> str:
    for handler in _adapter()._registry:
        if handler.name == platform:
            return str(handler.credential_cli or "")
    return ""


def _env_file_values() -> dict[str, str]:
    out = {}
    # raw-20261210T082623Z: reuse the single source of truth for credential
    # candidates (Windows %APPDATA%/Freely, XDG_CONFIG_HOME, ~/.freely). The
    # former hardcoded POSIX-only list made `freely auth` report ready=false
    # on Windows even though the credential file existed.
    explicit = os.environ.get("FREELY_ENV_FILE", "")
    candidates: list[Path | None] = [Path(explicit).expanduser()] if explicit else []
    candidates.extend(default_credentials_env_candidates())
    candidates.append(_ROOT / ".env")
    for candidate in candidates:
        if candidate is None or not candidate.is_file():
            continue
        for line in candidate.read_text(encoding="utf-8").splitlines():
            if "=" in line and not line.strip().startswith("#"):
                key, value = line.split("=", 1)
                out.setdefault(key.strip(), value.strip().strip('"\''))
    return out


def discover(platform: str) -> dict:
    keys = _env_keys(platform)
    file_values = _env_file_values()
    for key in keys:
        if os.environ.get(key):
            return {"platform": platform, "ready": True, "source": f"env:{key}"}
    for key in keys:
        if file_values.get(key):
            return {"platform": platform, "ready": True, "source": f"credentials.env:{key}"}
    cli = _credential_cli(platform)
    if cli:
        try:
            r = subprocess.run([cli, "auth", "status"], capture_output=True, text=True, timeout=10)
            if r.returncode == 0 and "Logged in" in (r.stdout + r.stderr):
                return {"platform": platform, "ready": True, "source": f"{cli}:keyring"}
        except Exception:
            pass
    return {"platform": platform, "ready": False, "source": "none",
            "hint": f"为 {platform} 创建 access token 并写入 ~/.config/freely/credentials.env 或环境变量"}


def discover_all(platforms: list[str] | None = None) -> dict:
    if platforms is None:
        # No platform literal as a fallback: ask the registry/config instead of
        # assuming a particular platform is configured by default.
        raw = os.environ.get("FREELY_REPO_PLATFORMS", "").strip()
        platforms = [p.strip() for p in raw.split(",") if p.strip()] if raw else _platform_names()
    results = [discover(p) for p in platforms]
    return {"platforms": results, "ready": all(r["ready"] for r in results)}


if __name__ == "__main__":
    print(json.dumps(discover_all(), ensure_ascii=False, indent=2))
