"""SHADOW recorder: plant causes I state AFTER the evidence (J-5657, F-6587, D-1079 d). Log only.

garden.look() only reads the sentence that willed the look, before evidence_for() has shown anything, so what is
concluded afterwards is never seen. With the switch on, each delivery of evidence is remembered (in memory; a restart
forgets it) and the next READ_NEXT idle thoughts of mine are logged WHOLE to data/plant_cause_shadow.jsonl with:

  strict      clauses that name that plant (never a bare "this"/"it") AND carry a whole-word cause word
  live_guess  what the live garden_knowledge.guessed_cause() says of the same thought, for comparison

Nothing here calls bind(), changes guessed_cause(), or reaches a prompt or percept. No model call.
Switch NASCENCE_PLANT_CAUSE_SHADOW, default OFF: off means nothing is remembered and nothing is written.
Reading a thought is two calls around _think in the monologue's run loop: before_tick() before, after_tick() after, so
the thought that willed the look (same tick) is never counted as coming after the evidence.
"""
from __future__ import annotations

import json
import logging
import os
import re
import threading
import time
from pathlib import Path

logger = logging.getLogger("nascence.plant_cause_shadow")

READ_NEXT = 5            # my next few idle thoughts
MAX_AGE_S = 2 * 3600     # evidence older than this is no longer "just seen"
_LOG = Path(__file__).resolve().parent.parent / "data" / "plant_cause_shadow.jsonl"
_FORMS = {"freeze": ("freezing", "froze", "frozen"), "dry": ("dried", "dries", "drier", "dryness"),
          "net": ("netted",)}
_pending: dict[str, dict] = {}     # plant_id -> entry
_lock = threading.Lock()


def enabled() -> bool:
    return os.environ.get("NASCENCE_PLANT_CAUSE_SHADOW", "0").strip().lower() in ("1", "true", "on", "yes")


def _write(rec: dict) -> None:
    from core import profile
    path = profile.guard_path(_LOG)
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "a", encoding="utf-8") as f:
        f.write(json.dumps(rec, ensure_ascii=False) + "\n")


def note_evidence(plant_id: str, species: str, names=()) -> None:
    """evidence_for() has just been put in a look's answer for this plant."""
    try:
        if not enabled():
            return
        ts = round(time.time(), 1)
        words = {species.replace("_", " ")} | {re.sub(r"^(?:the|a|an) ", "", str(n).lower()) for n in names}
        words |= {w[:-3] + "y" for w in words if w.endswith("ies")}
        with _lock:
            _pending[plant_id] = {"plant": plant_id, "species": species, "ts": ts, "names": sorted(words), "read": 0}
        _write({"kind": "evidence", "ts": ts, "plant": plant_id, "species": species})
    except Exception as e:
        logger.warning("[plant-cause shadow] evidence not noted: %s", e)


def strict_match(text: str, names) -> list[dict]:
    """Clauses naming the plant that also carry a cause word, both matched as whole words."""
    from core import garden_knowledge as gk
    plant = re.compile(r"\b(?:" + "|".join(re.escape(n) for n in names) + r")(?:s|es)?\b")
    out = []
    for clause in gk._clauses((text or "").lower()):
        if not plant.search(clause):
            continue
        rest = plant.sub(" ", clause)     # a plant's own name is never its cause
        causes = {}
        for tag, words in gk._CAUSE_WORDS.items():
            hits = [m.group(0) for w in words
                    for m in [re.search(r"\b(?:" + "|".join((re.escape(w) + r"(?:s|es|d|ed|ing|y)?",) + _FORMS.get(w, ()))
                                        + r")\b", rest)] if m]
            if hits:
                causes[tag] = hits
        if causes:
            out.append({"clause": clause, "causes": causes})
    return out


def before_tick(state) -> tuple | None:
    """Evidence already seen when the tick starts, so a look made DURING the tick waits for the next one."""
    try:
        if not enabled():
            return None
        recent = getattr(state, "recent_inner_thoughts", None) or []
        with _lock:
            entries = list(_pending.values())
        return entries, (recent[-1] if recent else None)
    except Exception as e:
        logger.warning("[plant-cause shadow] before tick failed: %s", e)
        return None


def after_tick(before: tuple | None, state, system_note: bool = False) -> None:
    """Log the thought this tick produced against each plant whose evidence came before the tick."""
    try:
        if before is None or system_note:
            return
        entries, last = before
        recent = getattr(state, "recent_inner_thoughts", None) or []
        if not recent or recent[-1] is last or not entries:
            return
        thought = recent[-1].get("thought") or ""
        if not thought:
            return
        from core import garden_knowledge as gk
        now = time.time()
        for e in entries:
            with _lock:
                if _pending.get(e["plant"]) is not e:      # replaced by a newer look
                    continue
                e["read"] += 1
                stale = now - e["ts"] > MAX_AGE_S
                if stale or e["read"] >= READ_NEXT:
                    del _pending[e["plant"]]
            if stale:
                continue
            _write({"kind": "thought", "ts": round(now, 1), "plant": e["plant"], "species": e["species"],
                    "evidence_ts": e["ts"], "nth": e["read"], "thought": thought,
                    "strict": strict_match(thought, e["names"]),
                    "live_guess": gk.guessed_cause(thought, e["species"])})
    except Exception as exc:
        logger.warning("[plant-cause shadow] thought not read: %s", exc)
