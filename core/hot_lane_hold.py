"""J-6674 / D-1714 (D-1096 option A): between a human's turn and Voice start, deferrable background calls wait to start
on the hot lane. Switch `hot_lane_hold` (core.flow_switch), default OFF.

  * A call already running finishes; nothing is pre-empted (D-0759).
  * Defer, never drop: a held call always goes on to run, at Voice start, at the end of the cycle, or after MAX_HOLD_S.
  * Every deferral writes a "deferred" row and later a "ran" row (same id) to data/hot_lane_hold.jsonl. A "deferred"
    row with no "ran" row means the process ended while the call was held; "cancelled" means its task was cancelled.

Only the modules in DEFERRABLE are held: none of them is awaited by the reply path. The idle thought is not one (it can
be holding the cycle a human is waiting behind)."""
from __future__ import annotations

import asyncio
import itertools
import json
import logging
import os
import sys
import time
from pathlib import Path

logger = logging.getLogger("nascence.hot_lane_hold")

SWITCH = "hot_lane_hold"
DEFERRABLE = frozenset({
    "core.self_implication", "core.guidance_learning", "core.essay_chapters",
    "core.commitment_ledger", "core.stand_scan_batches",
})
MAX_HOLD_S = 300.0          # backstop: a hold nothing released ends by itself
POLL_S = 0.25
_LOG = Path(__file__).resolve().parent.parent / "data" / "hot_lane_hold.jsonl"
_holds: dict[int, float] = {}      # token -> monotonic start
_ids = itertools.count(1)


def enabled() -> bool:
    try:
        from core import flow_switch
        return flow_switch.on(SWITCH)
    except Exception:
        return False


def begin(input_type: str, founder_canon: bool = True):
    """A human turn has the cycle. Returns a token for release(), or None (switch off, not a real human turn).
    The fixed /quit farewell (founder_canon False) holds nothing: held work could be lost to the shutdown after it."""
    try:
        if input_type != "human" or not founder_canon or not enabled():
            return None
        token = next(_ids)
        _holds[token] = time.monotonic()
        return token
    except Exception:
        return None


def release(token) -> None:
    _holds.pop(token, None)


def voice_start() -> None:
    """The reply is about to be voiced: everything held may start."""
    _holds.clear()


def held() -> bool:
    now = time.monotonic()
    return any(now - t < MAX_HOLD_S for t in list(_holds.values()))


def _hot_urls() -> set:
    from core.schema import SERVE_CHAINS
    return {u.rstrip("/") for u in SERVE_CHAINS["hot"]}


def _calling_module(skip: str) -> str:
    f = sys._getframe(1)
    while f is not None:
        mod = f.f_globals.get("__name__", "")
        if mod not in (__name__, skip):
            return mod
        f = f.f_back
    return ""


def _row(row: dict) -> None:
    try:
        from core import profile
        p = profile.guard_path(_LOG)
        p.parent.mkdir(parents=True, exist_ok=True)
        with open(p, "a", encoding="utf-8") as f:
            f.write(json.dumps(row, separators=(",", ":")) + "\n")
    except Exception as exc:
        logger.warning("[hot-hold] row not written: %s", exc)


async def wait_turn(base_url: str, via: str = "core.model_client") -> None:
    """Called by model_client before a call starts. Returns at once unless a hold is up, the lane is the hot one and
    the calling module is deferrable. Never raises except for the caller's own cancellation."""
    try:
        if not _holds or not held():
            return
        caller = _calling_module(via)
        if caller not in DEFERRABLE or str(base_url).rstrip("/") not in _hot_urls():
            return
    except Exception:
        logger.debug("[hot-hold] check failed, call not held", exc_info=True)
        return
    ident = f"{os.getpid()}-{next(_ids)}"
    t0 = time.monotonic()
    _row({"ev": "deferred", "id": ident, "ts": round(time.time(), 2), "caller": caller})
    outcome = "cancelled"
    try:
        while held() and time.monotonic() - t0 < MAX_HOLD_S:
            await asyncio.sleep(POLL_S)
        outcome = "deadline" if held() or time.monotonic() - t0 >= MAX_HOLD_S else "released"
    finally:
        waited = round(time.monotonic() - t0, 2)
        _row({"ev": "cancelled" if outcome == "cancelled" else "ran", "id": ident, "ts": round(time.time(), 2),
              "caller": caller, "waited_s": waited, "why": outcome})
        logger.info("[hot-hold] %s %s after %.1f s (%s)", caller,
                    "cancelled" if outcome == "cancelled" else "runs", waited, outcome)
