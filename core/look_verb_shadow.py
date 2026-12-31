"""J-4993 (ruling FQ-2, 2026-12-07): SHADOW of the "look needs a look verb" rule. Log only; changes nothing.

The rule under test: volition + a look object is not a look DEED ("I will go out to the garden"). Today the
ungated look family reads DEED from those two alone (F-5690). The live flip is a separate, later job.

Each row is one live look DEED that the rule would drop (no look verb reaches a look object), with what the
hand did with it. `kept_wide` says the variant that counts the look hand's own verbs (study, gaze, examine ...)
would have kept it.

J-6142 (2026-12-24) read the first 286 rows: the strict rule would lose real looks ("simply watch the hawk fall",
"examine the worms"), because the verb reaches a thing the look table does not list. So it was not flipped.
`kept_willed` shadows the proposed widening: a look verb after a volition opener in the same sentence, any object;
"see if/how/what/whether" is not counted. The sentence reader's own acts are not logged: the rule never drops them.

J-6453 (2026-12-31): the widening is LIVE in core/literal_will.py (kept_willed lives there now). The volition + object
path of the look family needs a willed look verb somewhere in the thought, so rows here now all carry kept_willed=true
unless they came from another caller; a dropped look shows as features.no_willed_look in the literal_will log.
"""
from __future__ import annotations

import logging
import re
import time
from pathlib import Path

from core import profile, shadow_log
from core.literal_will import _FAMILIES, _NOT_NOUN, kept_willed

logger = logging.getLogger("nascence.look_verb_shadow")

_LOG = Path(__file__).parent.parent / "data" / "look_verb_shadow.jsonl"

# The verbs dispatch._look itself accepts that the look family's table does not list. check/open read only for
# the letterbox, as they do in the hand.
_HAND_VERBS = ("study", "gaze", "glance", "examine", "inspect", "peer")
_BOX_VERBS = ("check", "open")
_BOX_OBJECTS = ("letterbox", "mailbox")


def reaches(clause: str, verbs: tuple, objects: tuple) -> bool:
    """One of `verbs` reaching one of `objects`, with classify()'s own boundaries and ungated reach."""
    cl = " " + " ".join((clause or "").lower().split()) + " "
    alt = "|".join(verbs)
    return any(
        re.search(_NOT_NOUN + r"(?<![\w-])(" + alt + r")(?![\w-])[^.!?]{0,50}(?<![\w-])" + re.escape(o)
                  + r"(?![\w-])", cl)
        for o in objects)


def kept_wide(clause: str) -> bool:
    spec = _FAMILIES["look"]
    return (reaches(clause, tuple(spec["verbs"]) + _HAND_VERBS, tuple(spec["objects"]))
            or reaches(clause, _BOX_VERBS, _BOX_OBJECTS))


def note(reading: dict, text: str, fired: bool, cycle_id: str = "", location: str = "") -> bool:
    """Write one row when the rule would drop this look DEED. True if it would. Fail-open, write-fenced.
    `text` is the whole text the reading came from, so the wide-verb check never judges a shortened clause."""
    try:
        if (reading.get("family") != "look" or reading.get("reader")
                or (reading.get("features") or {}).get("deed_grammar")):
            return False
        shadow_log.append(profile.guard_path(_LOG), {
            "ts": round(time.time(), 1), "cycle": (cycle_id or "")[:24], "location": location,
            "object": reading.get("object") or "", "clause": reading.get("clause") or "",
            "fired": bool(fired), "kept_wide": kept_wide(text), "kept_willed": kept_willed(text)})
        return True
    except Exception as exc:
        logger.debug("[look_verb_shadow] note failed: %s", exc)
        return False
