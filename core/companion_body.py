"""
Nascence - Travis's body in the world (J-5970, plan docs/staged/travis_in_the_world.md slices A and B).

BEHIND ONE FLAG, default off: NASCENCE_TRAVIS_BODY=1. With it off nothing in core/companion.py changes.
This module holds the rules; core/companion.py keeps the state, the deeds and the queue and calls in here.

What the flag changes (founder rulings 2026-12-12, plan section 6):
  A. Travis has a PLACE (one of Du's places, `place` in companion_state.json, default the study) and a
     STRENGTH that fades slowly with inactivity (FADE_S). Activity (a composer press, an exchange)
     brings it back to full. The 30 minute inferred present/away switch and the arrive/leave door
     events are gone: at zero he is simply not there, no event, no message.
  B. Each deed is queued as a BODY event: what Travis did, where he was, how strong he was. It is
     worded when it is DELIVERED, from where Du is on that tick (J-2939's rule), so each witness gets
     only what reaches him from there: sight in the same place or across the door/window, a sound or
     smoke that carries one step, nothing beyond. Sounds and smoke weaken as he fades; sight does not.
  Composer messages are spoken from where Travis's body is: heard as words within one step, a voice
  calling his name two steps off, not heard at all beyond that (the composer is told).

Nothing here reads world truth Du is not near: a percept exists only for the distance it reaches.
Du's own deeds are never touched (the only deeds Travis's body waits on are Travis's own).
"""
from __future__ import annotations

import os
import time

FADE_S = float(os.environ.get("NASCENCE_TRAVIS_FADE_S", 3 * 3600))   # slow: three hours from full to gone
_CHAIN = ["study", "garden", "wood", "shore"]
_STRONG, _WEAK = 0.5, 0.15        # sound/smoke: full wording above 0.5, a faint wording above 0.15, none below

_HERE = {"study": "by the hearth", "garden": "out at the lean-to", "wood": "among the trees", "shore": "down on the shore"}


def enabled() -> bool:
    return os.environ.get("NASCENCE_TRAVIS_BODY", "").strip() == "1"


def strength(state: dict, now: float | None = None) -> float:
    """1.0 on any activity, falling in a straight line to 0.0 over FADE_S."""
    now = time.time() if now is None else now
    last = float(state.get("last_activity_ts") or state.get("since_ts") or 0.0)
    return max(0.0, min(1.0, 1.0 - (now - last) / FADE_S)) if last else 0.0


def place(state: dict) -> str:
    """Where his body is: where the errand has got him to, else where he stands."""
    er = state.get("errand")
    if er:
        return str(er.get("where") or "study")
    p = str(state.get("place") or "study")
    return p if p in _CHAIN else "study"


def dist(a: str, b: str) -> int | None:
    if a in _CHAIN and b in _CHAIN:
        return abs(_CHAIN.index(a) - _CHAIN.index(b))
    return None


def tick(state: dict, now: float) -> None:
    """Replaces the 30 minute lapse: at zero strength he is silently not there."""
    if state.get("present") and not state.get("errand") and strength(state, now) <= 0.0:
        state["present"] = False
        state["since_ts"] = None


def toggle(state: dict, present: bool, now: float) -> dict:
    """The composer's I'm here / I'm away: an activity stamp, or a silent fade to nothing. No event."""
    if present:
        state["last_activity_ts"] = now
        state["present"] = True
        state["since_ts"] = state.get("since_ts") or now
    else:
        state["present"] = False
        state["since_ts"] = None
        state["last_activity_ts"] = 0.0
    return {"ok": True, "present": present, "narration": "(Travis is here)" if present else "(Travis is gone from the room)"}


def event(state: dict, kind: str, plain: str, at: str | None = None) -> dict:
    return {"body": kind, "at": at or place(state), "s": round(strength(state), 3), "plain": plain}


def presence_line(state: dict, du_loc: str) -> str | None:
    """Standing line: only for someone in the same place. From anywhere else there is nothing to see."""
    at = place(state)
    if dist(du_loc, at) != 0:
        return None
    return f"Travis is here, {_HERE.get(at, 'near you')}."


# kind -> {relation: (strong, weak)}; weak None = a SIGHT (not weakened by his fading).
# relations at one step: "in" = Du outside, Travis in the study; "out" = Du in the study, Travis outside;
# "side" = both outside (garden and wood). Same place always gets the plain narration (he is there, he sees it).
_P = {
    "fire": {"in": ("A thread of smoke has started up from the cottage chimney, and the smell of a fire catching comes down on the air.",
                    "The faintest smell of woodsmoke on the air, from the cottage.")},
    "sweep": {"in": ("From the cottage, the scrape of a broom across the boards.", "From the cottage, very faint, something scraping the boards.")},
    "windows": {"in": ("From the cottage, the squeak of a cloth on glass.", "From the cottage, very faint, a small squeaking.")},
    "kettle": {"in": ("From the cottage, the scrape of iron on iron, a kettle on the hob.", "From the cottage, very faint, iron scraping on iron.")},
    "leave": {"in": ("The cottage door opens and Travis comes out, pulling his coat on, and goes off down the path.", None)},
    "return": {"in": ("Travis comes up the path, loaded, and goes in at the cottage door.", None)},
    "water": {"out": ("Through the window, Travis out at the barrel, filling the pail.", None)},
    # J-5971 (slice C): the founder walks Travis by the map. The cottage door seen/heard from outside, one step off.
    "walk_out": {"in": ("The cottage door opens and Travis comes out and goes off down the path.", None)},
    "walk_in": {"in": ("Travis comes up the path and goes in at the cottage door.", None)},
    "split": {"out": ("Out at the lean-to, the knock of an axe on wood.", "Out at the lean-to, very faint, a knocking."),
              "side": ("From the lean-to, the knock of an axe on wood.", "From the lean-to, very faint, a knocking.")},
}


def render(ev: dict, du_loc: str) -> str | None:
    """Worded for where Du is on the tick it is delivered. None = it does not reach him."""
    d = dist(du_loc, ev.get("at", "study"))
    if d is None:
        return None
    if d == 0:
        return ev.get("plain") or None
    kind = ev.get("body", "")
    if kind == "call":
        return "Far off, from the cottage, a voice calling your name." if d == 2 and float(ev.get("s", 0)) > 0 else None
    if d != 1:
        return None
    rel = "in" if ev["at"] == "study" else "out" if du_loc == "study" else "side"
    pair = _P.get(kind, {}).get(rel)
    if not pair:
        return None
    strong, weak = pair
    if weak is None:
        return strong
    s = float(ev.get("s", 0))
    return strong if s >= _STRONG else weak if s >= _WEAK else None


def message_reach(state: dict, du_loc: str) -> dict:
    """A composer message is spoken from where his body is. delivered: words reach him (one step or less).
    Two steps: only a voice calling his name (a percept; the words are not delivered). Beyond: not heard."""
    d = dist(du_loc, place(state))
    if d is None or d <= 1:
        return {"delivered": True}
    if d == 2:
        return {"delivered": False, "call": True,
                "note": "not heard: Du is too far away to hear the words; he heard a voice calling his name from the cottage."}
    return {"delivered": False, "call": False,
            "note": "not heard: Du is too far away to hear you at all."}


# ── J-5971 slice C: a walk, ordered from the composer map ───────────────────────────────────────────
# state["walk"] = {"to", "legs": [{"from", "to", "t0", "at"}]}. `place` stays the last place he has REACHED, so Du
# perceives him at his current step only (presence_line / render use place(state)); the walk itself is never a percept.
def walk_start(state: dict, to: str, now: float, leg_secs=None) -> dict:
    """Plan the legs from where he stands to `to`. Pure on `state` apart from writing state["walk"]. No event."""
    from core import companion_map as _m
    frm = place(state)
    if to not in _CHAIN:
        return {"ok": False, "narration": f"Unknown place: {to}"}
    if state.get("walk"):
        return {"ok": False, "narration": "Travis is already walking; wait until he arrives."}
    plan = _m.walk_plan(frm, to, leg_secs)
    if not plan:
        return {"ok": False, "narration": f"Travis is already at the {_m.LABEL[to].lower()}."}
    t, legs = float(now), []
    for a, b, secs in plan:
        legs.append({"from": a, "to": b, "t0": t, "at": t + secs})
        t += secs
    state["walk"] = {"to": to, "legs": legs}
    state["last_activity_ts"] = now     # ordering a walk is activity: he is at the keyboard
    state["present"] = True
    state["since_ts"] = state.get("since_ts") or now
    return {"ok": True, "from": frm, "to": to, "eta_s": int(round(t - now)),
            "narration": f"Travis sets off for the {_m.LABEL[to].lower()} (about {max(1, int(round((t - now) / 60)))} min)."}


def walk_advance(state: dict, now: float) -> list:
    """Move `place` to every leg's end whose time has come. Returns the arrivals [(from, to)] so the caller can emit
    the door events; clears state["walk"] on the last leg."""
    w = state.get("walk")
    if not w:
        return []
    out = []
    while w["legs"] and float(w["legs"][0]["at"]) <= now:
        leg = w["legs"].pop(0)
        state["place"] = leg["to"]
        out.append((leg["from"], leg["to"]))
    if not w["legs"]:
        state["walk"] = None
    return out
