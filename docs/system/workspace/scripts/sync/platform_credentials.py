#!/usr/bin/env python3
"""Per-platform credential discovery (raw-20261208T163522Z).

Only source labels are reported; token values are never printed or returned.
"""
from __future__ import annotations

import json
import os
import subprocess
from pathlib import Path

_ROOT = Path(__file__).resolve().parents[5]
_ENV_KEYS = {
    "gitee": ("GITEE_ACCESS_TOKEN", "GITEE_TOKEN"),
    "github": ("GITHUB_ACCESS_TOKEN", "GH_TOKEN"),
}


def _env_file_values() -> dict[str, str]:
    out = {}
    for candidate in (
        Path(os.environ.get("FREELY_ENV_FILE", "")) if os.environ.get("FREELY_ENV_FILE") else None,
        Path.home() / ".config/freely/credentials.env",
        Path.home() / ".freely/credentials.env",
        _ROOT / ".env",
    ):
        if candidate is None or not candidate.is_file():
            continue
        for line in candidate.read_text(encoding="utf-8").splitlines():
            if "=" in line and not line.strip().startswith("#"):
                key, value = line.split("=", 1)
                out.setdefault(key.strip(), value.strip().strip('"\''))
    return out


def discover(platform: str) -> dict:
    keys = _ENV_KEYS.get(platform, ())
    file_values = _env_file_values()
    for key in keys:
        if os.environ.get(key):
            return {"platform": platform, "ready": True, "source": f"env:{key}"}
    for key in keys:
        if file_values.get(key):
            return {"platform": platform, "ready": True, "source": f"credentials.env:{key}"}
    if platform == "github":
        try:
            r = subprocess.run(["gh", "auth", "status"], capture_output=True, text=True, timeout=10)
            if r.returncode == 0 and "Logged in" in (r.stdout + r.stderr):
                return {"platform": platform, "ready": True, "source": "gh:keyring"}
        except Exception:
            pass
    return {"platform": platform, "ready": False, "source": "none",
            "hint": f"为 {platform} 创建 access token 并写入 ~/.config/freely/credentials.env 或环境变量"}


def discover_all(platforms: list[str] | None = None) -> dict:
    if platforms is None:
        raw = os.environ.get("FREELY_REPO_PLATFORMS", "gitee,github")
        platforms = [p.strip() for p in raw.split(",") if p.strip()]
    results = [discover(p) for p in platforms]
    return {"platforms": results, "ready": all(r["ready"] for r in results)}


if __name__ == "__main__":
    print(json.dumps(discover_all(), ensure_ascii=False, indent=2))
