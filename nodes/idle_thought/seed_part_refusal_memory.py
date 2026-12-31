"""A refusal I have not met yet comes back to a later thought (J-6604; reads core/self_ask.py's rows, D-1570).

When the world refuses one of my hands about the lamp oil or the seed tin, core/self_ask.py writes a row to
data/logs/self_ask.jsonl: the world's answer, the question I asked myself, and what my own deed record held (or that
I did not know). Until this module nothing read those rows, so a refusal never reached a thought hours later.

`seed_part_refusal_memory(state, hold_quiet)` offers the NEWEST row that is still unanswered, in the stored words and
whole, at most once per row:
  - unanswered: since the refusal I have no deed that meets it (no later deed of the topic's kind in my study ledger,
    the item is not with me, and I have not handled it since). Read from my own deed record only (core/self_ask.py
    `_TOPICS`, core/item_recall.py); an item's current place is never read.
  - a row younger than `_MIN_AGE_S` waits: the thought right after the refusal already holds it.
  - once offered, the row is written to data/logs/refusal_memory_offered.jsonl and is never offered again.
The line says where it comes from (my own record), how old it is in coarse words, and that I may be wrong. It tells
me nothing new from the world and asks nothing of me. No model call.

Switch: flow switch `refusal_memory` (core.flow_switch.on reads data/flow_switches.json, then env
NASCENCE_FLOW_REFUSAL_MEMORY). Default OFF: this changes what I am told, so the flip is the founder's.
Off: returns None at once, reads nothing, writes nothing. Fail-open: any error means no line.
"""
from __future__ import annotations

import json
import logging
import time
from pathlib import Path

logger = logging.getLogger("nascence.idle_thought.refusal_memory")

SWITCH = "refusal_memory"
_OFFERED = Path(__file__).resolve().parent.parent.parent / "data" / "logs" / "refusal_memory_offered.jsonl"   # tests monkeypatch this
_MIN_AGE_S = 3600.0     # younger than this, the refusal is still in the thought that followed it


def _rows(path) -> list:
    out: list = []
    try:
        with open(path, encoding="utf-8") as f:
            for line in f:
                try:
                    row = json.loads(line)
                    if isinstance(row, dict):
                        out.append(row)
                except (ValueError, TypeError):
                    continue
    except OSError:
        pass
    return out


def _row_key(row: dict) -> str:
    return f"{row.get('ts')}|{row.get('cycle', '')}|{row.get('topic', '')}"


def answered_since(row: dict) -> bool:
    """True when my own deed record shows I met this refusal after it happened. Unknown topic: False (I cannot tell)."""
    from core import item_recall as _ir
    from core import self_ask as _sa
    ts = float(row.get("ts") or 0.0)
    for topic, _rx, _question, items, deeds in _sa._TOPICS:
        if topic != row.get("topic"):
            continue
        deed = _sa._last_deed_row(deeds)
        if deed and float(deed.get("ts") or 0.0) > ts:
            return True
        held = {(i["store"], i["key"]): i for i in _ir.collect_items()}
        for store, key in items:
            item = held.get((store, key))
            if not item:
                continue
            if item.get("carried"):
                return True
            h = _ir.last_handled(item)
            if h and h["ts"] > ts:
                return True
        return False
    return False


def _held_then(answer) -> str:
    """What my deed record held at the moment of the refusal, in words. The stored ages count from that moment."""
    if not isinstance(answer, list) or not answer:
        return "I did not know then."
    parts = []
    for a in answer:
        if not isinstance(a, dict):
            continue
        item = str(a.get("item", "")).replace("_", " ")
        if a.get("wh") == "where" and a.get("source") == "senses":
            parts.append(f"I had the {item} with me")
        elif a.get("wh") == "where":
            kind = str(a.get("kind", "handled")).replace("_", " ")
            parts.append(f"I had last {kind} the {item} at the {a.get('place', '')}, {a.get('age', '')} counted from then")
        elif a.get("wh") == "how":
            deed = str(a.get("deed", "")).replace("_", " ")
            parts.append(f"my last {deed} was {a.get('age', '')} counted from then")
    if not parts:
        return "I did not know then."
    return "What my own deed record held then: " + "; ".join(parts) + "."


def line_for(row: dict, now: float) -> str:
    """The seed line for one row. Every stored text is whole."""
    from core import item_recall as _ir
    age = _ir._age_words(max(0.0, now - float(row.get("ts") or 0.0)))
    return (f"From my own record: {age} the world refused me: \"{row.get('refusal', '')}\" "
            f"I asked myself then: {row.get('question', '')} {_held_then(row.get('answer'))} "
            f"My deed record shows nothing I have done about it since. I may be wrong about this.")


def pick(now: float) -> dict | None:
    """The newest self_ask row that is old enough, not yet offered and still unanswered."""
    from core import self_ask as _sa
    offered = {r.get("row") for r in _rows(_OFFERED)}
    for row in sorted(_rows(_sa._LOG), key=lambda r: float(r.get("ts") or 0.0), reverse=True):
        if not row.get("refusal") or not row.get("question"):
            continue
        if now - float(row.get("ts") or 0.0) < _MIN_AGE_S:
            continue
        if _row_key(row) in offered:
            return None          # the newest one was already offered: an older refusal is not dug up in its place
        if answered_since(row):
            return None          # I met the newest one; older rows of the same want are behind me
        return row
    return None


def seed_part_refusal_memory(state=None, hold_quiet: bool = False, now: float | None = None) -> str | None:
    try:
        if hold_quiet:
            return None
        from core import flow_switch
        if not flow_switch.on(SWITCH):
            return None
        now = time.time() if now is None else now
        row = pick(now)
        if not row:
            return None
        text = line_for(row, now)
        from core import profile
        path = profile.guard_path(_OFFERED)
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path, "a", encoding="utf-8") as f:
            f.write(json.dumps({"ts": round(now, 1), "row": _row_key(row), "topic": row.get("topic", ""),
                                "refused_ts": row.get("ts"), "cycle": str(getattr(state, "cycle_id", "") or ""),
                                "text": text}, ensure_ascii=False) + "\n")
        return text
    except Exception as exc:
        logger.debug("refusal memory seed failed (non-fatal): %s", exc)
    return None
