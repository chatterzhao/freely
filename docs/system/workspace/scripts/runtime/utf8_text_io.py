"""Single UTF-8 text I/O contract for Freely runtime code.

Host locale is not a contract: on Windows the default code page (cp936) turns
every Chinese issue body into a UnicodeDecodeError or mojibake. All machine
data -- files, JSON, subprocess pipes, stdio -- is UTF-8. Only terminal display
may degrade with replacement characters (`display_text`).

Never write a BOM. Never fall back to `locale.getpreferredencoding()`.
"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

BOM = b"\xef\xbb\xbf"


def read_text(path: str | Path) -> str:
    """Strict UTF-8 read; accepts a single leading BOM and nothing else."""
    data = Path(path).read_bytes()
    if data.startswith(BOM):
        data = data[len(BOM):]
    return data.decode("utf-8")


def write_text(path: str | Path, text: str, *, newline: str = "\n") -> None:
    """Atomic-encoding UTF-8 write; normalizes newlines to `newline`, no BOM."""
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    normalized = text.replace("\r\n", "\n").replace("\r", "\n")
    if newline != "\n":
        normalized = normalized.replace("\n", newline)
    target.write_bytes(normalized.encode("utf-8"))


def dump_json(obj: object, *, indent: int | None = None) -> str:
    """JSON text with non-ASCII preserved (safe once stdio is UTF-8)."""
    return json.dumps(obj, ensure_ascii=False, indent=indent)


def run_text(args, *, env=None, cwd=None, input=None, check=False, **kwargs) -> subprocess.CompletedProcess:
    """UTF-8 subprocess with strict decoding.

    Decoding happens here, not in the pipe reader: subprocess only surfaces
    UnicodeDecodeError from the reader thread on stderr, so `errors="strict"`
    passed to subprocess.run would silently yield a partial/empty value.
    """
    for key in ("text", "encoding", "errors", "universal_newlines"):
        kwargs.pop(key, None)
    if isinstance(input, str):
        input = input.encode("utf-8")
    # A caller-supplied stream target wins; otherwise capture that stream.
    streams = {}
    for name in ("stdout", "stderr"):
        value = kwargs.pop(name, None)
        streams[name] = value if value is not None else subprocess.PIPE
    kwargs.pop("capture_output", None)
    raw = subprocess.run(args, cwd=cwd, env=env, input=input,
                         check=check, **streams, **kwargs)
    stdout = getattr(raw, "stdout", None)
    stderr = getattr(raw, "stderr", None)
    if isinstance(stdout, bytes):
        stdout = stdout.decode("utf-8")
    if isinstance(stderr, bytes):
        stderr = stderr.decode("utf-8")
    # Test doubles often fake only returncode/stdout/stderr.
    return subprocess.CompletedProcess(getattr(raw, "args", args), raw.returncode, stdout, stderr)


def configure_stdio(errors: str = "strict") -> None:
    """Re-encode stdout/stderr as UTF-8 regardless of host code page."""
    for stream in (sys.stdout, sys.stderr):
        reconfigure = getattr(stream, "reconfigure", None)
        if reconfigure is None:
            continue
        try:
            reconfigure(encoding="utf-8", errors=errors)
        except (ValueError, OSError):
            pass


def display_text(value) -> str:
    """Human-facing rendering: undecodable bytes become U+FFFD, never raise."""
    if isinstance(value, (bytes, bytearray)):
        return bytes(value).decode("utf-8", "replace")
    return str(value)
