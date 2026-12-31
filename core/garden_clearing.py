"""
Nascence - GARDEN CLEARING: the hand that pulls the dead plants out of the raised bed (J-6505, ruling D-1638,
plan docs/staged/world_answers_the_act.md case 3.4).

WHY. When I willed "weed the dead lettuce stems" the weeding hand answered "it is clean; nothing to pull", because
weeding means live weeds and it skips a dead plant. When I willed "cut the dead lettuces" the harvest hand answered
for a crop to eat. Neither was the act I made. A dead plant stood in its slot until it rotted away 30 or 90 days on
(garden.advance), so the slot could not be sown and the bed kept saying "dead". This hand is that act, answered as
itself: every dead plant in a bed slot is pulled and carried to the heap, the slot is free now, and the plant goes to
the `gone` list with its cause of death kept and `cleared_by: du`.

WHAT IT READS AND CHANGES. Reads garden state (the plants table, which slots hold a dead crop) and the naming gate of
garden_knowledge (the same one the bed's scene uses, J-0709), so the answer never names a plant I could not already
name. Changes garden state only: `plants` loses the dead crops, `gone` gains them, one ledger row (deed clear_dead)
and one events row per plant. The heap is NOT fed here: garden._perish already put each plant's mass on the heap when
it died, and adding it again would count it twice.

THE ANSWER (plan section 4). It says what happened and what is so now, in words I named or that stand at the bed. It
names no other act, no place to go and no time to come back, and it is a function of (act, state): the same act in
the same state gives the same sentence, and once the bed holds nothing dead the answer is the one state-true line
"You go over the bed; nothing in it is dead." on every repeat.

GRAMMAR. Read from the one table (core/actions.py row `clear_dead`); no verb or object list is kept here.

SWITCH. On unless turned off: `python scripts/flow_switch.py off garden_clear_dead --force` (or env
NASCENCE_FLOW_GARDEN_CLEAR_DEAD=0 on the launcher). Off: this hand answers nothing and the garden chain reads the
thought as it did before the hand existed. Zero LLM.
"""
from __future__ import annotations

import logging
import os
import time

from core import profile

logger = logging.getLogger("nascence.garden_clearing")

FAMILY = "clear_dead"
SWITCH = "garden_clear_dead"
NOTHING_DEAD = "You go over the bed; nothing in it is dead."
_COUNT_WORDS = {2: "two", 3: "three", 4: "four", 5: "five", 6: "six", 7: "seven", 8: "eight", 9: "nine", 10: "ten",
                11: "eleven", 12: "twelve"}


def on() -> bool:
    """On by default. The hot file decides when it names the switch; else the env line; else on."""
    try:
        from core import flow_switch
        if SWITCH in flow_switch._file_switches():
            return bool(flow_switch.on(SWITCH))
        return os.environ.get(flow_switch.ENV_PREFIX + SWITCH.upper(), "1").strip().lower() in ("1", "true", "on")
    except Exception:
        return True


def wills(t: str) -> bool:
    """Does this thought will the clearing of dead plants? A table verb reaching a table object in one clause
    (every object of the row holds the word dead), unblocked, and not vetoed as no doing of mine."""
    try:
        from core import actions as _ac, hands as _h2, sentence_veto as _sv
        a = _ac.BY_FAMILY[FAMILY]
        return bool(_h2.wants(t, a.verbs, a.objects)) and not _sv.garden(t, FAMILY)
    except Exception:
        return False


def _dead_in_bed(st: dict) -> list:
    """The dead crops standing in bed slots, in slot order. A pulled weed is not one of them: the weeding hand
    already piled it at the edge and the bed's scene does not show it."""
    from core import garden as _g
    dead = [p for p in st["plants"].values()
            if p.get("slot") is not None and p.get("stage") == "dead" and _g.CATALOGUE[p["species"]]["kind"] != "weed"]
    return sorted(dead, key=lambda p: p.get("slot", 99))


def _names(dead: list) -> list:
    """[(name or '', count)] in slot order, through the naming gate. '' = a plant I cannot name yet."""
    from core import garden_knowledge as _gk
    out: list = []
    idx: dict = {}
    for p in dead:
        name, known = _gk.display_name(p["species"], "dead", p["id"])
        name = name.split(" — ")[0] if known else ""
        if name in idx:
            out[idx[name]][1] += 1
        else:
            idx[name] = len(out)
            out.append([name, 1])
    return [(n, c) for n, c in out]


def _phrase(name: str, count: int) -> str:
    """The catalogue's own name is a planting with its article ("the lettuces"); the dead-word goes inside it."""
    n = _COUNT_WORDS.get(count, str(count))
    if not name:
        return "a dead plant you cannot name yet" if count == 1 else f"{n} dead plants you cannot name yet"
    what = "the dead " + name[4:] if name.startswith("the ") else "the dead " + name
    return what if count == 1 else f"{what}, {n} of them,"


def _sentence(named: list) -> str:
    """One sentence shape for every state, so the same state always gives the same bytes. Number-neutral on purpose:
    a name may be one plant or a row of them."""
    what = " and ".join(_phrase(n, c) for n, c in named)
    return f"You pull {what} out by the root and carry what you pulled to the heap. The soil left behind is bare."


def clear(txt: str = "") -> str:
    """Pull every dead crop from the bed. '' when I am not in the garden."""
    from core import garden as _g
    _g._cross("at_the_bed")
    st = _g._load()
    if _g._where() != "garden":
        return ""
    dead = _dead_in_bed(st)
    if not dead:
        return NOTHING_DEAD
    named = _names(dead)
    now = time.time()
    for p in dead:
        pid = p["id"]
        st["plants"].pop(pid, None)
        st.setdefault("gone", []).append({"id": pid, "species": p["species"], "slot": p.get("slot"),
                                          "cause": p.get("cause", "unknown"), "died_ts": p.get("stage_ts"),
                                          "cleared_ts": now, "age_days": round(float(p.get("age_days", 0)), 1),
                                          "origin": p.get("origin"), "cleared_by": "du"})
        _g._log(_g._EVENTS, {"event": "plant_cleared", "plant": pid, "species": p["species"],
                             "cause": p.get("cause", "unknown"), "by": "du"})
    st["gone"] = st["gone"][-40:]
    _g._log(_g._LEDGER, {"deed": "clear_dead", "cleared": [p["species"] for p in dead],
                         "slots": [p.get("slot") for p in dead]})
    _g._save(force=True)
    return _sentence(named)


def act(t: str) -> str | None:
    """The garden chain's one call. None = not this hand (off, or the thought does not will it)."""
    try:
        if not on() or not wills(t):
            return None
        return clear(t) or None
    except profile.NonLiveWriteError:
        raise                                   # a non-live write must reach the caller, as every garden hand lets it
    except Exception as exc:
        logger.debug("[garden-clearing] act failed (non-fatal): %s", exc)
        return None
