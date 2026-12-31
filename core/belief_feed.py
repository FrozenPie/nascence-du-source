"""J-6659 / D-1683: the widened feed of the shadow belief ledger (object_permanence Phase 1, new pre-registration
in docs/staged/object_permanence.md section 7). Before it the ledger learned only from study look/carry (F-7892).

An item is perceived when a hand's answer or an arrival scene line names it AND it is to hand (carried, or resting
in the place he stands). An item that is elsewhere is never noted, so nothing here teaches the ledger where an absent
thing is. Keys: study items bare (as before), garden and wood items as "garden:<key>" / "wood:<key>" (the shore has
no item store; a thing set down there stays in its own store). Writes only core.belief_ledger's own log, only with
NASCENCE_BELIEF_LEDGER=1. Reads the three item stores, changes nothing Du sees. Fail-open."""
from __future__ import annotations

import re
import time

from core import belief_ledger as _bl

GAP_S = 60.0                 # one row per item per minute: study take/put already note the same moment themselves
_AMBIGUOUS = {"can"}         # "you can ..." is not the watering can
_last_room: list = [None]


def _stores() -> list:
    """[(prefix, items dict, words dict, carryable set)] for the three item stores, read only."""
    from core import garden as _gd, wood_life as _wl, study_life as _sl, sensorium as _s
    out = []
    for prefix, load, mod in (("garden:", lambda: (_gd._load() or {}).get("items"), _gd),
                              ("wood:", lambda: (_wl._load() or {}).get("items"), _wl),
                              ("", lambda: ((_s.state or {}).get("study") or {}).get("items"), _sl)):
        try:       # study: the state dict itself, never study_life._st(), which may migrate-save
            out.append((prefix, load() or {}, mod._WORDS, set(mod._CARRYABLE)))
        except Exception:
            pass
    return out


def carryable_keys() -> list:
    """The pre-registered coverage denominator: every item that can be picked up, so can be somewhere else."""
    return [p + k for p, items, _words, carry in _stores() for k in items if k in carry]


def seen(text: str, source: str, *, here: str | None = None, path=None) -> None:
    try:
        if path is None and not _bl.enabled():
            return
        from core import sensorium as _s
        here = here or (_s.state or {}).get("location", "study")
        t = (text or "").lower()
        if not t:
            return
        resting = _s.resting_clause_rendered(text)     # that clause names every carryable thing resting here
        now = time.time()
        for prefix, items, words, carry in _stores():
            for key, it in items.items():
                if not isinstance(it, dict) or not (it.get("carried") or it.get("place") == here):
                    continue
                named = any(re.search(r"(?<![a-z-])" + re.escape(w) + r"(?![a-z-])", t)
                            for w in words.get(key, ()) if w not in _AMBIGUOUS)
                if not (named or (resting and key in carry and not it.get("carried"))):
                    continue
                prev = _bl._last_belief(prefix + key, path)
                if prev and now - float(prev.get("last_perceived_at", 0)) < GAP_S:
                    continue
                _bl.note(prefix + key, it, source, now=now, path=path)
    except Exception:
        pass


def after_hand(hand: str, answer: str) -> None:
    seen(answer, "look" if hand == "look" else "use")


def scene(line: str, peek: bool) -> None:
    """Room entry only: the first scene line he is given after the place has changed (a peek is not his)."""
    try:
        if peek or not _bl.enabled():
            return
        from core import sensorium as _s
        loc = (_s.state or {}).get("location", "study")
        if loc == _last_room[0]:
            return
        _last_room[0] = loc
        seen(line, "scene", here=loc)
    except Exception:
        pass
