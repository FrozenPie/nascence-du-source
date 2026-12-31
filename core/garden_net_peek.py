"""
Nascence - LIFTING A CORNER OF THE NETTING: a look under it, not the net taken off (J-6440, from F-7645 / J-4972).

WHY. On 2026-12-19 19:06:34 I thought "I will lift a corner of the netting to see if the roots are drowning" and the
world answered "You lift the netting off the bed, roll it, and lean it against the wall" with an unnet ledger row.
garden.net() read every passing "lift" as the whole net coming off, so a look under one corner left the bed bare 45
minutes after I had netted it against the blackbird, and I have not netted it since. The world did a deed I had not
made. (One such thought in the 82,121 rows of data/hands_trace.jsonl on 2026-12-25; the two other net-hand lifts there
are the 09-28 prose false fire that J-1680 / J-1749 closed.)

WHAT IT READS AND CHANGES IN THE WHOLE. Reads the thought net() was handed (through garden._net_reads, the one
grammar the net hand already reads) and the garden state (the plants in the bed, the bed's moisture). Changes NOTHING:
the netting stays where it is, the netted flag is untouched, no ledger row is written, nothing is saved. Its sentence
reaches me only as the net hand's answer.

THE READING. Only the occurrence garden._net_direction() already decided on, and only when that verb is "lift": the
words straight after it must name ONE part of the netting (a corner, an edge, one side, a flap, the hem, an end) —
"a corner of the netting", "the netting's edge", "the netting at one corner". Plural parts ("the corners", "all four
edges") and a sentence that goes on to the whole of it (roll, whole, entire, the rest, all of it, completely) stay
the plain lift-off they always were. The net row of core/actions.py is not widened: nothing reaches this reading
that did not already reach net() and read as un-net.

THE ANSWER (docs/staged/world_answers_the_act.md section 4). What happened and what is so, in the part I named and
the words the bed already uses for its plants and its soil. No line names another act or says what to do next. The
soil is said as I would see it (standing water, dark and damp, pale and dry): sight, not a number.

SWITCH `garden_net_peek`, ON unless turned off (python scripts/flow_switch.py off garden_net_peek --force, or env
NASCENCE_FLOW_GARDEN_NET_PEEK=0). Off: part() returns '' and net() is exactly the code before this module. Zero LLM.
"""
from __future__ import annotations

import logging
import os
import re

from core import profile

logger = logging.getLogger("nascence.garden_net_peek")

SWITCH = "garden_net_peek"

_PART = r"(corner|edge|side|flap|hem|end)"
_W = r"(?:[a-z'’-]+\s+)"
_NETWORD = r"(?:net|netting)"
# straight after the verb "lift": "a corner of the netting" / "one edge of it"
_PART_OF = re.compile(r"^\s+(?:just\s+|only\s+)?(a|an|one|the|that|this|its)\s+(?:single\s+)?" + _W + r"{0,2}?" + _PART
                      + r"\s+of\s+(?:(?:the|my|that|this|its)\s+" + _W + r"{0,2}?" + _NETWORD + r"|it)(?![a-z-])")
# "the netting's edge"
_NET_S_PART = re.compile(r"^\s+(?:the|my|that|this)\s+" + _W + r"{0,2}?" + _NETWORD + r"['’]s\s+" + _W + r"?" + _PART + r"(?![a-z-])")
# "the netting at one corner"
_NET_AT_PART = re.compile(r"^\s+(?:the|my|that|this)\s+" + _W + r"{0,2}?" + _NETWORD + r"\s+(?:at|by|from|on)\s+(a|an|one|the|its)\s+"
                          + _W + r"?" + _PART + r"(?![a-z-])")
# the sentence goes on to the whole net: the plain lift-off, as before
_WHOLE = re.compile(r"(?<![a-z-])(?:roll|rolls|rolling|whole|entire|entirely|completely|altogether|the rest|all of it|all the way|"
                    r"remove|removing)(?![a-z-])")


def on() -> bool:
    """On by default. The hot file decides when it names the switch; else the env line; else on."""
    try:
        from core import flow_switch
        if SWITCH in flow_switch._file_switches():
            return bool(flow_switch.on(SWITCH))
        return os.environ.get(flow_switch.ENV_PREFIX + SWITCH.upper(), "1").strip().lower() in ("1", "true", "on")
    except Exception:
        return True


def part(t: str) -> str:
    """The one part of the netting I willed to lift ("a corner", "one edge", "the side"), or '' when the lift is of
    the netting itself, when the deciding verb is not lift, or when the switch is off. Reads the same occurrence
    garden._net_direction() decides on: the last passing verb that is not untangle, in the first sentence that has
    a passing verb."""
    try:
        if not on():
            return ""
        from core import garden as _g
        t = (t or "").lower()
        passing = [r for r in _g._net_reads(t) if not r[3]]
        if not passing:
            return ""
        voting = [r for r in passing if r[1] == passing[0][1] and r[2] not in _g._NET_NEUTRAL_VERBS]
        if not voting or voting[-1][2] != "lift":
            return ""
        pos = voting[-1][0]
        rest = re.split(r"[.;!?]", t[pos + len("lift"):], maxsplit=1)[0]
        m = _PART_OF.search(rest) or _NET_AT_PART.search(rest)
        if m:
            det, word = m.group(1), m.group(2)
        else:
            m = _NET_S_PART.search(rest)
            if not m:
                return ""
            det, word = "the", m.group(1)
        if _WHOLE.search(rest[m.end():]):
            return ""
        if det in ("that", "this", "its"):
            det = "the"
        return f"{det} {word}"
    except Exception as exc:
        logger.debug("[garden-net-peek] part failed (non-fatal): %s", exc)
        return ""


def _soil_seen(m: float) -> str:
    """The soil as it looks. The lines the bed already draws: 0.85 is where garden.dig() calls it waterlogged, 0.4
    where garden.water() calls it pale and dry, 0.2 where the bed's own summary has it cracking."""
    if m > 0.85:
        return "The soil is sodden, water standing on it."
    if m >= 0.4:
        return "The soil is dark and damp."
    if m >= 0.2:
        return "The soil is pale and dry on top."
    return "The soil is dry and pale, cracking."


def answer(st: dict, part_words: str) -> str:
    """What lifting that part shows, on a bed the netting is over. Changes nothing and writes nothing."""
    from core import garden as _g
    head = f"You lift {part_words} of the netting; the rest stays pegged over the bed."
    try:
        crops = [p for p in st["plants"].values() if p.get("slot") is not None and p["stage"] != "seed"
                 and _g.CATALOGUE[p["species"]]["kind"] != "weed"]
        parts = _g._collapse_dead_phrases([(p["stage"] == "dead", _g._stage_phrase(p))
                                           for p in sorted(crops, key=lambda q: q.get("slot", 9))])
        under = ("Under it: " + "; ".join(parts) + "." if parts else "Under it the earth is bare.")
        return head + " " + under + " " + _soil_seen(float(st.get("moisture", 0.5)))
    except profile.NonLiveWriteError:
        raise                                   # a non-live write must reach the caller, as every garden hand lets it
    except Exception as exc:
        logger.debug("[garden-net-peek] answer failed (non-fatal): %s", exc)
        return head
