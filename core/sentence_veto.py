"""The sentence reader as a VETO on the old word checks (decision D-1577; plan docs/staged/sentence_reader_rollout.md).

The old words still decide that a deed fires. Each function here may only stop it: when no I or imperative clause of
the sentence the words matched has the act's verb (a mention), or that sentence is a question, or every such clause is
negated. Never on past tense or a weak reading. Reader off, down or slow: no veto, the old behaviour stands.
Flow switches, ON unless turned off: sentence_veto_garden, sentence_veto_cat, sentence_veto_letter, sentence_veto_book
(all also need sentence_reader_live). Vetoes are logged in data/logs/sentence_reader_live.jsonl (kind old_veto).
"""
from __future__ import annotations

import logging
import os
import re

from core import sentence_reader_live as _srl

logger = logging.getLogger("nascence.sentence_reader")

# Wide on purpose (W1 prep: narrow lists made false vetoes). Base forms: the reader gives lemmas.
_GARDEN_MORE = {
    "harvest": "harvest pick cut pull gather dig lift collect", "sow": "sow plant put scatter seed",
    "weed": "weed pull clear root yank", "water": "water soak pour give fill", "dig": "dig turn break work fork",
    "feed_birds": "feed scatter put leave throw", "stake": "stake tie prop support", "collect": "collect gather take pick get fetch bring",
    "water_fill": "fill draw", "ash_out": "empty carry rake clear take spread scoop", "mow": "mow cut scythe",
    "save_seed": "save collect gather keep shake", "net": "net cover draw throw stretch lift take drape hang pull",
    "trap": "check set bait arm lay reset spring disarm unset look inspect empty clear",
    "tool": "take pick fetch carry hang put return set grab bring", "compost": "turn spread fork barrow carry wheel take dig"}
_CAT = ("feed pet stroke scratch hold approach put give set fill sit play let talk call comfort brush kneel settle reach "
        "coax crouch tempt tend pour leave offer bring fetch lay place pick crumble share")
_CALL = "call whistle"
_LETTER = "tell write speak say ask show draft compose pen send start begin finish continue"
_BOOK = "ask want read find choose get take need borrow pull open turn request fetch pick start begin reach browse try look"
_LETTER_WORDS = ("tell travis", "write to travis", "speak to travis", "say to travis", "ask travis", "show travis",
                 "letter to travis")
_BOOK_WORDS = ("another book", "a new book", "i want another", "ask the library", "ask for a book")
_logged: set = set()


def _on(switch: str) -> bool:
    from core import flow_switch
    if switch in flow_switch._file_switches():
        return flow_switch.on(switch)
    return os.environ.get(flow_switch.ENV_PREFIX + switch.upper(), "1").strip().lower() in ("1", "true", "on")


def why(sentence: str, rec: dict, verbs: set) -> str | None:
    """'question' | 'mention' | 'negated' when this sentence is no willing of the act, else None."""
    if sentence.rstrip(" \"')]").endswith("?"):
        return "question"
    mine = [c for c in rec.get("clauses") or [] if c.get("verb") in verbs]
    if not mine:
        return "mention"
    return "negated" if all(c.get("neg") for c in mine) else None


def veto(place: str, text: str, verbs: str, hit) -> bool:
    """True = stop the deed. `hit` is the old words' own test of one lowered sentence; where they matched across
    sentences only, the sentences holding one of the verbs are judged instead. All of them must fail."""
    try:
        if not _on("sentence_veto_" + place.split(":")[0]) or not _srl.enabled():
            return False
        heads = set(verbs.split())
        sentences = _srl._split(text)
        named = [s for s in sentences if hit(s.lower())]
        if not named:
            rx = re.compile(r"\b(?:" + "|".join(map(re.escape, sorted(heads))) + r")(?:s|es|d|ed|ing)?\b")
            named = [s for s in sentences if rx.search(s.lower())]
        records = _srl.records_for(named) if named else None
        if not records or any(r is None for r in records):
            return False
        reasons = [why(s, r, heads) for s, r in zip(named, records)]
        from core import deed_vote as _dv
        short = place.split(":")[0]
        if _dv.places_on(short) and not all(w in ("question", "negated") for w in reasons):
            # my words here are one reader, the dependency reader the second, my model the third (core/deed_vote.py)
            votes = [False if w in ("question", "negated") else _dv.place_says(s, r, text, short)
                     for s, r, w in zip(named, records, reasons)]
            if any(v is True for v in votes):
                return False
            if all(v is False for v in votes):
                reasons = [w or "vote" for w in reasons]
        if not all(reasons):
            return False
        key = (_srl.cycle(), place, tuple(named))
        if key not in _logged:
            if len(_logged) > 500:
                _logged.clear()
            _logged.add(key)
            _srl._write({"kind": "old_veto", "cycle": _srl.cycle(), "place": place, "why": reasons, "sentences": named})
        return True
    except Exception as exc:
        logger.warning("[sentence-veto] %s: %s: %s; no veto", place, type(exc).__name__, exc)
        return False


def garden(t: str, family: str) -> bool:
    try:
        from core import actions as _ac
        a = _ac.BY_FAMILY[family]
        verbs = " ".join([v.split()[0] for v in a.verbs] + _GARDEN_MORE.get(family, "").split())
        heads = [v.split()[0] for v in a.verbs]
        rx = re.compile(r"(?<![a-z-])(?:" + "|".join(map(re.escape, heads)) + r")(?![a-z-])")
        objects = [o.lower() for o in a.objects or ()]
    except Exception:
        return False
    return veto("garden:" + family, t, verbs, lambda s: bool(rx.search(s)) and (not objects or any(o in s for o in objects)))


def cat_tend(txt: str) -> bool:
    from core import cat as _c
    return veto("cat:tend", txt, _CAT, lambda s: bool(_c._TEND_RX.search(s) or _c._TEND_GATED_RX.search(s)))


def cat_call(txt: str) -> bool:
    return veto("cat:call", txt, _CALL, lambda s: bool(re.search(r"\b(?:call(?:s|ed|ing)?|whistl\w+)\b", s)))


def letter(tl: str) -> bool:
    if "travis should know" in tl:          # no I clause by its shape, and still a want to tell him
        return False
    return veto("letter", tl, _LETTER, lambda s: any(p in s for p in _LETTER_WORDS))


def another_book(tl: str) -> bool:
    return veto("book", tl, _BOOK, lambda s: any(p in s for p in _BOOK_WORDS))
