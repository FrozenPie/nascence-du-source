"""
Nascence - per-server lane slots (J-6493, F-7720).

core/lane_scheduler.py admits MAX_CONCURRENT (3) calls at once, counted across every model server. The hot
llama-server (:11433) has one slot (n_slots = 1), so a second and third hot call are admitted by the lane and then
queue INSIDE the server, first come first served: the lane's tiers never order them.

This module is the additive piece beside the lane. It has two parts:

  1. ALWAYS ON, memory only: it counts the calls in flight per server, and leaves a note for the latency row of each
     call: `sa` = calls already in flight on the same server when this one was admitted (what a per-server slot
     would have queued here), `sw` = seconds waited for the server slot (only when the gate is on and it waited).
  2. FLAG-GATED, default OFF (NASCENCE_LANE_PER_SERVER=1): a per-server slot count (SERVER_SLOTS, hot = 1). A call
     to a capped server waits HERE, ordered by tier then arrival, before it takes a lane slot. A waiter holds no lane
     slot, so calls to other servers are not held up behind it.

Fail-open like the lane: any error, or a wait longer than SERVER_MAX_WAIT_S, lets the call proceed.
One event loop only (the lane's); a caller that set lane_scheduler.BYPASS never reaches this module.
"""
from __future__ import annotations

import asyncio
import contextvars
import heapq
import itertools
import logging
import os
import time

logger = logging.getLogger("nascence.lane")

ENABLED = os.environ.get("NASCENCE_LANE_PER_SERVER", "0") == "1"
SERVER_SLOTS: dict = {"11433": 1}       # port -> slots the server really has; a server not named here is not gated
try:
    SERVER_MAX_WAIT_S = float(os.environ.get("NASCENCE_LANE_SERVER_MAX_WAIT_S", "90"))
except Exception:
    SERVER_MAX_WAIT_S = 90.0

_inflight: dict = {}                    # port -> calls past the lane, on their way to or inside the server
_held: dict = {}                        # port -> server slots held (gate on only)
_last_end: dict = {}                    # port -> time.monotonic() when a counted call last ended there (J-6579)
_waiters: dict = {}                     # port -> min-heap of (tier, seq, future)
_seq = itertools.count()
_stats = {"gated": 0, "waited": 0, "timed_out": 0, "errors": 0}
_NOTE: contextvars.ContextVar = contextvars.ContextVar("nascence_lane_server_note", default=None)


def server_key(base_url) -> str:
    """The port of a base url ('http://127.0.0.1:11433' -> '11433'); '' when there is none."""
    try:
        tail = str(base_url or "").rstrip("/").rsplit(":", 1)[-1]
        return tail if tail.isdigit() else ""
    except Exception:
        return ""


class _Ticket:
    __slots__ = ("key", "held", "counted", "waited")

    def __init__(self, key):
        self.key = key
        self.held = False
        self.counted = False
        self.waited = 0.0


def _pass_on(key) -> None:
    """Hand a freed server slot to the first live waiter (the slot stays held), or free it."""
    heap = _waiters.get(key)
    while heap:
        _tier, _n, fut = heapq.heappop(heap)
        if not fut.done():
            fut.set_result(True)
            return
    _held[key] = max(0, _held.get(key, 0) - 1)


async def enter(server, tier: int = 2):
    """Before the lane slot. Returns a ticket for admitted() and leave(). With the gate off this only makes the
    ticket. With it on, a call to a capped server waits its turn here, lowest tier first."""
    key = server_key(server)
    tk = _Ticket(key)
    if not (ENABLED and key):
        return tk
    try:
        cap = int(SERVER_SLOTS.get(key, 0) or 0)
        if cap <= 0:
            return tk
        _stats["gated"] += 1
        if _held.get(key, 0) < cap:
            _held[key] = _held.get(key, 0) + 1
            tk.held = True
            return tk
        _stats["waited"] += 1
        t0 = time.monotonic()
        fut = asyncio.get_running_loop().create_future()
        heapq.heappush(_waiters.setdefault(key, []), (tier, next(_seq), fut))
        try:
            await asyncio.wait_for(asyncio.shield(fut), SERVER_MAX_WAIT_S)
            tk.held = True                      # the slot was handed to me, already counted in _held
        except asyncio.TimeoutError:
            if fut.done() and not fut.cancelled():
                tk.held = True                  # handed over in the same instant the wait ran out
            else:
                fut.cancel()
                _stats["timed_out"] += 1        # fail-open: go on without a server slot
        except asyncio.CancelledError:
            if fut.done() and not fut.cancelled():
                _pass_on(key)                   # I was handed the slot and then cancelled: give it on
            else:
                fut.cancel()
            raise
        tk.waited = time.monotonic() - t0
    except asyncio.CancelledError:
        raise
    except Exception as exc:
        _stats["errors"] += 1
        logger.debug("[lane] server slot enter failed (non-fatal, proceeding): %s", exc)
    return tk


def admitted(tk) -> None:
    """After the lane slot is taken: count this call in flight on its server and leave the note for its latency row."""
    try:
        if tk is None or not tk.key:
            return
        ahead = _inflight.get(tk.key, 0)
        _inflight[tk.key] = ahead + 1
        tk.counted = True
        note = {"sa": int(ahead)}
        if tk.waited > 0:
            note["sw"] = round(tk.waited, 2)
        _NOTE.set(note)
    except Exception:
        pass


def leave(tk) -> None:
    """The call is over (or never started). Never raises."""
    try:
        if tk is None or not tk.key:
            return
        if tk.counted:
            tk.counted = False
            _inflight[tk.key] = max(0, _inflight.get(tk.key, 0) - 1)
            _last_end[tk.key] = time.monotonic()
        if tk.held:
            tk.held = False
            _pass_on(tk.key)
    except Exception as exc:
        logger.debug("[lane] server slot leave failed (non-fatal): %s", exc)


def take_note() -> dict | None:
    """The note of the call just made in this task ({sa[, sw]}), cleared on reading."""
    try:
        got = _NOTE.get()
        if got is not None:
            _NOTE.set(None)
        return got
    except Exception:
        return None


def server_quiet(server) -> dict:
    """J-6579: {inflight, idle_s} for one server (base url or port). idle_s is None when no counted call has ended
    there since start."""
    key = server_key(server) or str(server or "")
    last = _last_end.get(key)
    return {"inflight": int(_inflight.get(key, 0)), "idle_s": None if last is None else time.monotonic() - last}


def status() -> dict:
    return {"enabled": ENABLED, "slots": dict(SERVER_SLOTS), "max_wait_s": SERVER_MAX_WAIT_S,
            "inflight": dict(_inflight), "held": dict(_held),
            "waiting": {k: sum(1 for w in v if not w[2].done()) for k, v in _waiters.items()}, **_stats}
