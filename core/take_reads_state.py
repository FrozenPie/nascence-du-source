"""
The take that reads my state: RECORD ONLY (J-5674, D-1313, D-1316; docs/staged/second_voice_paths.md part A).

After a cycle ends, the same narrow look is taken again with what I carried in that cycle (commitments, current
self-concept, mood in words, latest thought, a recent dream, the standing question, the memories that came up) and
written to data/take_reads_state.jsonl with its time and size.
It is several short looks, not a bigger window (founder ruling, J-5849): every call gets the moment and the
small core (commitments, self-concept, mood); the standing question, each memory, the dream and the latest thought go
whole into exactly one call, and the moment is repeated after the material (J-6536, F-8017: with the question in every
call and the material last, the look often stated that question, or a memory's, instead of the moment's). The facts of all calls are listed together; no model merges them. NOTHING reads that file back: no prompt, no store,
no veto, no route. The live take (core/left_lane.dispatch) is not touched.

Switch `take_reads_state` (core/flow_switch.py), OFF by default; off means this module does nothing at all.
The record call shares the take hub, so it is skipped when a cycle is running and cancelled when one starts.
Every source passes whole; one that cannot be read is left out and named in the row, as is one too big to fit with the
core (too_big) and one no finished call looked at (not_looked_at).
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

logger = logging.getLogger("nascence.take_reads_state")

SWITCH = "take_reads_state"
TIMEOUT_S = 240                   # A4; D-1547: one look takes about as long as 90 s on the CPU hub (F-7218)
WINDOW_TOKENS = 8192              # the take hub's window
# Measured with falcon3:7b's own vocabulary on the newest 1,500 memories (J-5849): median 4.63 chars/token, 1st
# percentile 2.81, lowest 2.50. The lowest is used, so a call errs towards holding less.
_CHARS_PER_TOKEN = 2.5
REPLY_TOKENS = 800                # reply room; the live take's 220 could cut the JSON off with several memories
_TEMPLATE_TOKENS = 64             # chat markers around the two messages
_CORE = ("commitments", "self_concept", "mood")
_POLL_S = 0.25                    # how often a call in flight looks for a new cycle

_ROOT = Path(__file__).resolve().parent.parent
_LOG = _ROOT / "data" / "take_reads_state.jsonl"
_AXIOM = _ROOT / "data" / "identity" / "axiom.json"

_task: asyncio.Task | None = None

_SYSTEM_HEAD = (
    "I am taking one narrow, plain look at this moment, alongside the rest of my thinking. What follows the moment is "
    "what I have with me: what I hold to, how I currently see myself, how I am carrying myself, what has lately been "
    "on my mind, and memories that came up. None of it is certain. A memory says where it came from and can be wrong; "
    "a dream was a dream; a concern is a question, not a finding. I use these to understand what this moment is about "
    "for me, and I do not repeat them back or write about myself.\n"
)
_WHO = {
    "human": "A person is speaking to me; THE MOMENT is what they said. I begin literal_ask with 'The speaker'.",
    "internal": ("THE MOMENT comes from inside me; nobody else is speaking. It may be a question or a plain statement. "
                 "I begin literal_ask with 'The question asks' when it is a question and 'The moment says' when it is "
                 "not."),
}
_SYSTEM_TAIL = (
    "\nI answer only with a JSON object with exactly these three keys: literal_ask (one plain sentence saying what is "
    "actually asked or said), direct_answer (a concrete answer when the moment asks something computable or factual, "
    "else null), key_facts (a list of checkable specifics about the SUBJECT that bear on it, including anything I "
    "remember that matters here, each with how I know it; an empty list when I have nothing to add). No metaphor."
)

_HEADINGS = (
    ("commitments", "WHAT I HOLD TO:"),
    ("self_concept", "HOW I CURRENTLY SEE MYSELF (it may change):"),
    ("mood", "HOW I AM CARRYING MYSELF:"),
    ("latest_thought", "LATELY IN MY MIND:"),
    ("dream", "A DREAM I HAD:"),
    ("concern", "A QUESTION STILL WITH ME:"),
    ("memories", "MEMORIES THAT CAME UP (each may be wrong):"),
)


def system_prompt(input_type: str) -> str:
    return _SYSTEM_HEAD + _WHO.get(input_type, _WHO["human"]) + _SYSTEM_TAIL


def user_prompt(raw_input: str, sources: dict) -> str:
    parts = [f"THE MOMENT:\n{raw_input}\n"]
    parts += [f"{head}\n{sources[key]}" for key, head in _HEADINGS if sources.get(key)]
    if len(parts) > 1:                                   # J-6536: the ask stays on the moment when it comes last too
        parts.append(f"\nTHE MOMENT, AGAIN:\n{raw_input}\n")
    return "\n".join(parts)


# --- sources -----------------------------------------------------------------------------------------------------

def _mood_words(dims: dict) -> str:
    """The carried-mood sentence in first person, words only (core/mood.carried_mood_sentence's own words)."""
    from core import mood
    first = mood.carried_mood_sentence(dims).split(" Let it colour", 1)[0]
    return first.replace("Right now you are carrying", "Right now I am carrying", 1)


def _memory_line(f) -> str:
    return f"[{f.readable_label()}] {f.content}"


def _axiom() -> dict:
    return json.loads(_AXIOM.read_text(encoding="utf-8"))


def _commitments() -> str:
    return "\n".join((_axiom().get("L0_constitution") or {}).get("commitments") or [])


def _self_concept() -> str:
    # allow_provisional=False: the self I hold, not a candidate still on probation (F-3883: a probation is read
    # from my unprimed thoughts).
    from core import axiom_layers
    return axiom_layers.get_self_concept(_axiom(), allow_provisional=False)


def _concern() -> str:
    from core import concerns
    return (concerns.primary_concern() or {}).get("text") or ""


def snapshot(state) -> tuple[dict, list]:
    """What this cycle's state holds, copied now because the next cycle overwrites it. Cheap reads only."""
    got: dict = {}
    missing: list = []
    readers = {
        "mood": lambda: _mood_words(state.affect.as_dict()),
        "latest_thought": lambda: (state.recent_inner_thoughts or [{}])[-1].get("thought") or "",
        "dream": lambda: (state.recent_dreams or [{}])[0].get("narrative") or "",     # newest first
        "memories": lambda: [_memory_line(f) for f in (state.memory_fragments or [])],
    }
    _read_into(readers, got, missing)
    return got, missing


def _read_into(readers: dict, got: dict, missing: list) -> None:
    for key, read in readers.items():
        try:
            value = read()
        except Exception as exc:
            logger.debug("[take_reads_state] source %s unreadable: %r", key, exc)
            value = ""
        if value:
            got[key] = value
        else:
            missing.append(key)


# --- the looks -----------------------------------------------------------------------------------------------------

def _items(sources: dict) -> list:
    """(name, source key, whole text) for everything that goes into exactly one call."""
    items = [(key, key, sources[key]) for key in ("concern", "latest_thought", "dream") if sources.get(key)]
    return items + [(f"memory_{n}", "memories", text) for n, text in enumerate(sources.get("memories") or [], 1)]


def _prompt_with(raw_input: str, sources: dict, items: list) -> str:
    look = {key: sources[key] for key in _CORE if sources.get(key)}
    for _, key, text in items:
        look[key] = f"{look[key]}\n{text}" if key in look else text
    return user_prompt(raw_input, look)


def _est_tokens(system: str, user: str) -> int:
    return int((len(system) + len(user)) / _CHARS_PER_TOKEN) + 1 + _TEMPLATE_TOKENS


def pack(system: str, raw_input: str, sources: dict) -> tuple[list, list]:
    """(calls, too_big): each call is a list of items; first fit, in order. Nothing is cut or left out to fit: an
    item that cannot go with the core even alone is returned in too_big."""
    def fits(items):
        return _est_tokens(system, _prompt_with(raw_input, sources, items)) + REPLY_TOKENS <= WINDOW_TOKENS

    calls: list = []
    too_big: list = []
    for item in _items(sources):
        if not fits([item]):
            too_big.append(item)
            continue
        home = next((c for c in calls if fits(c + [item])), None)
        if home is None:
            calls.append([item])
        else:
            home.append(item)
    if not calls and fits([]):
        calls.append([])
    return calls, too_big


def _ask_copied_from(ask: str, raw_input: str, sources: dict) -> str:
    """Log field only, no model reads it: the source the ask is a word-for-word copy of ("" when none, or when the
    words are the moment's own)."""
    def flat(text):
        return " " + " ".join(re.findall(r"\w+", text.lower())) + " "
    want = flat(ask)
    if not want.strip() or want in flat(raw_input):
        return ""
    for key, value in sources.items():
        if want in flat("\n".join(value) if isinstance(value, list) else value):
            return key
    return ""


# --- the record ----------------------------------------------------------------------------------------------------

def _write(row: dict) -> None:
    try:
        _LOG.parent.mkdir(parents=True, exist_ok=True)
        with open(_LOG, "a", encoding="utf-8") as fh:
            fh.write(json.dumps({"ts": round(time.time(), 3), **row}, ensure_ascii=False) + "\n")
    except Exception as exc:
        logger.debug("[take_reads_state] log write failed: %r", exc)


def _cycle_running(orch) -> bool:
    return bool(getattr(orch, "_cycle_active", False) or getattr(orch, "_cycles_in_flight", 0))


async def _post(url: str, payload: dict) -> dict:
    _pcp.observe_payload(payload, url)
    async with aiohttp.ClientSession() as session:
        async with session.post(f"{url}/api/chat", json=_hide_in_payload(payload),
                                timeout=aiohttp.ClientTimeout(total=TIMEOUT_S)) as resp:
            resp.raise_for_status()
            return await resp.json()


def _judge_reply(content: str, raw_input: str, input_type: str) -> dict:
    """What the live take's own rules would make of this reply (same arithmetic override, same cleaner)."""
    from core import left_lane
    try:
        take = json.loads(content or "")
    except Exception:
        take = None
    if not isinstance(take, dict) or not take.get("literal_ask"):
        return {"outcome": "empty", "take": None, "reasons": []}
    try:
        from core.task_constraints import extract
        c = extract(raw_input)
        if c and c.get("kind") == "arithmetic":
            v = c["expected"]
            take["direct_answer"] = str(int(v)) if v == int(v) else f"{v:g}"
            take["key_facts"] = [f"{c['expression']} = {take['direct_answer']} (verified deterministically)"]
    except Exception:
        pass
    # The live cleaner keeps three facts at most; here every fact passes its filters, three at a time.
    facts = take.get("key_facts") or []
    facts = facts if isinstance(facts, list) else [facts]
    facts = [f for f in facts if f and str(f).strip()]
    cleaned, kept, reasons = None, [], []
    for i in range(0, max(len(facts), 1), 3):
        part, why = left_lane._clean_take({**take, "key_facts": facts[i:i + 3]}, raw_input, input_type)
        reasons += [r for r in why if r not in reasons or r.startswith("dropped_")]
        if part is None:
            return {"outcome": "filtered", "take": None, "reasons": reasons}
        cleaned = cleaned or part
        kept += part["key_facts"]
    cleaned["key_facts"] = kept
    return {"outcome": "produced", "take": cleaned, "reasons": reasons}


async def _look(orch, url: str, model: str, system: str, user: str, raw_input: str, input_type: str,
                max_tokens: int) -> dict:
    """One call. Gives up the hub as soon as a cycle starts."""
    from core import left_lane
    payload = {
        "model": model,
        "stream": False,
        "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}],
        "options": {"temperature": 0.0, "num_predict": max_tokens},
        "format": "json",
    }
    call = None
    t0 = time.monotonic()
    try:
        left_lane._note_call(payload, model=model, url=url)
        call = asyncio.ensure_future(_post(url, payload))
        while not call.done():
            if _cycle_running(orch):          # the live take needs the hub: give it up
                return {"outcome": "cancelled_by_cycle", "seconds": round(time.monotonic() - t0, 2)}
            await asyncio.wait({call}, timeout=_POLL_S)
        data = call.result()
        content = (data.get("message") or {}).get("content") or ""
        timing = {k: data[k] for k in ("prompt_eval_count", "prompt_eval_duration", "eval_count",
                                       "eval_duration", "done_reason") if k in data}
        return {**_judge_reply(content, raw_input, input_type), "reply": content,
                "seconds": round(time.monotonic() - t0, 2), "timing": timing}
    except asyncio.CancelledError:
        raise
    except Exception as exc:
        return {"outcome": "error", "error": repr(exc), "seconds": round(time.monotonic() - t0, 2)}
    finally:
        if call is not None and not call.done():
            call.cancel()


def _overall(outcomes: list) -> str:
    for outcome in ("cancelled_by_cycle", "skipped_cycle_running", "produced", "filtered", "empty", "error"):
        if outcome in outcomes:
            return outcome
    return "core_does_not_fit"


async def _record(orch, row: dict, raw_input: str, input_type: str, sources: dict, missing: list) -> None:
    try:
        if _cycle_running(orch):
            _write({**row, "outcome": "skipped_cycle_running",
                    "not_looked_at": [name for name, _, _ in _items(sources)]})
            return
        _read_into({"commitments": _commitments, "self_concept": _self_concept, "concern": _concern},
                   sources, missing)
        from core import left_lane
        url, model = left_lane.TAKE_URL, left_lane.TAKE_MODEL
        system = system_prompt(input_type)
        calls, too_big = pack(system, raw_input, sources)
        if too_big or not calls:
            logger.warning("PROMPT OVER BUDGET: %s with the core (window %d tokens) caller=take_reads_state",
                           ", ".join(f"{n} ({len(t)} chars)" for n, _, t in too_big) or "the moment", WINDOW_TOKENS)
        waiting = [name for items in calls for name, _, _ in items] + [name for name, _, _ in too_big]
        looks: list = []
        facts: dict = {}                       # a dict keeps order and records an exact repeat once
        row.update(model=model, url=url, missing=missing, calls_planned=len(calls),
                   source_chars={k: len("\n".join(v) if isinstance(v, list) else v) for k, v in sources.items()},
                   too_big=[{"item": n, "chars": len(t)} for n, _, t in too_big])
        outcomes: list = []
        for items in calls:
            if _cycle_running(orch):
                outcomes.append("skipped_cycle_running")
                break
            user = _prompt_with(raw_input, sources, items)
            names = [name for name, _, _ in items]
            look = await _look(orch, url, model, system, user, raw_input, input_type, REPLY_TOKENS)
            looks.append({"items": names, "user_prompt": user, "prompt_chars": len(system) + len(user),
                          "est_tokens": _est_tokens(system, user), **look})
            if look.get("take"):
                looks[-1]["ask_copied_from"] = _ask_copied_from(look["take"]["literal_ask"], raw_input, sources)
            outcomes.append(look["outcome"])
            if look["outcome"] == "cancelled_by_cycle":
                break
            if look["outcome"] in ("produced", "filtered"):
                waiting = [n for n in waiting if n not in names]
            facts.update(dict.fromkeys((look.get("take") or {}).get("key_facts") or []))
        _write({**row, "outcome": _overall(outcomes), "looks": looks, "key_facts": list(facts),
                "not_looked_at": waiting})
    except asyncio.CancelledError:
        raise
    except Exception as exc:
        _write({**row, "outcome": "error", "error": repr(exc)})


def record_after_cycle(orch, raw_input: str, input_type: str, cycle_id: str = "") -> None:
    """The looks at the end of a cycle. Returns at once; never raises; does nothing while the switch is off."""
    global _task
    try:
        from core import flow_switch
        if not flow_switch.on(SWITCH) or input_type not in ("human", "internal"):
            return
        row = {"cycle": cycle_id, "input_type": input_type}
        if _task is not None and not _task.done():
            _write({**row, "outcome": "skipped_busy"})
            return
        state = orch.state
        sources, missing = snapshot(state)
        # For the later reading only (blind pairs; repeats): the take he had and what he drafted.
        row.update(raw_input=raw_input, live_take=getattr(state, "left_take", None),
                   reflection_draft=getattr(getattr(state, "reflection", None), "draft", None))
        _task = asyncio.get_running_loop().create_task(
            _record(orch, row, raw_input, input_type, sources, missing))
    except Exception as exc:
        logger.debug("[take_reads_state] not recorded (non-fatal): %r", exc)
