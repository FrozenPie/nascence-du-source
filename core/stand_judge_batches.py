"""J-5630 / D-1296 (Travis), F-6546: the stand-drop judge reads the deed record in several calls, off the scan lock.

Switch `stand_batches` (core/flow_switch.py), default OFF. It covers BOTH halves of the ruling:
  * batching: the deeds go in window-sized batches of WHOLE entries; any batch that finds a real defeater lets the
    stand drop. Nothing is cut, and no entry is left out to make a call fit.
  * holding: a failed or unreadable call, or an entry too big for every judge lane, HOLDS the stand (unless another
    batch found a real defeater). With the switch off the old fail-open path in commitment_ledger is untouched.

While the judge runs the stand stays held; the verdict is applied afterwards under the scan lock. A restart in between
leaves the stand held. Only the judge's own chain is ever used: never "background" or "hot" (the generator's family).
"""
from __future__ import annotations

import asyncio
import logging
import time

logger = logging.getLogger("nascence.commitment")

SWITCH = "stand_batches"
_MAX_TOKENS = 150
# J-6041 / F-7011: the CPU judge hub serves one request at a time and the client clock counts the wait in its queue.
# On 12-12 calls on :11440 took up to about 2 minutes each, so the default 120 s was spent mostly behind other calls
# and all 7 batch failures were that timeout. This judge runs as its own task off the scan lock: a long wait costs
# nothing but the stand staying held until the answer.
_TIMEOUT_S = 600
_MARGIN_TOKENS = 200          # chat template and role markers
_CHARS_PER_TOKEN = 3          # the same estimate core.model_client._cap_prompt uses
_SEP = "; "
_NO_DEEDS = "(no deeds on record)"

_pending: set = set()         # stand ids with a judge running: one at a time per stand
_tasks: set = set()           # strong refs so a task is not garbage-collected mid-call


def _head(c: dict, why: str) -> str:
    return (f"COMMITMENT: {c.get('statement','')}\nSCOPE: {c.get('scope','')}\n"
            f"CLAIMED REASON TO DROP: {why}\nDEED RECORD SINCE IT WAS TAKEN: ")


def _room(url: str, fixed_chars: int) -> int:
    """Characters of deed text that fit beside the fixed part of the prompt on this lane."""
    from core.model_client import _num_ctx_for
    return (_num_ctx_for(url) - _MAX_TOKENS - _MARGIN_TOKENS) * _CHARS_PER_TOKEN - fixed_chars


def plan_batches(entries: list, lanes: list, fixed_chars: int) -> tuple[list, int]:
    """([(lane_url, deed_text), ...], number of entries no lane can take). Entries are packed whole, in order, for the
    first lane. An entry too big for it goes ALONE and whole to the first later lane of the judge chain that fits."""
    batches: list = []
    unfit = 0
    cur: list = []
    size = 0
    room = _room(lanes[0], fixed_chars)
    for e in entries:
        if len(e) > room:
            other = next((u for u in lanes[1:] if len(e) <= _room(u, fixed_chars)), None)
            if other:
                batches.append((other, e))
            else:
                unfit += 1
            continue
        add = len(e) + (len(_SEP) if cur else 0)
        if cur and size + add > room:
            batches.append((lanes[0], _SEP.join(cur)))
            cur, size, add = [], 0, len(e)
        cur.append(e)
        size += add
    if cur:
        batches.append((lanes[0], _SEP.join(cur)))
    return batches, unfit


async def judge(c: dict, why: str) -> dict:
    """{"verdict": True | False | None, "cls", "why", "error", "batches", "failed", "unfit", "per_batch"}. True = one
    batch found a real defeater. False = every entry was read and no batch did. None = hold: something was not read.
    "per_batch" is log only (J-6041, D-1296's defeater): one row per batch CALLED; batches after the first yes are not
    called, so they have no row. Never raises."""
    out = {"verdict": None, "cls": "", "why": "", "error": "", "batches": 0, "failed": 0, "unfit": 0, "per_batch": []}
    try:
        from core import commitment_ledger as cl
        from core.model_client import call_node_json
        from core.schema import SERVE_CHAINS
        lanes = list(SERVE_CHAINS.get("judge_mixtral") or [])
        if not lanes:
            out["error"] = "no_judge_lane"
            return out
        from core import enactments_offloop
        ens = await enactments_offloop.recent(c.get("held_since", 0))     # J-5980
        entries = [f"[{e['origin']}] {e['content'] or ''}"
                   for e in cl._flow_cut(ens, 5, "commitment_ledger._judge_defeater.deeds")]
        head = _head(c, why)
        batches, out["unfit"] = plan_batches(entries or [_NO_DEEDS], lanes, len(cl._JUDGE_SYS) + len(head))
        out["batches"] = len(batches)
        if out["unfit"]:
            out["error"] = "entry_over_window"
            logger.warning("[commitment] PROMPT OVER BUDGET: %d deed entr(y/ies) fit no judge lane; not sent, not cut. "
                           "The stand holds unless another batch finds a defeater: %s",
                           out["unfit"], c.get("statement", ""))
        for n, (url, deeds) in enumerate(batches, 1):
            row = {"n": n, "lane": url, "chars": len(head) + len(deeds), "legitimate": None, "class": "",
                   "latency_s": 0.0, "error": None}
            out["per_batch"].append(row)
            t0 = time.time()
            try:
                data = await call_node_json([url], cl._JUDGE_SYS, head + deeds, max_tokens=_MAX_TOKENS,
                                            temperature=0.2, tier=3, timeout=_TIMEOUT_S)
            except Exception as exc:
                out["failed"] += 1
                out["error"] = row["error"] = type(exc).__name__
                row["latency_s"] = round(time.time() - t0, 2)
                logger.debug("[commitment] batched defeater judge call failed: %s", exc)
                continue
            row["latency_s"] = round(time.time() - t0, 2)
            if not data or "legitimate" not in data:
                out["failed"] += 1
                out["error"] = row["error"] = "no_verdict"
                continue
            out["cls"] = row["class"] = str(data.get("class", ""))[:40]
            out["why"] = str(data.get("why", ""))[:200]
            row["legitimate"] = bool(data.get("legitimate"))
            if bool(data.get("legitimate")):
                out["verdict"] = True
                return out
        if not out["failed"] and not out["unfit"]:
            out["verdict"] = False
    except Exception as exc:
        out["error"] = type(exc).__name__
        logger.debug("[commitment] batched defeater judge failed: %s", exc)
    return out


def _find(active: list, sid: str) -> dict | None:
    return next((x for x in active if x["id"] == sid), None)


def _apply(cl, sid: str, d: dict, thought: str, cycle_id: str, span_on: bool, base_reaffirmed: int, res: dict) -> None:
    """Act on the verdict. Called under the scan lock. A stand that left the held set meanwhile is left alone."""
    active = cl._load_active()
    c = _find(active, sid)
    if not c:
        return
    now = time.time()
    why = str(d.get("why", ""))
    row = {"ts": now, "cycle_id": cycle_id, "id": sid, "statement": c["statement"], "why": why[:200],
           "batches": res["batches"], "failed": res["failed"], "unfit": res["unfit"]}
    if res["verdict"] is None:
        cl._log_event({"event": "drop_held_judge_unavailable", **row, "error": res["error"]})
        logger.info("[commitment] DROP HELD (judge could not read it all: %s): %s", res["error"], c["statement"])
        return
    if res["verdict"] is False:
        c["drop_denied"] = c.get("drop_denied", 0) + 1
        cl._log_event({"event": "drop_denied_judge", **row})
        logger.info("[commitment] DROP DENIED (cross-family judge): %s", c["statement"])
        cl._save_active(active)
        return
    if int(c.get("reaffirmed", 0) or 0) > base_reaffirmed:
        cl._log_event({"event": "drop_held_reaffirmed", **row})
        logger.info("[commitment] DROP HELD (re-taken while the judge ran): %s", c["statement"])
        return
    open_sit, sit_why = cl._sit_gate(c, now)
    ev = {"event": "dissolved", "ts": now, "cycle_id": cycle_id, "id": sid, "statement": c["statement"],
          "lifespan_seconds": round(now - c["held_since"], 1), "lifespan_scans": c.get("scans", 0),
          "kind": d.get("kind", "reflexive"), "why": why[:200],
          "reaffirmed": int(c.get("reaffirmed", 0) or 0), "sit_gate": sit_why, "judge_batches": res["batches"]}
    if span_on:
        span = str(d.get("span") or "").strip()
        ev["span"] = span if cl._span_in_thought(thought, span) else ""
    cl._log_event(ev)
    logger.info("[commitment] DISSOLVED (%s, %.0fs): %s", d.get("kind", "reflexive"), now - c["held_since"],
                c["statement"])
    cl._save_active([x for x in active if x["id"] != sid])
    c["_sit_open"] = open_sit
    cl._stakes(c, "dissolved")


async def _run(sid: str, d: dict, thought: str, cycle_id: str, span_on: bool) -> None:
    try:
        from core import commitment_ledger as cl
        async with cl._get_scan_lock():      # the scan that asked has saved by now
            c = _find(cl._load_active(), sid)
        if not c:
            return
        t0 = time.time()
        why = str(d.get("why", ""))
        res = await judge(c, why)            # off the lock
        cl._log_judge_attempt(c, why, d.get("kind", ""), res["verdict"], res["cls"], res["why"], res["error"],
                              time.time() - t0, batch_verdicts=res["per_batch"])
        async with cl._get_scan_lock():
            _apply(cl, sid, d, thought, cycle_id, span_on, int(c.get("reaffirmed", 0) or 0), res)
    except Exception as exc:
        logger.warning("[commitment] batched judge task failed, stand held: %s", exc)
    finally:
        _pending.discard(sid)


def defer(c: dict, d: dict, thought: str, cycle_id: str, span_on: bool) -> bool:
    """Switch off: False, and the caller judges in place as before. Switch on: True, the stand stays held for now and
    the judge runs as its own task."""
    try:
        from core import flow_switch
        if not flow_switch.on(SWITCH):
            return False
    except Exception:
        return False
    sid = str(c.get("id", ""))
    try:
        if sid not in _pending:
            t = asyncio.get_running_loop().create_task(_run(sid, dict(d), thought, cycle_id, span_on))
            _pending.add(sid)
            _tasks.add(t)
            t.add_done_callback(_tasks.discard)
    except Exception as exc:
        logger.warning("[commitment] batched judge spawn failed, stand held: %s", exc)
    return True
