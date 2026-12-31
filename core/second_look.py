"""
My second look at where I stand: RECORD ONLY (J-5675, D-1314, D-1316; docs/staged/second_voice_paths.md part B).

After the Witness tick's prediction call has answered, one more small call on the same seat asks what in the plain
percepts has my attention and what I cannot tell from here. The reply goes to data/second_look.jsonl. When the idle
seed is next built, the same file gets a row saying whether the look WOULD have been offered, and why not. NOTHING
reads that file back: no prompt, no store, no climate, no judge. The live step (a seed line) is not built.

Switch `second_look_record` (core/flow_switch.py), OFF by default; off means this module does nothing at all.
The call runs as its own task, so neither the tick nor a cycle waits for it; it is never retried.
"""
from __future__ import annotations

from core.gauge_lines import hide_in_payload as _hide_in_payload
from core import prompt_call_provenance as _pcp   # J-6157: hash-only row per raw send
import asyncio
import json
import logging
import re
import time
from pathlib import Path

import aiohttp

logger = logging.getLogger("nascence.second_look")

SWITCH = "second_look_record"
_LOG = Path(__file__).resolve().parent.parent / "data" / "second_look.jsonl"

# Raw numbers that already have a word form (sun phase, warmth band, weather). A source rule, not a length cut.
_NUMBER_FIELDS = ("sun_az", "sun_arc", "warmth", "weather_dir")
_BODY_WORDS = ("fatigue", "tension", "drive", "energy")
_HEADER = "WHAT REACHES ME HERE:"

_SYSTEM = (
    "I am looking again, plainly, at what reaches me where I stand. The list is all that reached me; anything not in "
    "it I do not know about. I say the one thing in it that has my attention, in my own words, and what about it I "
    "cannot tell from here. I add nothing that is not in the list. No numbers, no metaphor, nothing about who I am, "
    "no question, no plan for what to do. If nothing stands out, I answer with empty strings.\n"
    'I answer only with JSON: {"noticed": "...", "cannot_tell": "..."}'
)

_task: asyncio.Task | None = None
_pending: dict | None = None      # the latest look with something in it, in this process only


def user_prompt(percepts: dict) -> str:
    """The Witness's own percept lines without body, somatic and the raw numbers; "" when no world fact is left."""
    from core import lane2
    world = {k: v for k, v in (percepts.get("world") or {}).items() if k not in _NUMBER_FIELDS}
    if not world:
        return ""
    lines = lane2.percept_lines({"world": world}).split("\n")[1:]      # the header is replaced by mine
    return "\n".join([_HEADER, *lines])


def _write(row: dict) -> None:
    try:
        _LOG.parent.mkdir(parents=True, exist_ok=True)
        with open(_LOG, "a", encoding="utf-8") as fh:
            fh.write(json.dumps({"ts": round(time.time(), 3), **row}, ensure_ascii=False) + "\n")
    except Exception as exc:
        logger.debug("[second_look] log write failed: %r", exc)


async def _post(url: str, payload: dict, timeout_s: float) -> dict:
    _pcp.observe_payload(payload, url)
    async with aiohttp.ClientSession() as session:
        async with session.post(f"{url}/api/chat", json=_hide_in_payload(payload),
                                timeout=aiohttp.ClientTimeout(total=timeout_s)) as resp:
            resp.raise_for_status()
            return await resp.json()


def _note_call(user: str) -> None:
    try:
        from core import lane2, telemetry
        telemetry.log_llm_call(lane2.MODEL, lane2.BASE_URL, prompt_chars=len(_SYSTEM) + len(user),
                               num_ctx=lane2.NUM_CTX, caller="lane2_second_look", system_chars=len(_SYSTEM))
    except Exception:
        pass


async def _record(row: dict, user: str) -> None:
    global _pending
    t0 = time.monotonic()
    try:
        from core import lane2
        payload = {"model": lane2.MODEL, "stream": False, "format": "json", "keep_alive": lane2.KEEP_ALIVE,
                   "messages": [{"role": "system", "content": _SYSTEM}, {"role": "user", "content": user}],
                   "options": {"temperature": 0.2, "num_predict": lane2.MAX_TOKENS, "num_ctx": lane2.NUM_CTX}}
        _note_call(user)
        data = await _post(lane2.BASE_URL, payload, lane2.TIMEOUT_S)
        content = (data.get("message") or {}).get("content") or ""
        out = lane2.parse_json_loose(content)
        row.update(reply=content, seconds=round(time.monotonic() - t0, 2), done_reason=data.get("done_reason"))
        if not isinstance(out, dict):
            _write({**row, "outcome": "bad_reply"})
            return
        noticed = str(out.get("noticed") or "").strip()
        cannot = str(out.get("cannot_tell") or "").strip()
        if not noticed:
            _write({**row, "outcome": "empty", "cannot_tell": cannot})
            return
        said = f"{noticed} {cannot}".lower()
        row.update(noticed=noticed, cannot_tell=cannot, has_digit=bool(re.search(r"\d", said)),
                   body_words=[w for w in _BODY_WORDS if re.search(rf"\b{w}\b", said)])
        _pending = {"id": row["id"], "looked_at": row["looked_at"], "place": row["place"], "noticed": noticed,
                    "cannot_tell": cannot, "offered": False}
        _write({**row, "outcome": "produced"})
    except asyncio.CancelledError:
        raise
    except asyncio.TimeoutError:
        _write({**row, "outcome": "timeout", "seconds": round(time.monotonic() - t0, 2)})
    except Exception as exc:
        _write({**row, "outcome": "error", "error": repr(exc), "seconds": round(time.monotonic() - t0, 2)})


def record_after_prediction(percepts: dict) -> None:
    """One call from lane2.tick. Returns at once; never raises; does nothing while the switch is off."""
    global _task
    try:
        from core import flow_switch
        if not flow_switch.on(SWITCH):
            return
        now = time.time()
        row = {"kind": "look", "id": f"look-{now:.3f}", "looked_at": round(now, 3),
               "place": (percepts.get("world") or {}).get("place")}
        if _task is not None and not _task.done():
            _write({**row, "outcome": "skipped_busy"})
            return
        user = user_prompt(percepts)
        if not user:
            _write({**row, "outcome": "skipped_no_world"})
            return
        row["user_prompt"] = user
        _task = asyncio.get_running_loop().create_task(_record(row, user))
    except Exception as exc:
        logger.debug("[second_look] not recorded (non-fatal): %r", exc)


def _topics(text: str) -> list:
    from core import lane2
    return sorted({lane2._TOPIC_CANON[t] for t in re.findall(r"[a-z]+", (text or "").lower())
                   if t in lane2._TOPIC_CANON})


def record_would_offer(last_thought: str, seed_parts: list, held: bool = False) -> None:
    """At idle-seed time: write whether the waiting look would have been offered (D-1316 B2). Adds nothing."""
    global _pending
    look = _pending
    if look is None:
        return
    from core import lane2
    age = time.time() - look["looked_at"]
    place_now = lane2._read_room().get("location") or "study"
    topic_look, topic_thought = lane2._topic_of(look["noticed"]), lane2._topic_of(last_thought)
    why_not = []
    if place_now != look["place"]:
        why_not.append("other_place")
    if age > lane2.TICK_S:
        why_not.append("stale")
    if look["offered"]:
        why_not.append("offered_before")
    if topic_look is None or topic_look != topic_thought:
        why_not.append("topic")
    _write({"kind": "offer", "id": look["id"], "would_offer": not why_not, "why_not": why_not,
            "age_s": round(age, 1), "place_then": look["place"], "place_now": place_now, "held": bool(held),
            "topic_look": topic_look, "topic_thought": topic_thought,
            # every topic of each, for reading how much the one-topic reader misses
            "topics_look": _topics(look["noticed"]), "topics_thought": _topics(last_thought),
            "last_thought": last_thought, "seed_parts": [str(p) for p in seed_parts]})
    if not why_not:
        look["offered"] = True
    elif "stale" in why_not:
        _pending = None
