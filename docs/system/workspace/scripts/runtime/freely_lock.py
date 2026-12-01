"""Cross-platform file locking for Freely.

POSIX uses fcntl.flock; Windows uses msvcrt.locking. When neither exists the
lock fails closed with RuntimeError rather than silently running lock-free.
"""
import os

try:
    import fcntl
except ImportError:
    fcntl = None
try:
    import msvcrt
except ImportError:
    msvcrt = None


def acquire(handle, blocking=True):
    if fcntl is not None:
        fcntl.flock(handle.fileno(), fcntl.LOCK_EX if blocking else fcntl.LOCK_EX | fcntl.LOCK_NB)
        return
    if msvcrt is not None:
        handle.seek(0)
        msvcrt.locking(handle.fileno(), msvcrt.LK_LOCK if blocking else msvcrt.LK_NBLCK, 1)
        return
    raise RuntimeError("no file-lock backend available (fcntl/msvcrt)")


def release(handle):
    if fcntl is not None:
        fcntl.flock(handle.fileno(), fcntl.LOCK_UN)
        return
    if msvcrt is not None:
        handle.seek(0)
        msvcrt.locking(handle.fileno(), msvcrt.LK_UNLCK, 1)
        return
    raise RuntimeError("no file-lock backend available (fcntl/msvcrt)")


def process_alive(pid):
    """Liveness check in the caller's pid namespace.

    Git Bash reports MSYS pids in $$, so ps (which agrees with that space) is
    authoritative; os.kill(pid, 0) and OpenProcess use Windows pids instead.
    """
    import subprocess

    try:
        ps = subprocess.run(["ps", "-p", str(pid)], capture_output=True)
    except OSError:
        ps = None
    if ps is not None:
        return ps.returncode == 0
    if os.name == "nt":
        return True  # cannot verify an MSYS pid -> fail closed, never steal
    try:
        os.kill(int(pid), 0)
    except OSError:
        return False
    return True
