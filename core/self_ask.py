"""self_ask.py -- self-asking S1, RECORD ONLY (plan self_asking, D-1570). First family: what I need is missing.

At a refusal from one of my hands about lamp oil or the seed tin, one row is written to data/logs/self_ask.jsonl:
the question ("where is it / how did I do it last") and what my OWN deed record returns, with source and age, or
"I do not know". Answers come only from my deeds (item histories, deed ledgers, via core/item_recall); an item's
current place is never read as an answer. No model call, nothing shown to me, no prompt change, nothing reads it.

Switch: flow switch `self_ask_record` (core/flow_switch.py). Fail-open: any error means no row.
"""
from __future__ import annotations

import json
import logging
import re
import time
from pathlib import Path

from core import profile

logger = logging.getLogger("nascence.self_ask")

SWITCH = "self_ask_record"
_LOG = Path(__file__).resolve().parent.parent / "data" / "logs" / "self_ask.jsonl"   # tests monkeypatch this

# topic -> (the refusal that raises it, my question, the items it concerns, the deeds that answer "how did I last")
_TOPICS = (
    ("lamp_oil",
     re.compile(r"\b(?:lamp|lantern) is dry\b|\bno more lamp oil\b|\boil can is not to hand\b", re.I),
     "Where is the lamp oil, and how did I fill it last?",
     (("study", "oil_can"), ("study", "oil_tin")),
     ("lamp_fill", "lantern_fill")),
    ("seed_tin",
     re.compile(r"\bthe tin is not here\b|\bseed tin is not out here\b", re.I),
     "Where is the seed tin, and how did I last handle it?",
     (("garden", "seed_tin"),),
     ()),
)


def _last_deed_row(names: tuple) -> dict | None:
    """My own newest row for one of these deeds in the study ledger."""
    if not names:
        return None
    from core import study_life as _sl
    best = None
    try:
        with open(_sl._LEDGER, encoding="utf-8") as f:
            for line in f:
                try:
                    row = json.loads(line)
                    if row.get("deed") in names and row.get("ts") and (best is None or row["ts"] > best["ts"]):
                        best = row
                except (ValueError, TypeError, AttributeError):
                    continue
    except OSError:
        return None
    return best


def answers_for(items: tuple, deeds: tuple, now: float) -> list:
    """What my deed record holds for this question. Empty means I do not know."""
    from core import item_recall as _ir
    out: list = []
    held = {(i["store"], i["key"]): i for i in _ir.collect_items()}
    for store, key in items:
        item = held.get((store, key))
        if not item:
            continue
        if item.get("carried"):
            out.append({"wh": "where", "item": key, "source": "senses", "answer": "I have it with me"})
            continue
        h = _ir.last_handled(item)
        if h:
            age = max(0.0, now - h["ts"])
            out.append({"wh": "where", "item": key, "source": "deed", "kind": h["kind"], "place": h["place"],
                        "age_s": round(age), "age": _ir._age_words(age)})
    row = _last_deed_row(deeds)
    if row:
        age = max(0.0, now - float(row["ts"]))
        out.append({"wh": "how", "source": "deed", "deed": row["deed"], "age_s": round(age), "age": _ir._age_words(age)})
    return out


def after_hand(hand: str, answer: str, cycle_id: str = "", now: float | None = None) -> None:
    """Called once for every hand that answers. Writes a row only when the answer is one of the refusals above."""
    try:
        from core import flow_switch
        if not flow_switch.on(SWITCH):
            return
        for topic, rx, question, items, deeds in _TOPICS:
            if not rx.search(answer or ""):
                continue
            now = time.time() if now is None else now
            found = answers_for(items, deeds, now)
            path = profile.guard_path(_LOG)
            path.parent.mkdir(parents=True, exist_ok=True)
            with open(path, "a", encoding="utf-8") as f:
                f.write(json.dumps({"ts": round(now, 1), "cycle": cycle_id, "hand": hand, "topic": topic,
                                    "refusal": answer, "question": question, "known": bool(found),
                                    "answer": found or "I do not know"}, ensure_ascii=False) + "\n")
            return
    except Exception as exc:     # a record-only side path never disturbs the hand
        logger.debug("[self_ask] skipped: %s", exc)
