"""core/wake_stall_probe.py (J-5467, F-6439, observe-only, switch `wake_stack_probe`, default OFF).

The sleep stack probe (core/sleep_phase0.py) only runs while a sleep heartbeat exists, so a waking-hours loop stall
leaves no stack. Here a daemon thread posts a no-op ping onto the event loop; when the ping is more than AFTER_S
overdue it appends the loop thread's Python stack (and the top frames of the other threads) to
data/wake_stall_stack_probe.jsonl, re-sampling every RESAMPLE_S while the same stall lasts. Sleep is skipped (the
sleep probe covers it). While the switch is off the thread only sleeps: nothing is posted to the loop or written.
No model calls; fail-open.
"""
from __future__ import annotations

import asyncio
import logging
import sys
import threading
import time
from pathlib import Path

logger = logging.getLogger("nascence.wake_stall_probe")

SWITCH = "wake_stack_probe"
POLL_S = 1.0
AFTER_S = 20.0
RESAMPLE_S = 20.0
MAX_ROWS = 500          # per process
DEPTH = 30              # deep enough to reach the caller above a store reader
LOG = Path(__file__).resolve().parent.parent / "data" / "wake_stall_stack_probe.jsonl"

_thread: "threading.Thread | None" = None


def start() -> None:
    """Call once from inside the running event loop. Never raises."""
    global _thread
    try:
        if _thread is not None and _thread.is_alive():
            return
        loop = asyncio.get_running_loop()
        _thread = threading.Thread(target=_watch, args=(loop, threading.get_ident()),
                                   name="wake-stack-probe", daemon=True)
        _thread.start()
    except Exception as exc:
        logger.debug("[wake_stall_probe] not started (non-fatal): %s", exc)


def _watch(loop, loop_tid: int) -> None:
    rows = 0
    ping = None             # the unanswered ping, a threading.Event
    posted = 0.0
    next_sample = 0.0
    try:
        from core import flow_switch
        while rows < MAX_ROWS and not loop.is_closed():
            time.sleep(POLL_S)
            if not flow_switch.on(SWITCH) or not loop.is_running():
                ping = None
                continue
            if ping is None or ping.is_set():
                ping = threading.Event()
                posted = time.perf_counter()
                next_sample = posted + AFTER_S
                loop.call_soon_threadsafe(ping.set)
                continue
            now = time.perf_counter()
            if now < next_sample:
                continue
            next_sample = now + RESAMPLE_S
            if _sample(loop, loop_tid, now - posted):
                rows += 1
    except Exception as exc:     # includes a closed loop and NonLiveWriteError from a non-live importer
        logger.debug("[wake_stall_probe] ended (non-fatal): %s", exc)


def _sample(loop, loop_tid: int, overdue: float) -> bool:
    from core import profile, shadow_log, sleep_phase0, sleep_task_probe
    if sleep_phase0._CURRENT is not None:
        return False
    fmt = sleep_phase0.SleepHeartbeat._fmt_stack
    frames = sys._current_frames()
    names = {t.ident: t.name for t in threading.enumerate()}
    lf = frames.get(loop_tid)
    row = {"ts": round(time.time(), 1), "kind": "waking", "overdue_s": round(overdue, 2),
           "freeze_start_ts": round(time.time() - overdue, 3),
           "loop_stack": fmt(lf, DEPTH) if lf is not None else [],
           "other_threads": {names.get(tid, str(tid)): fmt(fr, 3) for tid, fr in frames.items()
                             if tid not in (loop_tid, threading.get_ident())}}
    try:
        row["task"] = sleep_task_probe.sample(loop, lf)
    except Exception:
        pass
    return shadow_log.append(profile.guard_path(LOG), row)
