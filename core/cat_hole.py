"""The cat hole (docs/staged/cat_hole.md, Phase 1, J-4877, ruled D-0991): a gap low in the study wall, under the
cupboard, that the cat can use when the garden door is shut.

SHADOW FIRST. Hot flag `cat_hole_live` in data/life_flags.json, default False. While it is False nothing here
changes any behaviour: each entry point returns exactly what the old code computed, and writes a would-have row
to data/logs/cat_hole_shadow.jsonl wherever the new answer would differ. Flipping it live is a separate founder
decision after a shadow read.

D-0434: Du never reads the gap off a gauge or a description. Nothing in this module returns text, and no
renderer, HUD row, look line or _study_state_phrase reads it. The only way it shows is by consequence
(a colder floor, a cat who is somewhere she could not have come from, a mouse in a shut room).

Phase 1 rulings (D-0991): one gap, under the cupboard, never blockable (blocked_until is always 0); the cupboard
look pool never names it; mice rates unchanged; GAP_DRAUGHT_* (in study_life) are guesses kept for the first
shadow read. The gap is a fixed fact of the world, so nothing is stored: `gap_state()` is the private gap dict
(exists, blocked_until). Nothing here writes the study store.

Every function has its own try/except and local imports and fails open to the OLD behaviour.
"""
from __future__ import annotations

import json
import logging
import os
import time
from pathlib import Path

logger = logging.getLogger("nascence.cat_hole")

_DATA = Path(__file__).parent.parent / "data"
_FLAGS = _DATA / "life_flags.json"
_LOG = _DATA / "logs" / "cat_hole_shadow.jsonl"

ROTATE_BYTES = 4_000_000          # one rotated generation (.1) kept, like the other shadow logs
THROTTLE_S = 300.0                # one row per kind+via per this many seconds (a continuous read must not flood the log)
DEFAULT_GAP = {"exists": True, "blocked_until": 0}   # Phase 1: one gap, never blockable

_flag_cache: dict = {"ts": 0.0, "on": False}
_last_row: dict = {}


def cat_hole_live() -> bool:
    """Hot flag, cached 10 s: a flip lands within seconds, no restart. Default False."""
    try:
        now = time.time()
        if now - _flag_cache["ts"] > 10.0:
            try:
                d = json.loads(_FLAGS.read_text(encoding="utf-8")) if _FLAGS.exists() else {}
            except Exception:
                d = {}
            _flag_cache["on"] = bool(d.get("cat_hole_live", False))
            _flag_cache["ts"] = now
        return bool(_flag_cache["on"])
    except Exception:
        return False


def gap_state() -> dict:
    """The private gap dict. Phase 1: always exists, blocked_until always 0 (D-0991 Q2)."""
    return dict(DEFAULT_GAP)


def gap_usable(now: float | None = None) -> bool:
    """True iff the gap exists and is not blocked. A world fact; the flag decides whether it is APPLIED."""
    try:
        g = gap_state()
        t = time.time() if now is None else now
        return bool(g.get("exists")) and float(g.get("blocked_until") or 0) <= t
    except Exception:
        return False


def shadow_row(kind: str, **fields) -> bool:
    """Append one would-have row (throttled per kind and via, J-5663), through the live-store write fence. Never raises."""
    try:
        now = time.time()
        key = (kind, fields.get("via"))
        if now - _last_row.get(key, 0.0) < THROTTLE_S:
            return False
        from core import profile
        path = profile.guard_path(_LOG)    # D-0179: the real data/ only for the live boot
        _last_row[key] = now
        row = {"ts": round(now, 1), "kind": kind}
        row.update(fields)
        path.parent.mkdir(parents=True, exist_ok=True)
        try:
            if path.exists() and path.stat().st_size >= ROTATE_BYTES:
                os.replace(path, path.with_name(path.name + ".1"))
        except Exception:
            pass
        with open(path, "a", encoding="utf-8") as f:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
        return True
    except Exception as exc:
        logger.debug("[cat_hole] shadow row not written (non-fatal): %s", exc)
        return False


def can_get_in(location: str, old: bool) -> bool:
    """`_can_get_in`'s answer: old (= indoors, or door open) OR the gap. Shadow while the flag is off."""
    try:
        new = bool(old) or gap_usable()
        if new != bool(old):
            shadow_row("can_get_in", location=location, door_open=False, old=bool(old), new=new)
            if cat_hole_live():
                return new
        return bool(old)
    except Exception:
        return bool(old)


def crosses_shut_door(door_open: bool, location: str, via: str) -> bool:
    """Any reader of the CAT's own way across the garden wall (tick gate, cat_ears reaction, cat_tom hide):
    True if she may cross although the door is shut. False while the flag is off (old behaviour), with a
    would-have row when the gap would have let her."""
    try:
        if door_open or not gap_usable():
            return False
        shadow_row("crossing", via=via, location=location, door_open=False, old=False, new=True)
        return cat_hole_live()
    except Exception:
        return False


def quiet_arrival(state: dict, now: float) -> None:
    """A live INBOUND gap crossing is quiet and ends at a hidden indoor spot (she does not come to the door). Called
    only after crosses_shut_door() returned True, so the flag is on. No door sound is made anywhere on this path.
    A destination outside the house (outbound) is left where it is (J-5663, F-6600)."""
    try:
        import random
        from core import cat as _cat
        loc = str(state.get("location") or "")
        if loc not in _cat._INDOOR_SPOTS:
            return
        if loc not in ("under_the_bed", "cupboard_top", "under_desk"):
            state["location"] = random.choice(("under_the_bed", "cupboard_top", "under_desk"))
        state["_gap_cross_ts"] = now
    except Exception:
        pass


def quiet_destination(state: dict, loc: str, now: float) -> str:
    """quiet_arrival for a caller that has not moved her yet (cat_ears._begin, which may walk her there):
    where a live gap crossing aimed at `loc` ends. Stamps `state` only when the crossing is inbound."""
    try:
        aim = {"location": loc}
        quiet_arrival(aim, now)
        if "_gap_cross_ts" in aim:
            state["_gap_cross_ts"] = now
        return str(aim["location"])
    except Exception:
        return loc


def leave_route_gap(indoors: bool) -> bool:
    """`_leave_route`'s "gap" arm: she is indoors, door shut, the gap is usable and the flag is live."""
    try:
        if not indoors or not gap_usable():
            return False
        shadow_row("leave_route", door_open=False, old="none", new="gap")
        return cat_hole_live()
    except Exception:
        return False


def draught_extra(door_open: bool, windy: bool) -> float:
    """What the gap adds to study_life.draught(): 0.0 while the flag is off (a shadow row records what it would
    have been). Door open: the open door dominates, nothing is added."""
    try:
        if door_open or not gap_usable():
            return 0.0
        from core import study_life as _sl
        extra = float(_sl.GAP_DRAUGHT_BASE) + (float(_sl.GAP_DRAUGHT_WINDY) if windy else 0.0)
        shadow_row("draught", door_open=False, windy=bool(windy), old=0.0, new=round(extra, 4))
        return extra if cat_hole_live() else 0.0
    except Exception:
        return 0.0


def note_live_mouse(door_open: bool, now: float) -> None:
    """A live-mouse arc starting with the door shut: with the gap that is explainable. Shadow row only; the arc's
    own timing and prose are unchanged (section 3c)."""
    try:
        if not door_open and gap_usable():
            shadow_row("live_mouse_shut_door", door_open=False, via="gap")
    except Exception:
        pass


def gap_crossing(state: dict, now: float, via: str = "tick_gate") -> bool:
    """The tick door gate's one-line call: True iff she crosses the shut door through the gap (live only); the
    crossing is then quiet (no door sound, no doorstep stop). False = the old 'asking in/out' stands."""
    try:
        if crosses_shut_door(False, str(state.get("location") or ""), via):
            quiet_arrival(state, now)
            return True
        return False
    except Exception:
        return False
