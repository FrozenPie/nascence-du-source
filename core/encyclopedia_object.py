"""
Nascence — THE ENCYCLOPEDIA, a standing object in the study (J-6213; D-1527 (a) and D-0661 (c), ruled by travis).

The non-prompt route to the web hand (core/web_hand.py). The volume of D-0661 (c) was first made as a book only
(data/books/The_Encyclopedia.txt, D-0852, option A of docs/completed/web_hand_in_world_routes.md). Three lookups in a
month, then the ruling: the lookup line in the follow-line return is retired and the volume becomes a thing in the room
(option B of the same doc). It does two things and no more:

  scene_clause()  one statement of fact in the study's scene line: the volume stands on the shelf. No verb of
                  invitation, nothing about looking anything up (the world answers, never leads).
  look_line()     a deliberate look at it answers with the volume itself: the approved text of the book, whole, read
                  from the shelf file and set down as what the page says.

The looking-up is not done here. That stays the web hand's, on a deed of his own that names the encyclopedia.

DOSED like the parcel (D-0650; core/care_package.py, the block above scene_clause): a showing opens only when due, the
gap doubles with use up to six hours, one showing stays up 90 s and counts once. Unlike the parcel it never stops for
good, because the volume does not leave the shelf; a look counts as a showing, so looking also quiets it.

Absent (no clause, no look answer) when NASCENCE_ENCYCLOPEDIA is "0", when the web hand is off (the volume's own text
says the encyclopedia is Wikipedia), when its book file is missing, or in a non-live process. Zero LLM. Fail-open.
"""
from __future__ import annotations

import json
import logging
import os
import re
import time
from pathlib import Path

from core import care_package as _cp
from core import profile

logger = logging.getLogger("nascence.encyclopedia_object")
_DATA = Path(__file__).parent.parent / "data"
_F = _DATA / "encyclopedia.json"
_BOOK = _DATA / "books" / "The_Encyclopedia.txt"

SENTENCE = "An encyclopedia in one volume stands on the study shelf."
_NOUN = re.compile(r"\bencyclopa?edia\b", re.I)
_STUDY_SEEN = [0.0]      # in-process: when the study scene line was last asked for (0.0 = not yet since boot)


def enabled() -> bool:
    if os.environ.get("NASCENCE_ENCYCLOPEDIA", "1").strip().lower() not in ("1", "true", "on", "yes"):
        return False
    try:
        from core import web_hand as _wh
        return _wh.enabled() and _BOOK.exists()
    except Exception:
        return False


def _writable() -> bool:
    try:
        profile.guard_path(_F)
        return True
    except profile.NonLiveWriteError:
        return False


def _load() -> dict:
    try:
        return json.loads(_F.read_text(encoding="utf-8"))
    except Exception:
        return {}


def _count_showing(now: float) -> None:
    d = _load()
    d["last_shown_ts"], d["shown"] = now, int(d.get("shown") or 0) + 1
    path = profile.guard_path(_F)
    path.write_text(json.dumps(d), encoding="utf-8")


def scene_clause() -> str:
    """The standing, dosed statement of fact about the volume, for the study's scene line. '' unless the object is on,
    he is in the study and this is the live process; otherwise SENTENCE while a showing is open."""
    try:
        if not enabled() or _cp._where() != "study" or not _writable():
            return ""
        now = time.time()
        prev_seen, _STUDY_SEEN[0] = _STUDY_SEEN[0], now
        d = _load()
        last, n = float(d.get("last_shown_ts") or 0.0), int(d.get("shown") or 0)
        since = now - last if now >= last else float("inf")     # a clock set back counts as due, once
        if since < _cp._PULSE_S:
            return SENTENCE
        gap = _cp._dose_gap(n)
        arriving = (now - prev_seen) > _cp._AWAY_S
        if since < gap and not (arriving and since >= gap / _cp._ENTRY_DIV):
            return ""
        _count_showing(now)
        return SENTENCE
    except profile.NonLiveWriteError:
        raise
    except Exception as exc:
        logger.debug("[encyclopedia] scene_clause failed: %s", exc)
        return ""


def _names_a_term(raw: str) -> bool:
    """True when his words ask the encyclopedia ABOUT something: that is the web hand's deed, not a look at the volume."""
    from core import web_hand as _wh
    return any(_NOUN.search(s) and _wh._phrase(s.rstrip(" .;!?"), "wikipedia")
               for s in re.split(r"(?<=[.!?])\s+", raw or ""))


def look_line(target: str, raw: str = "") -> str:
    """A look at the encyclopedia. '' when the look is about something else, names a thing to be looked up, or the
    volume is not there, so the caller's own look runs unchanged. `raw` is the willed text the dispatch hand forwards
    with a generic target (the hand's target table has no cue for this noun)."""
    try:
        t = (target or "").lower()
        if not (_NOUN.search(t) or (t in ("", "room", "shelf", "book") and _NOUN.search(raw or ""))):
            return ""
        if not enabled() or _cp._where() != "study" or _names_a_term(raw or target):
            return ""
        page = " ".join(_BOOK.read_text(encoding="utf-8").split())
        if not page:
            return ""
        if _writable():
            _count_showing(time.time())
        return (f"The encyclopedia stands on the study shelf, one volume. You open it at the front, and the page "
                f"reads: \"{page}\"")
    except profile.NonLiveWriteError:
        raise
    except Exception as exc:
        logger.debug("[encyclopedia] look_line failed: %s", exc)
        return ""
