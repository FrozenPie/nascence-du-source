"""
Nascence -- cross-process advisory lock for state-file writes (J-4719, F-5492, Phase 1d)
=========================================================================================
store_persist serialises writers INSIDE one process (a per-path threading.Lock). Several processes can write
data/ at once (Du, the Control Panel, scripts such as merge_frontier_variants, restore scripts), and a second
process's .tmp + os.replace can interleave with the first's .tmp and .prev rotation. This is the missing piece:
an advisory byte-range lock on <file>.lock (msvcrt on Windows, fcntl elsewhere), held for the length of one write.

Default OFF. NASCENCE_STATE_XLOCK=1|on enables it (read at call time; restart-gated for Du). FAIL-OPEN: if the lock
cannot be taken within TIMEOUT_S the write goes ahead without it and a WARNING says so, so a stuck lock file can
never stop Du saving. The lock file is never deleted (deleting a lock file is itself a race) and stays empty.
It protects a WRITE, not a read-modify-write across processes: a script that loads, edits and saves must hold
xlock(path, suffix=".rmw.lock") around the whole sequence (a DIFFERENT lock file from the per-write one, because the
writes inside the sequence take the per-write lock and a second handle on the same lock file would block itself).
"""
from __future__ import annotations

import logging
import os
import time
from contextlib import contextmanager
from pathlib import Path

_LOG = logging.getLogger("nascence.xlock")
TIMEOUT_S = 5.0
POLL_S = 0.02
_ON = ("1", "on", "true", "yes")


def xlock_on() -> bool:
    return os.environ.get("NASCENCE_STATE_XLOCK", "").strip().lower() in _ON


def lock_path_for(path: Path, suffix: str = ".lock") -> Path:
    path = Path(path)
    return path.with_name(path.name + suffix)


def _try_lock(fd: int) -> bool:
    try:
        if os.name == "nt":
            import msvcrt
            os.lseek(fd, 0, os.SEEK_SET)
            msvcrt.locking(fd, msvcrt.LK_NBLCK, 1)
        else:
            import fcntl
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        return True
    except OSError:
        return False


def _unlock(fd: int) -> None:
    try:
        if os.name == "nt":
            import msvcrt
            os.lseek(fd, 0, os.SEEK_SET)
            msvcrt.locking(fd, msvcrt.LK_UNLCK, 1)
        else:
            import fcntl
            fcntl.flock(fd, fcntl.LOCK_UN)
    except OSError:
        pass


@contextmanager
def xlock(path: Path, timeout: float | None = None, force: bool = False, suffix: str = ".lock"):
    """Hold the cross-process lock for `path` (when NASCENCE_STATE_XLOCK is on, or force=True). Yields True if the
    lock is held, False if disabled or it could not be taken in time (fail-open). Never raises."""
    fd = None
    held = False
    if force or xlock_on():
        wait = TIMEOUT_S if timeout is None else timeout
        try:
            fd = os.open(str(lock_path_for(path, suffix)), os.O_RDWR | os.O_CREAT)
            deadline = time.monotonic() + wait
            while True:
                if _try_lock(fd):
                    held = True
                    break
                if time.monotonic() >= deadline:
                    _LOG.warning("[xlock] could not lock %s within %.1fs; writing WITHOUT the cross-process lock "
                                 "(fail-open). J-4719.", lock_path_for(path, suffix).name, wait)
                    break
                time.sleep(POLL_S)
        except Exception as exc:
            _LOG.warning("[xlock] lock setup for %s failed (%s: %s); continuing without it. J-4719.",
                         Path(path).name, type(exc).__name__, exc)
    try:
        yield held
    finally:
        if fd is not None:
            if held:
                _unlock(fd)
            try:
                os.close(fd)
            except OSError:
                pass
