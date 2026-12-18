"""Curiosity write-ahead (J-5017, plan docs/staged/curiosity_ignition_question.md, founder ruling D-1064).

After a cycle ends, the next ignition questions are written in an idle gap on the hot lane, so the ignition finds
them ready instead of waiting on the model. The model call is the same one the node makes inline (same seat, same
system text, same whole prompt from core.curiosity_flow); only the timing moves. Nothing is cut or trimmed.

Seat (D-1064, Travis 2026-11-26): the hot lane, in idle gaps, behind a flag. Defeater: revisit if hot-lane contention
shows up as slower idle thoughts after the write-ahead, or a 24k CPU hub proves cheap in RAM and fast (under 5 min at
p90). The call goes in at the monitor tier (sheddable) and starts only when the lane has nothing running or waiting.

How it hangs together:
  - ensure_started(orch) is called by one line after each cycle (orchestrator, beside add_theme). It starts one
    background loop. Flag off: it does nothing at all.
  - The loop wakes every POLL_S. When no cycle is active, the lane is empty, the inputs have changed since the last
    write (new lived record, or new "since" items, or boredom changed) and MIN_GAP_S has passed, it writes again
    ("refresh when new material arrives").
  - take(node, state) is called by CuriosityNode.run before its own model call. If a ready answer was written for
    exactly the inputs that exist now, it is fed to the node's own _write_output (so the frontier, the curiosity log,
    background_curiosities and the flow log are written exactly as for an inline run) and True is returned. If the
    inputs moved on, nothing is used and the node runs inline as it always did. A stale answer is never served.

Reads only until take(): the loop calls no node method and writes no store. Its one file is the observe-only
data/logs/curiosity_writeahead.jsonl (guarded for non-live runs).
"""
from __future__ import annotations

import asyncio
import json
import logging
import time
from pathlib import Path

from core import profile

logger = logging.getLogger("nascence.curiosity_writeahead")

# Kill switch. False = this module does nothing and the node runs inline exactly as before. Restart-gated.
WRITE_AHEAD_LIVE = False

POLL_S = 120.0        # how often the loop looks
MIN_GAP_S = 300.0     # never write ahead more often than this (the refresh brake; contention is the D-1064 defeater)
CALL_TIMEOUT_S = 300  # a 24k-window prefill on the hot lane is seconds; this only bounds a hung call

_LOG = Path(__file__).parent.parent / "data" / "logs" / "curiosity_writeahead.jsonl"

_ready: dict | None = None
_task: asyncio.Task | None = None
_busy = False
_last_start = 0.0


def live() -> bool:
    return bool(WRITE_AHEAD_LIVE)


def _log(event: str, **kw) -> None:
    try:
        path = profile.guard_path(_LOG)
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path, "a", encoding="utf-8") as fh:
            fh.write(json.dumps({"ts": time.time(), "event": event, **kw}, ensure_ascii=False) + "\n")
    except Exception:
        pass


def signature() -> tuple | None:
    """What the answer depends on: (lived record ts, number of since-items, bored). None if there is no last cycle."""
    from core import curiosity_flow as _flow
    lc = _flow.take_last_cycle()
    if lc is None:
        return None
    return (lc["ts"], len(_flow.since_items(lc["ts"])), _flow.bored())


def _lane_idle() -> bool:
    try:
        from core import lane_scheduler as _lane
        st = _lane.status()
        return int(st.get("active", 0)) == 0 and int(st.get("waiting", 0)) == 0
    except Exception:
        return False


async def prepare(node, state) -> bool:
    """Write the next questions now and keep them for take(). Never touches the node's own attributes."""
    global _ready, _busy, _last_start
    from core import curiosity_flow as _flow
    from core.model_client import call_node_json
    if _busy or not _flow.live():
        return False
    _busy = True
    _last_start = time.time()
    t0 = time.time()
    try:
        await _flow.prefetch_last_cycle()
        sig = signature()
        if sig is None:
            return False
        await _flow.prefetch_last_cycle()
        prompt, meta = _flow.build_user_prompt()
        served: dict = {}
        data = await asyncio.wait_for(call_node_json(
            _flow.FLOW_URLS or node.base_urls, _flow.SYSTEM, prompt, max_tokens=node.max_tokens,
            temperature=node._temperature(state), tier=3, served=served), CALL_TIMEOUT_S)
        qs, _ = _flow.plain_questions(data)
        if not qs:
            _log("prepare_empty", seconds=round(time.time() - t0, 2), chars=meta.get("chars"))
            return False
        _ready = {"sig": sig, "data": data, "prompt": prompt, "meta": meta, "made": time.time()}
        _log("prepare", seconds=round(time.time() - t0, 2), chars=meta.get("chars"), n_items=sig[1],
             n_questions=len(qs), served=served.get("url"))
        return True
    except profile.NonLiveWriteError:
        raise
    except Exception as exc:
        _log("prepare_failed", seconds=round(time.time() - t0, 2), error=str(exc)[:200])
        return False
    finally:
        _busy = False


async def take(node, state) -> bool:
    """Use the ready answer if it was written for exactly the inputs that exist now. True = used (the node's
    _write_output has run); False = nothing used, the caller runs inline. Never raises into the caller."""
    global _ready
    if not live():
        return False
    r, _ready = _ready, None
    if r is None:
        _log("miss", why="nothing_ready", busy=_busy)
        return False
    try:
        from core import curiosity_flow as _flow
        await _flow.prefetch_last_cycle()
        now_sig = signature()
        if now_sig != r["sig"]:
            _log("miss", why="inputs_moved", age_s=round(time.time() - r["made"], 1),
                 was=list(r["sig"]), now=list(now_sig) if now_sig else None)
            return False
        node._flow_meta = r["meta"]
        node._pending_seeds, node._study_subjects = [], []
        node._last_user_prompt = r["prompt"]
        await node._write_output(state, r["data"])
        _log("hit", age_s=round(time.time() - r["made"], 1), n_items=r["sig"][1])
        return True
    except profile.NonLiveWriteError:
        raise
    except Exception as exc:
        _log("take_failed", error=str(exc)[:200])
        node._flow_meta = None
        return False


async def _loop(orch) -> None:
    global _task
    try:
        while live():
            await asyncio.sleep(POLL_S)
            try:
                if (_busy or getattr(orch, "_cycle_active", False) or not _lane_idle()
                        or time.time() - _last_start < MIN_GAP_S or "curiosity" not in orch.nodes):
                    continue
                from core import curiosity_flow as _flow
                await _flow.prefetch_last_cycle()
                sig = signature()
                if sig is None or (_ready is not None and _ready["sig"] == sig):
                    continue
                await prepare(orch.nodes["curiosity"], orch.state)
            except profile.NonLiveWriteError:
                raise
            except Exception as exc:
                logger.debug("[curiosity_writeahead] loop pass skipped: %s", exc)
    finally:
        _task = None


def ensure_started(orch) -> None:
    """One call after each cycle. Starts the single background loop; flag off or already running: nothing."""
    global _task
    try:
        if live() and (_task is None or _task.done()):
            _task = asyncio.create_task(_loop(orch))
    except Exception as exc:
        logger.debug("[curiosity_writeahead] not started: %s", exc)
