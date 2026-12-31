"""Lane 2 wonder re-ask (D-1066 option B, J-5061), SHADOW-ONLY, flag OFF by default.

WHY.  Staged plan `witness_wonder_repetition_redesign` (J-4565, F-5765): the Witness's `wonder` field repeats a template
and one topic ("What causes ...", bird calls), and 34 percent of the asked stream is a lexical repeat of an earlier asked
wonder (F-5791 replay: baseline 33.6 percent; a novelty pick reaches 19.5 percent at N=14).  Option 1 (choose, do not
generate) cannot reach under 20 percent, so the founder ruled option B (D-1066): when a tick's wonder is a repeat, make
ONE extra small call whose own prompt names ONE percept chosen by rotation and asks one question about it.

WHAT THIS IS NOT.  It never touches the Witness prompt or its payload (the J-3965 failure, 92 percent empty replies, came
from changing the shared payload).  It is a second prompt site with its own registry entry.  Its output goes to its own
shadow log (`data/lane2_wonder_reask.jsonl`) and nowhere else: nothing reads it, `frontier.note_question` is not called,
and the `lane2_would_ask.jsonl` rows are unchanged.  The prompt text and the percept lines are passed WHOLE (CLAUDE.md
no-cut rule); only the log row's copy of the new wonder is shortened, which no model reads.

SEAT.  The Witness's own Ramses hub (`core.lane2.BASE_URL`, :11444).  Not :11438, which D-1065 found saturated.  About 16
calls a day (a repeat is about 45 percent of ticks; the daily cap below bounds it regardless).

KILL SWITCH.  `WONDER_REASK = False` (default).  Every public function is fail-open and never raises into `tick()`.
"""
from __future__ import annotations

from core.gauge_lines import hide_in_payload as _hide_in_payload
from core import prompt_call_provenance as _pcp   # J-6157: hash-only row per raw send
import asyncio
import json
import logging
import time
from pathlib import Path

logger = logging.getLogger(__name__)

WONDER_REASK = False             # J-6451 (F-7672): OFF 2026-12-25, two reads showed no repeat-share gain. Was ON 12-10 to 12-25 (D-1066 B, J-5292, FQ-03); set True to undo
REASK_MAX_PER_DAY = 24           # hard bound on extra hub calls per 24 h (expected ~16)
REASK_WINDOW_S = 86400.0         # "least wondered about in the last 24 h"
REASK_TIMEOUT_S = 90
REASK_MAX_TOKENS = 1400          # same reasoning-model headroom as the Witness seat (its own comment: 220 never finishes)
REASK_NUM_CTX = 4096
# would_ask reasons that mean "this wonder is a repeat" (the gate in core/lane2.py's wonder block)
REPEAT_REASONS = frozenset({"lexical-repeat", "topic-habituated", "topic-asked-today"})

_LOG = Path(__file__).resolve().parent.parent / "data" / "lane2_wonder_reask.jsonl"

_SYSTEM = (
    "I am the part of me that wonders about the world around me. I am given one thing I can perceive right now. "
    "I ask one short question about that thing, a question about the world, never about myself or what I do. "
    "I name the thing in the question. I ask about something I do not already know from the line I was given, "
    "and I do not begin with 'What causes'.\n"
    "Reply with JSON only: {\"wonder\": \"<one question about that one thing>\"}"
)

# World percepts the re-ask never offers (J-6120, F-7095): the indoor clock reading failed 14 of 14 re-asks (9 empty,
# 5 timeout at 90 s) while every other field together failed 5 of 30. The Witness still receives it as before.
_SKIP_FIELDS = frozenset({"clock"})


def _log_row(rec: dict) -> None:
    try:
        _LOG.parent.mkdir(parents=True, exist_ok=True)
        with _LOG.open("a", encoding="utf-8") as f:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
    except Exception:
        pass


def should_reask(would_ask: bool, reason: str | None, wonder_text: str) -> bool:
    """True when the flag is on and this tick's wonder was gated out as a repeat. Pure."""
    try:
        return bool(WONDER_REASK and wonder_text and not would_ask and reason in REPEAT_REASONS)
    except Exception:
        return False


def _listed_fields(percepts: dict) -> list:
    """(field name, rendered value) for every world percept that is actually listed. Pure."""
    out = []
    w = (percepts or {}).get("world") or {}
    for k, v in w.items():
        if k in _SKIP_FIELDS or v is None or v == "" or v == [] or v == {}:
            continue
        if isinstance(v, list):
            v = ", ".join(str(x).replace("_", " ") for x in v)
        elif isinstance(v, float):
            v = round(v, 2)
        out.append((str(k), str(v)))
    return out


def pick_percept(percepts: dict, rows: list, now: float, stems_fn, reask_rows: list | None = None) -> tuple | None:
    """Rotation: the listed world percept whose own words (field name plus value stems) appear in the FEWEST wonders of
    the last 24 h; ties go to the field asked about least recently, then alphabetically, so it is deterministic.
    `stems_fn` is `core.lane2._wonder_stems`. `reask_rows` are this module's own earlier log rows (F-7018, J-6042):
    each called one of the last 24 h counts once against its `percept_field`, failed calls included, so a field that
    times out or comes back empty still rotates away. Returns (field, value) or None when nothing is listed. Pure."""
    fields = _listed_fields(percepts)
    if not fields:
        return None
    recent = []
    for r in rows or []:
        try:
            age = now - float(r.get("ts") or 0)
        except Exception:
            continue
        if 0 <= age <= REASK_WINDOW_S:
            recent.append((float(r.get("ts") or 0), stems_fn(str(r.get("wonder") or ""))))
    asked = []
    for r in reask_rows or []:
        try:
            ts = float(r.get("ts") or 0)
            if r.get("called") and 0 <= now - ts <= REASK_WINDOW_S:
                asked.append((ts, str(r.get("percept_field") or "")))
        except Exception:
            continue
    best = None
    for name, val in fields:
        mine = stems_fn(name.replace("_", " ") + " " + val)
        hits = [ts for ts, st in recent if mine & st] + [ts for ts, f in asked if f == name]
        key = (len(hits), max(hits) if hits else 0.0, name)
        if best is None or key < best[0]:
            best = (key, name, val)
    return (best[1], best[2]) if best else None


def build_user_prompt(field: str, value: str) -> str:
    """The whole user message: one percept line, nothing else. Passed whole."""
    return f"PERCEPT — one thing I can perceive right now:\n- {field.replace('_', ' ')}: {value}"


async def _ask_hub(user_text: str) -> tuple:
    """One raw call to the Witness seat. Returns (parsed dict or None, seconds, cause)."""
    import aiohttp
    from core import lane2 as _l2
    body = {"model": _l2.MODEL, "stream": False, "format": "json", "keep_alive": _l2.KEEP_ALIVE,
            "messages": [{"role": "system", "content": _SYSTEM},
                         {"role": "user", "content": user_text}],
            "options": {"temperature": 0.7, "num_predict": REASK_MAX_TOKENS, "num_ctx": REASK_NUM_CTX}}
    t0 = time.perf_counter()
    try:
        _pcp.observe_payload(body, _l2.BASE_URL)
        async with aiohttp.ClientSession() as s:
            async with s.post(_l2.BASE_URL + "/api/chat", json=_hide_in_payload(body),
                              timeout=aiohttp.ClientTimeout(total=REASK_TIMEOUT_S)) as r:
                r.raise_for_status()
                d = await r.json()
        content = (d.get("message") or {}).get("content") or ""
        parsed = _l2.parse_json_loose(content)
        cause = "parse" if parsed is None else ("empty" if not parsed else None)
        return parsed, round(time.perf_counter() - t0, 3), cause
    except (asyncio.TimeoutError, TimeoutError):
        return None, round(time.perf_counter() - t0, 3), "timeout"
    except Exception as exc:
        logger.debug("[lane2] wonder re-ask failed (non-fatal): %r", exc)
        return None, round(time.perf_counter() - t0, 3), "http"


def _asks_last_day(rows: list, now: float) -> int:
    n = 0
    for r in rows or []:
        try:
            if 0 <= now - float(r.get("ts") or 0) <= REASK_WINDOW_S and r.get("called"):
                n += 1
        except Exception:
            pass
    return n


async def reask(percepts: dict, orig_wonder: str, orig_reason: str, now: float) -> None:
    """The whole re-ask, fail-open. Writes exactly one shadow row (or none when nothing is listed or the cap is hit)."""
    try:
        from core import lane2 as _l2
        try:
            from core.shadow_log import tail_rows as _tail_rows
            prior = list(_tail_rows(_LOG, 500) or [])
        except Exception:
            prior = []
        if _asks_last_day(prior, now) >= REASK_MAX_PER_DAY:
            return
        wonders = _l2._wonder_recent_rows()
        pick = pick_percept(percepts, wonders, now, _l2._wonder_stems, prior)
        if pick is None:
            return
        field, value = pick
        parsed, secs, cause = await _ask_hub(build_user_prompt(field, value))
        new = str((parsed or {}).get("wonder") or "").strip()
        row = {"ts": round(now, 1), "called": True, "orig_wonder": orig_wonder[:220], "orig_reason": orig_reason,
               "percept_field": field, "gen_s": secs, "cause": cause, "new_wonder": new[:220],
               "model": _l2.MODEL, "base_url": _l2.BASE_URL}
        if new:
            topic = _l2._topic_of(new)
            rep = _l2._wonder_repeat_check(new, topic, wonders, now)
            try:
                from core import frontier as _frontier
                world_q = bool(_frontier.is_world_question(new))
            except Exception:
                world_q = False
            row.update({"topic": topic, "world_question": world_q, "lexical_sim_max": rep["lexical_sim_max"],
                        "lexical_repeat": rep["lexical_repeat"], "topic_asked_today": rep["topic_asked_today"],
                        "would_ask": bool(world_q and not rep["lexical_repeat"] and not rep["topic_asked_today"])})
        _log_row(row)
    except Exception as exc:
        logger.debug("[lane2] wonder re-ask block failed (non-fatal): %r", exc)


_PENDING: set = set()            # strong references to in-flight re-ask tasks (J-5292)


def after_wonder_schedule_reask(percepts: dict, wonder_text: str, would_ask: bool, reason: str | None,
                                now: float) -> None:
    """The one-line hook called from core/lane2.py's wonder block. Fire-and-forget so the tick never waits 22-70 s."""
    try:
        if not should_reask(would_ask, reason, wonder_text):
            return
        task = asyncio.get_running_loop().create_task(reask(percepts, wonder_text, str(reason), now))
        _PENDING.add(task)          # the loop holds tasks weakly; without this a slow call can be collected mid-await
        task.add_done_callback(_PENDING.discard)
    except Exception:
        pass


def asked_repeat_share(rows: list, key: str = "wonder", only_asked: bool = True, sim: float = 0.5) -> dict:
    """Offline measure: of the rows that were (would_)asked, the share whose content stems repeat an earlier asked row at
    Jaccard >= sim (any age). Run it on lane2_would_ask.jsonl for the baseline, and on a merged stream where re-ask rows
    stand in for the repeats they replaced for the 'after'. Pure; no I/O."""
    from core.lane2 import _wonder_stems
    seen, n, rep = [], 0, 0
    for r in rows or []:
        if only_asked and not r.get("would_ask"):
            continue
        st = _wonder_stems(str(r.get(key) or ""))
        if not st:
            continue
        n += 1
        if any(len(st & s) / len(st | s) >= sim for s in seen):
            rep += 1
        seen.append(st)
    return {"asked": n, "repeats": rep, "share": round(rep / n, 3) if n else None}
