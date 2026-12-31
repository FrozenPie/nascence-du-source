"""prompt_seat_routing P2 (J-5853): run a `shadow` row's candidate seat beside the served call.

Behind flow switch `seat_resolver` (default OFF) and only for a hand-written `mode: shadow` row in
data/prompt_seat_table.json. model_client calls arm() as a call starts and after_reply() when its reply is in; the
candidate then gets the same prompt on a background thread and both outputs go to data/prompt_seat_shadow.jsonl
(scripts/prompt_seat_shadow.py writes and scores it). The served answer is never changed or delayed. The candidate
takes no lane slot and its reply is never noted as anything he wrote. One candidate runs at a time; a call that
finds one running is not shadowed. Every function is fail-open.
"""
from __future__ import annotations

import asyncio
import contextvars
import logging
import sys
import threading
import time

logger = logging.getLogger("nascence.seat_shadow")

SWITCH = "seat_resolver"
LOG_PATH = None                      # None = the runner's own default (data/prompt_seat_shadow.jsonl)
_CANDIDATE = object()                # this context IS a shadow candidate call
_ARMED: contextvars.ContextVar = contextvars.ContextVar("nascence_seat_shadow", default=None)
_IN_FLIGHT = threading.BoundedSemaphore(1)
_local = threading.local()
_runner_obj = None


def arm(system_prompt: str, user_prompt: str, base_url: str, *, pinned: bool = False, **params) -> None:
    """Note that the call now starting has a shadow row. `params` are handed to the candidate's call_node."""
    try:
        if _ARMED.get() is _CANDIDATE:
            return
        _ARMED.set(None)
        from core import flow_switch
        if not flow_switch.on(SWITCH) or pinned:
            return
        from core import model_client, seat_table
        hint = model_client._SEAT_HINT.get()
        if hint == model_client.SEAT_PIN:
            return
        own = (__name__, model_client.__name__)
        f = sys._getframe(1)
        while f is not None and f.f_globals.get("__name__", "") in own:
            f = f.f_back
        if f is None:
            return
        obj = f.f_locals.get("self")
        found = seat_table.shadow_row(f.f_globals.get("__name__", ""),
                                      getattr(f.f_code, "co_qualname", "") or f.f_code.co_name,
                                      type(obj).__module__ if obj is not None else "",
                                      type(obj).__name__ if obj is not None else "", hint)
        if not found or seat_table.SEATS[found[1]][0] == base_url:
            return
        _ARMED.set({"pid": found[0], "seat": found[1], "system": system_prompt, "user": user_prompt,
                    "params": params, "t0": time.monotonic()})
    except Exception:
        logger.debug("seat shadow not armed", exc_info=True)


def after_reply(base_url: str, model: str, output: str) -> bool:
    """A reply arrived. True = it is a shadow candidate's own reply. Else start the candidate if one is armed."""
    try:
        job = _ARMED.get()
        if job is _CANDIDATE:
            return True
        if job is None:
            return False
        _ARMED.set(None)
        if not _IN_FLIGHT.acquire(blocking=False):
            return False
        try:
            incumbent = {"seat": base_url, "model": model, "output": output,
                         "wall_s": round(time.monotonic() - job["t0"], 3)}
            threading.Thread(target=_run, args=(job, incumbent), name="seat-shadow", daemon=True).start()
        except Exception:
            _IN_FLIGHT.release()
            raise
    except Exception:
        logger.debug("seat shadow not started", exc_info=True)
    return False


def _candidate_call(prompt_text: str, seat: str) -> str:
    from core import model_client, seat_table
    job = _local.job
    with model_client.prompt_seat(model_client.SEAT_PIN):
        return asyncio.run(model_client.with_call_label(
            f"seat_shadow:{job['pid']}",
            model_client.call_node(seat_table.SEATS[seat][0], job["system"], job["user"], **job["params"])))


def _runner():
    global _runner_obj
    if _runner_obj is None:             # one instance: the rate cap lives on it
        from scripts.prompt_seat_shadow import ShadowRunner
        _runner_obj = ShadowRunner(_candidate_call, log_path=LOG_PATH)
    return _runner_obj


def _run(job: dict, incumbent: dict) -> None:
    try:
        from core import lane_scheduler
        _ARMED.set(_CANDIDATE)
        lane_scheduler.BYPASS.set(True)
        _local.job = job
        # prompt_seat_gold_bank keys its cases on exactly this string (system, blank line, user)
        _runner().run(job["pid"], f"{job['system'] or ''}\n\n{job['user'] or ''}", incumbent, job["seat"])
    except Exception:
        logger.debug("seat shadow failed", exc_info=True)
    finally:
        _IN_FLIGHT.release()
