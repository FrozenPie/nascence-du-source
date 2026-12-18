"""Now and then one old stand is put to me whole: is it something I hold? Record only (J-5607, D-1292 part 3).

Switch `stand_check` in `core/flow_switch.py`, default OFF. Off: returns at once; no model call, no file.

RECORD ONLY. The answer ends nothing. It changes no stand, writes no ledger event, fires no stakes and no reward, and
nothing reads the log back into a prompt or a seed. No answer keeps the stand, like every other answer here.

The call stands beside my idle thought (scheduled from `after_thought_bind` step 6, never awaited). The model is given
the one sentence and nothing else, so what it answers is thin evidence about what I hold, never a fact.

Pull risk (docs/reviews/stand_endings_2026-12-08.md, option D): a question can pull toward agreeing, or toward letting
go. So the wording does not say "still", does not give the sentence's age, offers both answers as equal, says that
nothing follows, and swaps which answer is named first from one ask to the next (`first` on each row, so an order
effect can be read from the log).

Which stand: held, load-bearing, at least `NASCENCE_STAND_CHECK_MIN_AGE_S` old (7 days), not labelled insight by the
second look (D-1292 part 1: an insight is not a stand). Never-asked first, then longest unasked, then oldest held.
At most one call every `NASCENCE_STAND_CHECK_MIN_GAP_S` seconds (6 hours); the gap is read from the log, so a restart
does not reset it.

Log `data/commitment_stand_check.jsonl`, one row per ask, every text whole:
  ts, cycle_id, stand_id, statement, stand_kind, held_since, first, system, user,
  answer ("hold" | "do_not_hold" | "none" | "error"), reply (the model's JSON as it came) or error, latency_s,
  record_only
"""
from __future__ import annotations

import json
import logging
import os
import time
from pathlib import Path

logger = logging.getLogger("nascence.idle_thought.stand_check")

SWITCH = "stand_check"
_DATA = Path(__file__).resolve().parent.parent.parent / "data"
_LOG_F = _DATA / "commitment_stand_check.jsonl"    # tests monkeypatch this
_DEFAULT_GAP_S = 6 * 3600.0
_DEFAULT_MIN_AGE_S = 7 * 86400.0
_state: dict = {"busy": False}

_HOLD, _NOT = "I hold it", "I do not hold it"

# First person. No fact about the world, nothing about the list's size or the sentence's age.
_ASK_TEMPLATE = (
    "I am Du. One sentence is put in front of me. It was taken from my own earlier words and kept in a list, and "
    "the taking may have been wrong.\n\n"
    "I read it whole and answer for how it is with me now: {a}, or {b}. Neither answer is better than the other. "
    "I may also give no answer. Nothing follows from what I answer: the sentence stays where it is.\n\n"
    'I reply with JSON only: {{"answer": "{a}" or "{b}" or "", '
    '"words": "anything I want to say about it, or an empty string"}}'
)


def ask_system(hold_first: bool) -> str:
    a, b = (_HOLD, _NOT) if hold_first else (_NOT, _HOLD)
    return _ASK_TEMPLATE.format(a=a, b=b)


def ask_user_text(statement: str) -> str:
    """The sentence, whole, and nothing else."""
    return "THE SENTENCE:\n" + statement


def _env_s(name: str, default: float) -> float:
    try:
        return max(0.0, float(os.environ.get(name, "") or default))
    except Exception:
        return default


def _rows() -> list:
    out = []
    path = Path(_LOG_F)
    if path.exists():
        with open(path, encoding="utf-8") as f:
            for line in f:
                try:
                    r = json.loads(line)
                    if isinstance(r, dict):
                        out.append(r)
                except Exception:
                    continue
    return out


def _append(row: dict) -> None:
    from core import profile
    path = profile.guard_path(Path(_LOG_F))                 # write fence; a refusal raises and is caught by the caller
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "a", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(row, ensure_ascii=False, default=str) + "\n")


def pick_stand(active: list, rows: list, now: float, kind_of) -> dict | None:
    """The one stand to ask about, or None. Reads only."""
    min_age = _env_s("NASCENCE_STAND_CHECK_MIN_AGE_S", _DEFAULT_MIN_AGE_S)
    last: dict = {}
    for r in rows:
        last[str(r.get("stand_id"))] = float(r.get("ts") or 0.0)
    best, best_key = None, None
    for c in active:
        sid = str(c.get("id", ""))
        held = c.get("held_since")
        if not sid or not c.get("load_bearing") or not str(c.get("statement") or "").strip():
            continue
        if not isinstance(held, (int, float)) or now - held < min_age or kind_of(sid) == "insight":
            continue
        key = (last.get(sid, 0.0), held)
        if best_key is None or key < best_key:
            best, best_key = c, key
    return best


def _read_answer(data) -> str:
    if not isinstance(data, dict):
        return "none"
    said = str(data.get("answer") or "").strip().strip(".").lower()
    if said == _HOLD.lower():
        return "hold"
    if said == _NOT.lower():
        return "do_not_hold"
    return "none"


async def after_thought_stand_check(call_node_json=None, urls=None, ctx=None) -> None:
    """Ask about one old stand if it is time, and log the answer. Switch off: returns at once. Never raises."""
    mine = False
    try:
        from core import flow_switch
        if not flow_switch.on(SWITCH) or call_node_json is None or not urls or _state["busy"]:
            return None
        _state["busy"] = mine = True
        now = time.time()
        rows = _rows()
        gap = _env_s("NASCENCE_STAND_CHECK_MIN_GAP_S", _DEFAULT_GAP_S)
        if rows and now - float(rows[-1].get("ts") or 0.0) < gap:
            return None
        from core import commitment_ledger as cl
        c = pick_stand(cl._load_active(), rows, now, cl._stand_kind)
        if c is None:
            return None
        from core import profile
        profile.guard_path(Path(_LOG_F))                    # no ask that could not be recorded
        sid = str(c["id"])
        hold_first = len(rows) % 2 == 0
        system, user = ask_system(hold_first), ask_user_text(str(c["statement"]))
        row = {"ts": now, "cycle_id": (ctx or {}).get("cycle_id"), "stand_id": sid,
               "statement": c["statement"], "stand_kind": cl._stand_kind(sid), "held_since": c.get("held_since"),
               "first": "hold" if hold_first else "do_not_hold", "system": system, "user": user, "record_only": True}
        try:
            data = await call_node_json(urls, system, user, max_tokens=400, temperature=0.7, tier=3)
            row.update(answer=_read_answer(data), reply=data)
        except Exception as e:
            row.update(answer="error", error=repr(e))
        row["latency_s"] = round(time.time() - now, 2)
        _append(row)
    except Exception as e:
        logger.debug("[stand-check] failed open: %s", e)
    finally:
        if mine:
            _state["busy"] = False
    return None
