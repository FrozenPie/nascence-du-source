"""
Nascence - GARDEN EARTHWORKS: the test hole and the drain trench, answered as themselves (J-6504, ruling D-1638,
plan docs/staged/world_answers_the_act.md cases 3.1, 3.2 and 3.3).

WHY. On a waterlogged bed I willed four different digs in a row: by hand, a small test hole, a drain trench, a plain
dig. All ten got the one stock line ("The bed is waterlogged ... Let it drain."), so the world gave me nothing to
tell them apart by, and the last three words told me what to do. A test hole and a trench are different acts of the
body from turning the bed, and the bed's state can answer each one differently.

WHAT IT READS AND CHANGES IN THE WHOLE. Reads the garden state (bed moisture, which tools are at the bed) and the
dig row of the one table (core/actions.py, with DIG_HOLE_OBJECTS / DIG_TRENCH_OBJECTS kept beside it). Changes the
garden state only:
  test hole  `hole = {ts, by}` and one ledger row (deed test_hole). The bed is NOT turned: weeds, moisture and dug_ts
             are untouched. It is sight of the soil, the same kind of thing as seeing its colour. Not a number.
  trench     `trench = {ts}` and one ledger row (deed trench). Standing surface water goes at once (moisture down
             TRENCH_SURFACE_DROP when over WATERLOGGED), and while the trench is open garden._water_step drains the
             water above field capacity with a half-life of TRENCH_DRAIN_HALF_DAYS in place of 0.5 days.
Both stay open OPEN_DAYS (the hole falls in, the trench silts shut) and a full dig of the bed fills them. While one is
open the bed's own scene line carries it with what stands in it now, so I can look again later and see the water gone
down. Nothing here reaches a prompt except through that scene line and the hand's answer; nothing is scored.

THE ANSWER (plan section 4). Every line says what happened or what is so now, in words I named or that stand at the
bed. No line names another act, a place to go, a time to come back or a condition under which the deed would work,
and none holds an imperative. Each is a function of (act, state): the first cut changes the state, and every repeat
after it returns the one state-true "already" line until the bed's water really moves.

A HOLE OR TRENCH PLACED AT ANOTHER THING THAN THE BED (J-6564, from F-7804). "Dig a trench around the tree's base"
was answered "You cut a narrow trench along the low edge of the bed": a place I did not name. The world has a hole
and a trench only at the bed, so a clause that puts the cut at the tree, the hedge, the wall, the fence, the lawn, the
harakeke, the doorstep, the path, the barrel or the gate, and does not name the bed, gets no answer at all: nothing
is cut, the bed is not dug either, no row is written (which() says 'elsewhere', act() returns ''). One thought of
this shape in 82,121 hands_trace rows on 2026-12-25.

"DIG BY HAND" (plan section 8) is answered as a shallower test hole, not as an act of its own.

SWITCH `garden_earthworks`, OFF unless turned on (founder instruction 2026-12-25: built behind the switch with the
first-guess numbers, replayed on the refusal pairs, and he looks before it goes on). On = the line
`NASCENCE_FLOW_GARDEN_EARTHWORKS=1` in config/du_switches.env, read at start: the same env name puts
"hole" and "trench" into the dig row at import (core/actions.py), so the gate and this hand agree. Off: act() returns
None, waterlogged_line() returns '', the drain rate and the scene are as before, and dig() is byte-identical to the
code before this module existed. Zero LLM.
"""
from __future__ import annotations

import logging
import re
import time

from core import profile

logger = logging.getLogger("nascence.garden_earthworks")

SWITCH = "garden_earthworks"

# First-guess numbers (plan section 8), sized against garden._water_step. They are the founder's to move.
OPEN_DAYS = 7.0                  # a hole falls in and a trench silts shut after this long
TRENCH_DRAIN_HALF_DAYS = 0.25    # garden._DRAIN_HALF_DAYS is 0.5: an open trench drains the bed twice as fast
TRENCH_SURFACE_DROP = 0.03       # the standing surface water that runs into a fresh trench at once
WATERLOGGED = 0.85               # the same line garden.dig() refuses a full dig above
FIELD_CAPACITY = 0.75            # garden._FIELD_CAPACITY: what the soil holds
DAMP = 0.4                       # the same line garden.water() calls the soil pale and dry below

# The manner "by hand", read only in a clause that already wills a dig. A hand-level split of an already-willed
# deed (the precedent is garden._RESTLESS_IDIOM), not a second copy of the table's grammar.
# J-6564: the cut placed at a thing of the garden that is not the bed ("a trench around the tree's base", "a hole
# by the wall", "a trench round the base of the tree"). Read only in the clause that already wills the hole or trench.
_ELSEWHERE = re.compile(r"(?<![a-z-])(?:hole|trench)(?![a-z-])[^.!?;,]{0,40}?(?<![a-z-])"
                        r"(?:around|round|at|by|beside|under|beneath|near|behind|along|against|next to)\s+"
                        r"(?:[a-z'’-]+\s+){0,4}?(?:tree|tree['’]s|trunk|hedge|wall|fence|lawn|harakeke|flax|doorstep|path|barrel|gate)(?![a-z-])")
_NAMES_BED = re.compile(r"(?<![a-z-])bed(?![a-z-])")
_BY_HAND = re.compile(r"(?<![a-z-])(?:by hand|with (?:(?:my|both|bare|my bare|my own|my two) )?(?:hands|fingers))(?![a-z-])")


def on() -> bool:
    """Off by default. The hot file decides when it names the switch; else the env line; else off."""
    try:
        from core import flow_switch
        return bool(flow_switch.on(SWITCH))
    except Exception:
        return False


def which(t: str) -> str | None:
    """Which dig was I handed? 'trench', 'hole', 'hole_by_hand', 'elsewhere' (a hole or trench I placed at another
    thing of the garden than the bed, J-6564), or None for the plain dig of the bed. The first clause that wills a
    dig decides, read the way garden._wills_dig reads it."""
    try:
        from core import actions as _ac, hands as _h2, garden as _g
        row = _ac.BY_FAMILY["dig"]
        for cl in re.split(r"(?<=[.!?;])\s+", (t or "").lower()):
            if _g._RESTLESS_IDIOM.search(cl):
                continue
            if _h2.wants(cl, _ac.DIG_EARTHWORK_VERBS, _ac.DIG_TRENCH_OBJECTS):
                return "elsewhere" if (_ELSEWHERE.search(cl) and not _NAMES_BED.search(cl)) else "trench"
            if _h2.wants(cl, _ac.DIG_EARTHWORK_VERBS, _ac.DIG_HOLE_OBJECTS):
                return "elsewhere" if (_ELSEWHERE.search(cl) and not _NAMES_BED.search(cl)) else "hole"
            if _h2.wants(cl, row.verbs, row.objects):
                return "hole_by_hand" if _BY_HAND.search(cl) else None
        return None
    except Exception:
        return None


def _open(st: dict, key: str, now: float | None = None) -> bool:
    try:
        rec = st.get(key)
        if not isinstance(rec, dict):
            return False
        return (float(now if now is not None else time.time()) - float(rec.get("ts", 0))) < OPEN_DAYS * 86400
    except Exception:
        return False


def hole_open(st: dict, now: float | None = None) -> bool:
    return on() and _open(st, "hole", now)


def trench_open(st: dict, now: float | None = None) -> bool:
    return on() and _open(st, "trench", now)


def _band(m: float) -> str:
    return "standing" if m > WATERLOGGED else "wet" if m > FIELD_CAPACITY else "damp" if m >= DAMP else "dry"


_HOLE_CUT = {
    "standing": " Brown water seeps in from the sides and stands in the bottom.",
    "wet": " The sides shine wet and hold; no water gathers.",
    "damp": " The soil is dark and damp all the way down.",
    "dry": " Pale and dry at the top, a little darker at the bottom.",
}
_HOLE_NOW = {
    "standing": "water standing in the bottom of it.",
    "wet": "its sides shining wet, no water in it.",
    "damp": "its sides dark and damp.",
    "dry": "its sides pale and dry.",
}
_TRENCH_CUT = {
    "standing": " Water runs off the surface into it and stands there, creeping toward the end.",
    "wet": " Water seeps from the cut side and gathers along the bottom.",
    "damp": " It stays empty.",
    "dry": " It stays empty.",
}
_TRENCH_NOW = {
    "standing": "water standing in it.",
    "wet": "a little water lying along the bottom of it.",
    "damp": "empty.",
    "dry": "empty.",
}


def _tool_at_bed(st: dict) -> str:
    """'fork', 'trowel' or '' — the same test, in the same order, as garden.dig()."""
    it_trowel, it_fork = st["items"].get("trowel") or {}, st["items"].get("hand_fork") or {}
    if it_fork.get("carried") or it_fork.get("place") == "garden":
        return "fork"
    if it_trowel.get("carried") or it_trowel.get("place") == "garden":
        return "trowel"
    return ""


def _test_hole(st: dict, by_hand: bool) -> str:
    from core import garden as _g
    m = float(st.get("moisture", 0.4))
    if hole_open(st):
        return "The hole is already there, " + _HOLE_NOW[_band(m)]
    tool = "" if by_hand else _tool_at_bed(st)
    st["hole"] = {"ts": time.time(), "by": tool or "hand"}
    _g._save(force=True)
    _g._log(_g._LEDGER, {"deed": "test_hole", "by": tool or "hand", "saw": _band(m)})
    lead = ("You cut a small hole a hand deep." if tool
            else "You scoop out a small hole with your fingers, half a hand deep.")
    return lead + _HOLE_CUT[_band(m)]


def _trench(st: dict) -> str | None:
    from core import garden as _g
    m = float(st.get("moisture", 0.4))
    if trench_open(st):
        return "The trench is already cut along the low edge of the bed, " + _TRENCH_NOW[_band(m)]
    if not _tool_at_bed(st):
        return None                      # no tool at the bed: garden.dig()'s own next line answers, as it always has
    st["trench"] = {"ts": time.time()}
    if m > WATERLOGGED:
        st["moisture"] = round(max(0.0, m - TRENCH_SURFACE_DROP), 3)
    _g._save(force=True)
    _g._log(_g._LEDGER, {"deed": "trench", "saw": _band(m)})
    return "You cut a narrow trench along the low edge of the bed." + _TRENCH_CUT[_band(m)]


def act(txt: str, st: dict) -> str | None:
    """garden.dig()'s one call, made once I am known to stand at the bed. A sentence when the deed is a test hole or
    a drain trench; '' when the hole or trench was placed at another thing than the bed (no answer, nothing done,
    J-6564); None for the plain dig, and always None while the switch is off."""
    try:
        if not on():
            return None
        sub = which(txt)
        if sub == "elsewhere":
            return ""
        if sub == "trench":
            return _trench(st)
        if sub in ("hole", "hole_by_hand"):
            return _test_hole(st, by_hand=(sub == "hole_by_hand"))
        return None
    except profile.NonLiveWriteError:
        raise                                   # a non-live write must reach the caller, as every garden hand lets it
    except Exception as exc:
        logger.debug("[garden-earthworks] act failed (non-fatal): %s", exc)
        return None


def waterlogged_line(tool: str) -> str:
    """Plan case 3.3: the plain dig on a waterlogged bed is still a no, and says only what happened. '' while the
    switch is off, so garden.dig() keeps its old sentence."""
    try:
        if not on():
            return ""
        return (f"You push the {tool or 'trowel'} in and the bed closes over it like porridge; water fills the cut. "
                f"Nothing turns.")
    except Exception:
        return ""


def filled_by_dig(st: dict) -> None:
    """A full dig of the bed fills the hole and the trench. No switch test: turned earth fills them either way."""
    try:
        st.pop("hole", None)
        st.pop("trench", None)
    except Exception:
        pass


def drain_half_days(st: dict, now: float, default: float) -> float:
    """The half-life garden._water_step drains the bed's water above field capacity with: the trench's while one is
    open, else `default` untouched."""
    try:
        return TRENCH_DRAIN_HALF_DAYS if trench_open(st, now) else default
    except Exception:
        return default


def scene_line(st: dict) -> str:
    """What the bed's own summary adds while a hole or a trench is open: what is there and what stands in it now.
    '' when neither is open or the switch is off. Leading space included, as garden.bed_summary() joins its parts."""
    try:
        if not on():
            return ""
        band = _band(float(st.get("moisture", 0.5)))
        out = ""
        if _open(st, "hole"):
            out += " A small hole is cut in the bed, " + _HOLE_NOW[band]
        if _open(st, "trench"):
            out += " A narrow trench runs along the low edge of the bed, " + _TRENCH_NOW[band]
        return out
    except Exception:
        return ""
