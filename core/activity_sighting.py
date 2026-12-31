"""One sighting, one row and one memory: the cat-observation fix (D-1149 C, J-5226, D-1626, J-6467, F-6085, F-6100).

`core/activity_memory.py` keeps ONE counter fragment per (action_type, target), so 304 cat observations share one fragment with no
place, weather or identity. This helper logs, for each recorded deed, a row of what the WORLD says at that instant (hot flag
`activity_sighting_shadow` in data/life_flags.json, default OFF, log only).
D-1626 (travis, 2026-12-24): with hot flag `activity_sighting_write` on, each cat sighting is also kept as its OWN memory
fragment (the counter fragment and activity_events stay). It names the house cat ONLY when her place is where I am and the
tom is away; otherwise it has no subject. Revisit if a written sighting names the wrong cat.
Subject identity comes from the world state (cat_tom location/activity), never from the target text (F-6100: text-cue labels
missed tom's visit windows). Plan: docs/staged/cat_observations.md. Called by one line at the end of `activity_memory.record`.
"""
from __future__ import annotations

import json
import logging
import re
import time
from pathlib import Path

from core import profile

logger = logging.getLogger("nascence.activity")

_DATA = Path(__file__).resolve().parent.parent / "data"
_LEDGER = _DATA / "activity_sighting_shadow.jsonl"
_FLAGS_F = _DATA / "life_flags.json"
_CAT_WORDS = re.compile(r"\b(cat|cats|kitten|tom|tomcat)\b", re.I)
_SIGHTING_ACTIONS = ("observe", "look", "watch", "see", "call")
_VERBS = {"observe": "watched", "look": "looked at", "watch": "watched", "see": "saw", "call": "called to"}
_TOM_WORDS = re.compile(r"\b(tom|tomcat)\b", re.I)


def _flag_on(name: str = "activity_sighting_shadow") -> bool:
    try:
        if _FLAGS_F.exists():
            return bool((json.loads(_FLAGS_F.read_text(encoding="utf-8")) or {}).get(name) or False)
    except Exception:
        pass
    return False


def _world(now: float) -> dict:
    """The world's own facts at this instant. Each read is separate so one failure loses one field."""
    out: dict = {}
    try:
        from core import cat_tom as _ct
        out["tom_present"] = bool(_ct.present())
        _ct._load()
        out["tom_location"] = str(_ct.state.get("location") or "")
        out["tom_activity"] = str(_ct.state.get("activity") or "")
        out["place"] = _ct._his_place()
        out["phase"] = _ct._phase()
        w, wind = _ct._weather()
        out["weather"], out["wind"] = w, wind
    except Exception:
        pass
    out.update(_house_cat())
    return out


def _house_cat() -> dict:
    """J-5794 (F-6750): the house cat's own state beside the tom's, so "the cat" can be told apart later."""
    try:
        from core import cat as _c
        st = _c._load()
        return {"cat_name": str(st.get("name") or ""), "cat_location": str(st.get("location") or ""),
                "cat_activity": str(st.get("activity") or "")}
    except Exception:
        return {}


def _subject(row: dict) -> str:
    """D-1626 guard: the house cat's name only when she is where I am and the tom is away, else ''.
    A target that says "tom" is never given her name."""
    try:
        from core import cat as _c
        name = row.get("cat_name") or ""
        here = _c.place_of(row.get("cat_location") or "")
        if (name and here and here == row.get("place") and row.get("tom_present") is False
                and not _TOM_WORDS.search(row.get("target") or "")):
            return name
    except Exception:
        pass
    return ""


def _attempt_sighting_write(row: dict) -> None:
    """Keep one sighting as its own memory. The deed keys are not `action_type`/`target`: activity_memory.record
    finds its counter row by those, and must never take a sighting for it."""
    try:
        from core.memory.store import store_fragment
        action, target = row["action_type"], (row.get("target") or "").strip().rstrip(".!?")
        name = _subject(row)
        content = f"I {_VERBS[action]} {target}." + (f" The cat was {name}." if name else "")
        sid = store_fragment(content=content, layer="episodic", relevance=0.5, importance=0.4,
                             keywords=["sighting", "cat"] + ([name] if name else []), origin="action",
                             abstraction_level=0, kind="episodic",
                             derived_from=[{"kind": "cat_sighting", "subject": "grey" if name else "",
                                            "subject_name": name, "deed": action, "deed_target": row.get("target"),
                                            "counter_fragment": row.get("fragment_id")}])
        row["subject"], row["sighting_fragment_id"] = name, sid
    except Exception as exc:
        logger.warning("[activity] cat sighting not kept in memory: %s", exc)


def attempt_sighting_shadow(action_type: str, target: str, fid, now: float | None = None) -> None:
    """Log one world-context row for a recorded deed, and keep a cat sighting as its own memory. Never raises."""
    try:
        shadow, write = _flag_on(), _flag_on("activity_sighting_write")
        is_cat = bool(_CAT_WORDS.search(target or "")) and (action_type or "") in _SIGHTING_ACTIONS
        if not (shadow or (write and is_cat)):
            return
        now = time.time() if now is None else now
        row = {"ts": round(now, 1), "action_type": action_type, "target": target, "fragment_id": fid, "cat_target": is_cat}
        row.update(_world(now))
        if write and is_cat:
            _attempt_sighting_write(row)
        if not shadow:
            return
        path = profile.guard_path(_LEDGER)
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path, "a", encoding="utf-8") as f:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
    except Exception as exc:
        logger.debug("[activity] sighting shadow failed (non-fatal): %s", exc)
