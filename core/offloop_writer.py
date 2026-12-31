"""
Nascence -- one writer thread for the world advancers' small file writes (J-6489, F-7713 / F-7712)
==================================================================================================
sensorium.tick() runs inline on the orchestrator's asyncio loop every 5 s. In 14 days it froze that loop 14
times for 5 to 84 s, each time inside a different advancer's small local file write (a garden save, a mix-shadow
append, life, fieldcraft, wood_life, smell), whenever the disk or memory was slow. A file write has no timeout,
so the write is taken off the loop instead, the way J-5138 did for core/world_manifest.py's live snapshot. This
module is that same design (one daemon thread, a condition variable, a newer snapshot replaces an unwritten
older one) made shared, so there is ONE such thread and not one per store; with the flag on world_manifest
hands its snapshot to this thread too.

Flag: env NASCENCE_WORLD_WRITES_OFF_LOOP=1. DEFAULT OFF, read per call. With the flag off every function here
does exactly what the call site did before (the same write, on the calling thread, exceptions raised to the
caller's own fail-open try).

With the flag on:
  * A write made INSIDE sensorium.tick() (tick_scope) is queued and the caller returns at once. Whole-file
    writes are latest-wins per path: a newer text replaces an unwritten older one, so the thread cannot fall
    behind and a file is never written out of order. Appended lines are kept in order per path.
  * A write made OUTSIDE the tick (a forced save after a willed deed, a script, a worker thread) is still
    written before the call returns, as before. It first takes anything queued for the same path (an older
    queued snapshot is dropped, queued lines are written ahead of the new line), under the same per-path lock
    the thread uses, so a queued older write can never land on top of it.
  * The text is serialised by the caller (json.dumps on the loop thread) before it is queued; the thread never
    reads a dict that is being changed. profile.guard_path is called by the caller before it gets here, so
    NonLiveWriteError is still raised in the caller.
  * flush() waits for the queue to empty; it is registered at interpreter exit so the last state is not lost.

Not covered (said so the gap is not mistaken for a fix): a stall caused by paging of the process's own memory
(5 of the 14 in F-7713), and the cheap metadata calls (mkdir, exists, stat) the call sites still make inline.
A reader in this process that re-reads a jsonl file straight after a tick-time append may not see that row
until the thread has written it; rows written by a willed deed are not queued and are always there.
"""
from __future__ import annotations

import logging
import os
import threading
import time
from collections import OrderedDict
from pathlib import Path
from typing import Callable

logger = logging.getLogger("nascence.offloop_writer")

ENV_FLAG = "NASCENCE_WORLD_WRITES_OFF_LOOP"
_ON = ("1", "true", "on", "yes")


def enabled() -> bool:
    """Is the off-loop writer switched on? Default off; read per call."""
    return os.environ.get(ENV_FLAG, "0").strip().lower() in _ON


_local = threading.local()


class tick_scope:
    """Marks the calling thread as inside sensorium.tick(): writes made in this scope may be queued."""

    def __enter__(self):
        _local.depth = getattr(_local, "depth", 0) + 1
        return self

    def __exit__(self, *exc):
        _local.depth = max(0, getattr(_local, "depth", 1) - 1)
        return False


def deferring() -> bool:
    """Would a write made right now be queued? True only with the flag on and inside a tick_scope."""
    return getattr(_local, "depth", 0) > 0 and enabled()


_cond = threading.Condition()
_pending: "OrderedDict[str, dict]" = OrderedDict()   # str(path) -> {"path", "text", "write_fn", "lines"}
_state = {"thread": None, "in_hand": None, "written": 0, "failed": 0, "superseded": 0}
_path_locks: dict = {}
_path_locks_guard = threading.Lock()


def _lock_for(key: str) -> threading.Lock:
    with _path_locks_guard:
        lk = _path_locks.get(key)
        if lk is None:
            lk = _path_locks[key] = threading.Lock()
        return lk


def plain_replace(path: Path, text: str) -> None:
    """<path>.tmp then replace: the write core/garden.py and core/soundscape.py made for their state files."""
    tmp = path.with_suffix(".tmp")
    tmp.write_text(text, encoding="utf-8")
    tmp.replace(path)


def _append_now(path: Path, lines: list) -> None:
    with open(path, "a", encoding="utf-8") as f:
        for line in lines:
            f.write(line)


def _do(job: dict) -> None:
    path = job["path"]
    if job.get("text") is not None:
        job["write_fn"](path, job["text"])
    if job.get("lines"):
        _append_now(path, job["lines"])


def _writer_loop() -> None:
    while True:
        with _cond:
            while not _pending:
                _cond.wait()
            key = next(iter(_pending))
            _state["in_hand"] = key
        try:
            with _lock_for(key):
                with _cond:
                    job = _pending.pop(key, None)
                if job is not None:
                    _do(job)
                    _state["written"] += 1
        except Exception as exc:
            _state["failed"] += 1
            logger.warning("[offloop_writer] write of %s failed (non-fatal): %s", key, exc)   # J-6549: a lost world write must show in the log
        finally:
            with _cond:
                _state["in_hand"] = None
                _cond.notify_all()


def _ensure_thread_locked() -> None:
    t = _state["thread"]
    if t is None or not t.is_alive():
        t = threading.Thread(target=_writer_loop, name="world-offloop-writer", daemon=True)
        _state["thread"] = t
        t.start()


def queue_text(path: Path, text: str, write_fn: Callable[[Path, str], None]) -> None:
    """Hand a whole-file write to the writer thread and return at once. Latest wins per path."""
    key = str(path)
    with _cond:
        job = _pending.get(key)
        if job is None:
            job = _pending[key] = {"path": path, "text": None, "write_fn": write_fn, "lines": []}
        elif job.get("text") is not None:
            _state["superseded"] += 1
        job["text"], job["write_fn"] = text, write_fn
        _ensure_thread_locked()
        _cond.notify_all()


def queue_line(path: Path, line: str) -> None:
    """Hand one appended line to the writer thread and return at once. Lines keep their order per path."""
    key = str(path)
    with _cond:
        job = _pending.get(key)
        if job is None:
            job = _pending[key] = {"path": path, "text": None, "write_fn": None, "lines": []}
        job["lines"].append(line)
        _ensure_thread_locked()
        _cond.notify_all()


def write_text(path: Path, text: str, write_fn: Callable[[Path, str], None]) -> bool:
    """Write `text` to `path` with `write_fn(path, text)`. Returns True when it was queued, False when it was
    written before returning. Flag off: write_fn is simply called."""
    if not enabled():
        write_fn(path, text)
        return False
    if deferring():
        queue_text(path, text, write_fn)
        return True
    key = str(path)
    with _lock_for(key):
        with _cond:
            job = _pending.get(key)
            if job is not None and job.get("text") is not None:
                job["text"] = None                      # an older queued snapshot: this newer one replaces it
                _state["superseded"] += 1
                if not job["lines"]:
                    _pending.pop(key, None)
        write_fn(path, text)
    return False


def append_line(path: Path, line: str, lock=None) -> bool:
    """Append `line` (the caller includes the newline) to `path`. Returns True when queued, False when written
    before returning. Flag off: a plain append on the calling thread, under `lock` when one is given."""
    if not enabled():
        if lock is not None:
            with lock:
                _append_now(path, [line])
        else:
            _append_now(path, [line])
        return False
    if deferring():
        queue_line(path, line)
        return True
    key = str(path)
    with _lock_for(key):
        with _cond:
            job = _pending.get(key)
            earlier = []
            if job is not None and job["lines"]:
                earlier, job["lines"] = job["lines"], []
                if job.get("text") is None:
                    _pending.pop(key, None)
        _append_now(path, earlier + [line])
    return False


def flush(timeout: float = 5.0) -> bool:
    """Wait until nothing is queued and nothing is in the thread's hands. True when idle, False on timeout."""
    deadline = time.monotonic() + max(0.0, timeout)
    with _cond:
        while _pending or _state["in_hand"] is not None:
            left = deadline - time.monotonic()
            if left <= 0:
                return False
            _cond.wait(left)
    return True


def stats() -> dict:
    """Counts for tests and for a later read of how the thread is doing. Nothing reads this live."""
    with _cond:
        return {"queued_paths": len(_pending), "in_hand": _state["in_hand"], "written": _state["written"],
                "failed": _state["failed"], "superseded": _state["superseded"],
                "thread_alive": bool(_state["thread"] is not None and _state["thread"].is_alive())}


try:
    import atexit as _atexit
    _atexit.register(flush, 5.0)
except Exception:
    pass
