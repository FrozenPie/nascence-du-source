"""
Assessment events beside items, and a one-pass fold into words (provenance_labels section 5, D-1493, J-6084).

RECORD ONLY. Nothing here is read by recall, ranking, a prompt or any gauge. Switch `assessment_events`, default OFF:
off means record() writes nothing.

The item itself is never rewritten by this module. A change in how an item looks is a new line in the sidecar
data/assessment_events.jsonl, keyed by `kind:id` with the id its own store uses (as core/source_record.py does):
    {ts, item, kind, leans, origin, reason}
  kind    consequence | percept | retraction | challenge_answered | independent_source
  leans   for | against | neither
  origin  who or what it came from: "person:travis", "model:qwen2.5:14b", "world", "correction", ...
  reason  a short reason in words, kept whole.

The fold (D-1493): one pass over the file. One originating source counts once (its latest leaning); every model of a
family is one source. Sources that lean both ways leave the item unresolved. The result is words only, never a number,
never certainty.
"""
from __future__ import annotations

import json
import logging
import re
import time
from pathlib import Path

logger = logging.getLogger("nascence.assessment_events")

SWITCH = "assessment_events"
_F = Path(__file__).resolve().parent.parent / "data" / "assessment_events.jsonl"     # tests monkeypatch this
KINDS = ("consequence", "percept", "retraction", "challenge_answered", "independent_source")
LEANS = ("for", "against", "neither")


def on() -> bool:
    try:
        from core import flow_switch
        return bool(flow_switch.on(SWITCH))
    except Exception:
        return False


def source_of(origin: str) -> str:
    """The originating source an origin counts as. Models of one family are one source ("qwen2.5:14b" and
    "qwen3:8b" are both "model:qwen"); a person is one source however the name is written."""
    o = str(origin or "").strip().lower()
    if o.startswith("model:"):
        leaf = o[6:].replace("\\", "/").rsplit("/", 1)[-1]
        family = re.match(r"[a-z]+", leaf)
        return "model:" + (family.group(0) if family else leaf)
    return o or "unknown"


def record(item: str, kind: str, leans: str, origin: str, reason: str = "", now: float | None = None) -> bool:
    """Append one event. False when the switch is off or the event is malformed. Never raises."""
    try:
        if not on():
            return False
        if ":" not in str(item or "") or kind not in KINDS or leans not in LEANS:
            logger.debug("[assessment] refused event: item=%r kind=%r leans=%r", item, kind, leans)
            return False
        row = {"ts": float(now if now is not None else time.time()), "item": str(item), "kind": kind,
               "leans": leans, "origin": str(origin or "unknown"), "reason": str(reason or "")}
        _F.parent.mkdir(parents=True, exist_ok=True)
        with open(_F, "a", encoding="utf-8") as f:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
        return True
    except Exception as exc:
        logger.debug("[assessment] not recorded: %s", exc)
        return False


def fold(items=None) -> dict:
    """item -> words, in one pass over the file. `items` limits the answer to those keys. Items with no event are
    absent: nothing is assumed about them."""
    want = set(items) if items is not None else None
    seen: dict = {}       # item -> {"lean": {source: (ts, leans)}, "kinds": set}
    try:
        with open(_F, encoding="utf-8") as f:
            for line in f:
                try:
                    r = json.loads(line)
                    item, kind, leans, ts = r["item"], r["kind"], r["leans"], float(r["ts"])
                except Exception:
                    continue
                if want is not None and item not in want:
                    continue
                s = seen.setdefault(item, {"lean": {}, "kinds": set()})
                s["kinds"].add(kind)
                if leans == "neither":
                    continue
                src = source_of(r.get("origin"))
                if src not in s["lean"] or ts >= s["lean"][src][0]:
                    s["lean"][src] = (ts, leans)
    except FileNotFoundError:
        return {}
    except Exception as exc:
        logger.debug("[assessment] fold failed: %s", exc)
        return {}
    return {item: _words(s) for item, s in seen.items()}


def _count(n: int, one: str, more: str) -> str:
    return one if n == 1 else more


def _words(s: dict) -> str:
    pro = sum(1 for _t, v in s["lean"].values() if v == "for")
    con = sum(1 for _t, v in s["lean"].values() if v == "against")
    parts = []
    if pro:
        parts.append(_count(pro, "one source bears it out", "more than one independent source bears it out"))
    if con:
        parts.append(_count(con, "one source goes against it", "more than one independent source goes against it"))
    if pro and con:
        parts.append("it is unresolved")
    if "retraction" in s["kinds"]:
        parts.append("it was retracted once")
    if "challenge_answered" in s["kinds"]:
        parts.append("a challenge about it was answered")
    return "; ".join(parts) if parts else "looked at, with nothing settled either way"
