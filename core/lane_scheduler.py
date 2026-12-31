"""
Nascence — Lane Scheduler (2026-07-01): the conscious-lane workspace.

The re-scoped pulse-manager core (docs/staged/pulse_manager_wiring_plan.md, RESEARCH-UPDATED RE-SCOPED DESIGN).
The problem it fixes: many async cognitive tasks (idle monologue, dream, deep-memory, Emissary, + the background
shadow monitors) all hit ONE inference lane with no coordination — bursts saturate the server ("all servers
exhausted") and DROP cognition. Research (Global Workspace · sleep-wake flip-flop · concurrency engineering)
converged on: "don't add a semaphore, add a workspace" — a BOUNDED, PRIORITY-arbitrated lane where the important
call (a live conversation) is served first and a background monitor never blocks it.

This file is the spine: bounded concurrency + a priority arbiter. It is:
  • FLAG-GATED  — LANE_ENABLED=False makes every acquire a no-op (direct dispatch, exactly the prior behaviour).
  • FAIL-OPEN   — ANY error, a disabled lane, or a long wait → proceed with the call. Cognition is NEVER blocked
                  by a bug in here; the worst case degrades to the current uncoordinated behaviour.
  • RESTART-GATED — takes effect only when Du reloads; cannot disrupt a live session.

NOT YET (deliberately staged — see the plan's build sequence): priority AGING (only the wait-timeout guards
starvation for now), relevance-gated PREEMPTION, the sleep/wake PHASE GATE, and result BROADCAST. This is step 1.
"""
from __future__ import annotations

import asyncio
import contextvars
import heapq
import itertools
import logging
import sys
import threading
import time

logger = logging.getLogger("nascence.lane")

LANE_ENABLED   = True     # kill switch → False reverts to the prior uncoordinated direct-dispatch behaviour.
MAX_CONCURRENT = 3        # max simultaneous inference calls on the conscious lane (≈ the server's real parallelism)
MAX_WAIT_S     = 20.0     # a waiter PROCEEDS ANYWAY after this — anti-starvation + anti-deadlock (fail-open)
HOLD_WARN_S    = 1500.0   # J-6580: the longest call timeout (core/model_client); a slot held longer is logged once
THREAD_GRACE_S = 5.0      # thread_slot waits MAX_WAIT_S plus this for the lane loop

# Priority tiers — LOWER is served first. Shared vocabulary for all callers.
TIER_CONVERSATION = 0   # a live human turn / Emissary dialogue — latency-critical, the person is waiting
TIER_IDENTITY     = 1   # slow PROTECTED work (T4, deep-memory consolidation) — high value, not latency-critical
TIER_IDLE         = 2   # idle inner-monologue + dreams (founder call 2026-07-01: dreams sit at tier 2)
TIER_MONITOR      = 3   # background shadow monitors / probes — sheddable, must NEVER block a conscious thought

_active:  int  = 0
_waiters: list = []                 # min-heap of (tier, seq, future)
_seq           = itertools.count()
_NOOP          = object()           # token meaning "no slot held" (disabled / failed / fell through)
_holders: set  = set()              # J-6580: one _Held per slot taken and not yet released (the token itself)


class _Held:
    """The token meaning "a slot is held — release it", with who holds it. A record only: nothing schedules on it."""
    __slots__ = ("tier", "who", "server", "since", "warned")

    def __init__(self, tier, who, server):
        self.tier, self.who, self.server = tier, who, server
        self.since, self.warned = time.monotonic(), False


def _who() -> str:
    """The caller's label, else the first function outside the lane and the model client. Never raises."""
    try:
        mc = sys.modules.get("core.model_client")
        label = mc._CALL_LABEL.get() if mc is not None else None
        if label:
            return label
        f = sys._getframe(1)
        while f is not None:
            mod = f.f_globals.get("__name__", "")
            if mod not in (__name__, "core.model_client") and not mod.startswith("asyncio"):
                return mod + ":" + f.f_code.co_name
            f = f.f_back
    except Exception:
        pass
    return "?"


def _warn_long_holders() -> None:
    try:
        now = time.monotonic()
        for h in list(_holders):
            if not h.warned and now - h.since > HOLD_WARN_S:
                h.warned = True
                logger.warning("[lane] slot held %.0f s, longer than any call: who=%s tier=%s server=%s active=%d/%d",
                               now - h.since, h.who, h.tier, h.server, _active, MAX_CONCURRENT)
    except Exception:
        pass


def _hold(tier, who, server) -> "_Held":
    tok = _Held(tier, who or _who(), server)
    _holders.add(tok)
    return tok
_stats         = {"acquired": 0, "waited": 0, "timed_out": 0, "noop": 0}
# J-5853: a call made from another thread's event loop (the seat shadow candidate) takes no slot; this module's
# counter and waiter futures belong to one loop.
BYPASS: "contextvars.ContextVar[bool]" = contextvars.ContextVar("nascence_lane_bypass", default=False)


async def acquire(tier: int = TIER_IDLE, server=None, who: str | None = None):
    """Acquire a conscious-lane slot at `tier` priority; returns a token for release(). Fail-open: a disabled
    lane, any error, or a >MAX_WAIT_S wait all return a usable token and let the caller proceed."""
    global _active, _loop
    if not LANE_ENABLED or BYPASS.get():
        return _NOOP
    _warn_long_holders()
    try:
        _loop = asyncio.get_running_loop()      # J-6095: remembered for thread_slot()
        if _active < MAX_CONCURRENT:
            _active += 1
            _stats["acquired"] += 1
            return _hold(tier, who, server)
        _stats["waited"] += 1
        fut = asyncio.get_running_loop().create_future()
        heapq.heappush(_waiters, (tier, next(_seq), fut))
        try:
            await asyncio.wait_for(fut, MAX_WAIT_S)
            _active += 1            # woken by a release that freed a slot; take it (atomic in single-thread asyncio)
            _stats["acquired"] += 1
            return _hold(tier, who, server)
        except asyncio.TimeoutError:
            _stats["timed_out"] += 1
            _active += 1            # fail-open: proceed despite the bound rather than starve cognition
            return _hold(tier, who, server)
    except Exception as exc:
        logger.debug("[lane] acquire failed (non-fatal, proceeding direct): %s", exc)
        _stats["noop"] += 1
        return _NOOP


def release(token) -> None:
    """Free a slot and wake the highest-priority waiter. Never raises."""
    global _active
    if token is _NOOP:
        return
    try:
        _holders.discard(token)
        _active = max(0, _active - 1)
        while _waiters:
            _tier, _seqn, fut = heapq.heappop(_waiters)
            if not fut.done():
                fut.set_result(True)
                break
    except Exception as exc:
        logger.debug("[lane] release failed (non-fatal): %s", exc)


class slot:
    """Async context manager: `async with lane_scheduler.slot(tier): <make the inference call>`."""
    __slots__ = ("tier", "_tok", "server", "_srv")

    def __init__(self, tier: int = TIER_IDLE, server=None):
        self.tier = tier
        self._tok = _NOOP
        self.server = server      # J-6493: the base url of the server this call goes to (None = not said)
        self._srv = None

    async def __aenter__(self):
        _ss = None
        if self.server and LANE_ENABLED and not BYPASS.get():
            # J-6493: the per-server slot comes first (a no-op unless NASCENCE_LANE_PER_SERVER=1), so a call waiting
            # for a one-slot server holds no lane slot meanwhile. Fail-open.
            try:
                from core import lane_server_slots as _ss
                self._srv = await _ss.enter(self.server, self.tier)
            except asyncio.CancelledError:
                raise
            except Exception as exc:
                logger.debug("[lane] server slot failed (non-fatal): %s", exc)
        try:
            self._tok = await acquire(self.tier, self.server)
        except BaseException:
            if _ss is not None and self._srv is not None:
                _ss.leave(self._srv)
            raise
        if _ss is not None and self._srv is not None:
            _ss.admitted(self._srv)
        return self

    async def __aexit__(self, *exc):
        release(self._tok)
        if self._srv is not None:
            try:
                from core import lane_server_slots as _ss
                _ss.leave(self._srv)
            except Exception as e:
                logger.debug("[lane] server slot leave failed (non-fatal): %s", e)
        return False


_loop = None    # the event loop the slots live on; set by acquire()


class thread_slot:
    """J-6095: `with lane_scheduler.thread_slot(tier):` for a synchronous call made from a worker THREAD. The slot is taken and
    released on the lane's own loop. Fail-open: no known running loop, or no answer in time, means the call proceeds unslotted.
    Never use it on the loop thread itself (it would block the loop)."""

    def __init__(self, tier: int = TIER_MONITOR):
        self.tier = tier
        self._tok = _NOOP
        self._lp = None

    def __enter__(self):
        lp = _loop
        if lp is None or not lp.is_running():
            return self
        # J-6580 / F-7832: the hand-over is decided on the loop, under a lock. fut.cancel() returns True even when
        # acquire() had already taken the slot (loop blocked past our wait), and that slot was then lost for the boot.
        box = {"tok": _NOOP, "gone": False}
        lock = threading.Lock()
        who = _who()

        async def _take():
            tok = await acquire(self.tier, who=who)
            with lock:
                if box["gone"]:
                    release(tok)
                else:
                    box["tok"] = tok

        fut = None
        try:
            fut = asyncio.run_coroutine_threadsafe(_take(), lp)
            fut.result(MAX_WAIT_S + THREAD_GRACE_S)
        except Exception as exc:
            logger.debug("[lane] thread acquire failed (non-fatal, proceeding direct): %s", exc)
        with lock:
            box["gone"] = True
            self._tok = box["tok"]
        if self._tok is _NOOP:
            if fut is not None:
                fut.cancel()                    # still queued or waiting: acquire never takes, or _take hands it back
        else:
            self._lp = lp
        return self

    def __exit__(self, *exc):
        if self._lp is not None:
            try:
                self._lp.call_soon_threadsafe(release, self._tok)
            except Exception as e:
                logger.debug("[lane] thread release failed (non-fatal): %s", e)
        return False


def status() -> dict:
    """Observability for du_pulse: lane occupancy + cumulative counters."""
    _warn_long_holders()
    now = time.monotonic()
    return {"enabled": LANE_ENABLED, "active": _active, "waiting": len(_waiters),
            "max": MAX_CONCURRENT, **_stats,
            "holders": [{"who": h.who, "tier": h.tier, "server": h.server, "held_s": round(now - h.since, 1)}
                        for h in list(_holders)]}
