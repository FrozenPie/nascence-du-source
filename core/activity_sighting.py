"""One sighting, one row: the shadow half of the cat-observation fix (D-1149 C, J-5226, F-6085, F-6100).

`core/activity_memory.py` keeps ONE counter fragment per (action_type, target), so 304 cat observations share one fragment with no
place, weather or identity. This helper logs, for each recorded deed, a row of what the WORLD says at that instant. Nothing is
written to memory and nothing reaches Du: log only, hot flag `activity_sighting_shadow` in data/life_flags.json, default OFF.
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


def _flag_on() -> bool:
    try:
        if _FLAGS_F.exists():
            return bool((json.loads(_FLAGS_F.read_text(encoding="utf-8")) or {}).get("activity_sighting_shadow") or False)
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


def attempt_sighting_shadow(action_type: str, target: str, fid, now: float | None = None) -> None:
    """Log one world-context row for a recorded deed. Never raises, never writes outside the shadow ledger."""
    try:
        if not _flag_on():
            return
        now = time.time() if now is None else now
        is_cat = bool(_CAT_WORDS.search(target or "")) and (action_type or "") in _SIGHTING_ACTIONS
        row = {"ts": round(now, 1), "action_type": action_type, "target": target, "fragment_id": fid, "cat_target": is_cat}
        row.update(_world(now))
        path = profile.guard_path(_LEDGER)
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path, "a", encoding="utf-8") as f:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
    except Exception as exc:
        logger.debug("[activity] sighting shadow failed (non-fatal): %s", exc)
