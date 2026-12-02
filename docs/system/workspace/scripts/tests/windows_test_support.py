#!/usr/bin/env python3
"""Cross-platform helpers for tests that shell out to bash scripts.

Windows reality this exists for: Git Bash/MSYS cannot exec a native
`D:\\...` path (backslashes are stripped), native python cannot open a
`/d/...` path, and child output is cp936. Normalize the path once, always
run scripts through `bash`, decode leniently.
"""
import os
import re
import subprocess

_DRIVE = re.compile(r"^([A-Za-z]):[\\/]*(.*)$")
_BASH = None


def bash():
    """Resolve a real MSYS/Git Bash, never the WSL launcher in System32."""
    global _BASH
    if _BASH is not None:
        return _BASH
    override = os.environ.get("FREELY_BASH")
    if override:
        _BASH = override
        return _BASH
    if os.name != "nt":
        _BASH = "bash"
        return _BASH
    candidates = []
    for directory in os.environ.get("PATH", "").split(os.pathsep):
        low = directory.lower().replace("\\", "/")
        if not directory or "system32" in low or "windowsapps" in low:
            continue
        exe = os.path.join(directory, "bash.exe")
        if os.path.isfile(exe):
            candidates.append(exe)
    base = os.environ.get("ProgramW6432") or os.environ.get("ProgramFiles") or "C:/Program Files"
    exe = os.path.join(base, "Git", "bin", "bash.exe")
    if os.path.isfile(exe):
        candidates.append(exe)
    if candidates:
        candidates.sort(key=lambda p: 0 if "git" in p.lower() else 1)
        _BASH = candidates[0]
    else:
        import shutil

        _BASH = shutil.which("bash") or "bash"
    return _BASH


def posix_path(path):
    s = os.fspath(path).replace("\\", "/")
    m = _DRIVE.match(s)
    if m:
        return "/%s/%s" % (m.group(1).lower(), m.group(2).lstrip("/"))
    return s


def bash_args(script, *args):
    return [bash(), posix_path(script), *[os.fspath(a) for a in args]]


def is_executable(path):
    """Windows has no exec bit; scripts there run through bash/sys.executable."""
    if not os.path.isfile(path):
        return False
    if os.name == "nt":
        return True
    return bool(os.stat(path).st_mode & 0o111)


def decode(data):
    if isinstance(data, bytes):
        return data.decode("utf-8", errors="replace")
    return data


def stub_cli(bindir, name, body):
    """Install a test double for an external CLI; returns env overrides.

    POSIX: a shebang script on PATH. Windows: native command resolution
    (CreateProcess) appends only `.exe` and ignores extensionless scripts and
    `.cmd` shims, so the double is a copy of bash.exe. It runs `body` through
    BASH_ENV, which exits the shell before bash opens the script file it was
    handed; the prepended argv[0] then recreates the real script's "$*".
    """
    bindir = os.fspath(bindir)
    os.makedirs(bindir, exist_ok=True)
    if os.name != "nt":
        path = os.path.join(bindir, name)
        with open(path, "w", encoding="utf-8", newline="\n") as handle:
            handle.write("#!/usr/bin/env bash\n" + body)
        os.chmod(path, 0o755)
        return {}
    import shutil

    shutil.copy2(bash(), os.path.join(bindir, name + ".exe"))
    env_file = os.path.join(bindir, name + "-stub.sh")
    with open(env_file, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(
            'case "$(basename "$BASH" 2>/dev/null)" in\n'
            "  %s.exe|%s) ;;\n"
            "  *) return 0 2>/dev/null || true ;;\n"
            "esac\n"
            'set -- "$0" "$@"\n' % (name, name) + body
        )
    return {"BASH_ENV": posix_path(env_file)}


def run(cmd, **kwargs):
    if isinstance(cmd, (str, os.PathLike)):
        cmd = [os.fspath(cmd)]
    cmd = [os.fspath(c) if isinstance(c, os.PathLike) else c for c in cmd]
    first = str(cmd[0]) if cmd else ""
    if first.endswith(".sh") and not first.endswith(("bash", "sh")):
        cmd = [bash(), posix_path(first)] + cmd[1:]
    kwargs.setdefault("encoding", "utf-8")
    kwargs.setdefault("errors", "replace")
    return subprocess.run(cmd, **kwargs)


def _self_check():
    assert posix_path("C:\\a\\b") == "/c/a/b"
    assert posix_path("D:/a/b") == "/d/a/b"
    assert posix_path("/d/a/b") == "/d/a/b"
    assert posix_path("rel/a") == "rel/a"
    args = bash_args("C:\\x y\\run.sh", "a")
    assert args[1:] == ["/c/x y/run.sh", "a"] and args[0]
    assert decode(b"ok\x8c") == "ok\ufffd"
    import tempfile

    with tempfile.TemporaryDirectory() as td:
        script = os.path.join(td, "echo.sh")
        with open(script, "w", encoding="utf-8", newline="\n") as handle:
            handle.write("#!/usr/bin/env bash\necho hello-$1\n")
        result = run(bash_args(script, "world"), capture_output=True)
        assert result.returncode == 0, result.returncode
        assert result.stdout.strip() == "hello-world", (result.stdout, result.stderr)
    print("self-check ok: posix_path/bash_args/decode/run")


if __name__ == "__main__":
    if "--self-check" in __import__("sys").argv:
        _self_check()
    else:
        raise SystemExit("usage: windows_test_support.py --self-check")
