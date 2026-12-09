#!/usr/bin/env python3
"""Long-path-safe file I/O for Windows (raw-20261209T080853Z).

Windows Python does not opt into `core.longpaths`; a path whose absolute form
exceeds MAX_PATH (260) raises FileNotFoundError, and `Path.exists()` silently
returns False (fail-open). The only portable fix is the `\\\\?\\` extended-length
prefix. POSIX paths pass through unchanged.

Single source of truth: docs/CROSS_PLATFORM_CONTRACT.md (CP-008).
"""
from __future__ import annotations

import os
from pathlib import Path
from typing import Union

MAX_PATH = 260
PathLike = Union[str, os.PathLike]


def to_long_path(path: PathLike) -> str:
    """Return an I/O-safe path string (adds `\\\\?\\` on Windows when needed)."""
    text = os.fspath(path)
    if os.name == "nt":
        text = os.path.abspath(text).replace("/", "\\")
        if len(text) > MAX_PATH and not text.startswith("\\\\?\\"):
            return "\\\\?\\" + text
    return text


def read_text(path: PathLike, encoding: str = "utf-8") -> str:
    with open(to_long_path(path), "r", encoding=encoding) as handle:
        return handle.read()


def write_text(path: PathLike, data: str, encoding: str = "utf-8") -> int:
    with open(to_long_path(path), "w", encoding=encoding, newline="\n") as handle:
        return handle.write(data)


def exists(path: PathLike) -> bool:
    return os.path.exists(to_long_path(path))


def is_file(path: PathLike) -> bool:
    return os.path.isfile(to_long_path(path))


def is_dir(path: PathLike) -> bool:
    return os.path.isdir(to_long_path(path))
