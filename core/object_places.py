"""
Nascence -- more places where an object hypothesis can form (J-6212, D-1526)
=============================================================================
Pure text logic, no I/O, no store access. core/object_hypothesis.extract() is run by the live latch on ONE
thing (the last one looked at, inside 30 minutes). Two further places:

  named      any thing he has looked at before and names by its own noun, however long ago; the same
             extract() gate decides.
  explained  a sentence whose subject is the thing and that gives a cause ("The twine looks fresh because
             the rain has washed away the dust"): an explanation with no "maybe" or "i think" in it.

Over several things the object's whole name is too loose an anchor ("the sea's sound" matched the "sound
oak-hooped bucket", a passing bird matched the "bird netting"), so both places anchor on the head noun only.

Replayed and hand read before anything goes live: docs/lab/J-6212_hand_read.json.
"""
from __future__ import annotations

import re

from core import object_hypothesis as oh

# head words that name a shape or an amount, not the thing: the noun before them names it
_GENERIC_HEADS = {"plant", "bush", "length", "strap", "half", "oval", "piece", "thing"}
# never a thing's own noun on their own
_NOT_NOUNS = {"can", "hung", "tied", "sea", "weed", "water", "soil"}
_HEAD_STOP = re.compile(r"\b(?:holding|hung|tied|set|rattling|stuffed)\b")
_BECAUSE_RE = re.compile(r"\b(?:because|due to|caused by|owing to)\b")
_SENT_SPLIT = re.compile(r"(?<=[.!?])\s+")


def thing_nouns(object_class: str, name: str) -> set[str]:
    """The nouns that name this one thing: the last noun of its head phrase, plus its class synonyms."""
    head = oh._NAME_HEAD_CUT.split((name or "").lower(), maxsplit=1)[0]
    head = _HEAD_STOP.split(head, maxsplit=1)[0]
    toks = re.findall(r"[a-z]+", head)
    out = set(oh._CLASS_SYNONYMS.get((object_class or "").lower(), ()))
    while toks:
        last = toks.pop()
        if last.endswith("ies") and len(last) > 4:
            stem = last[:-3] + "y"
        elif last.endswith("s") and not last.endswith("ss") and len(last) > 3:
            stem = last[:-1]
        else:
            stem = last
        if stem in _GENERIC_HEADS:
            continue
        if stem not in _NOT_NOUNS:
            out.add(last)        # the written form ("poppies" also matches the plural as he says it)
            out.add(stem)
        break
    return out


def _noun_re(nouns: set[str]) -> str:
    return r"(?:" + "|".join(map(re.escape, sorted(nouns, key=len, reverse=True))) + r")(?:'s|s)?"


def explained(text: str, object_class: str, name: str) -> tuple[str, float] | None:
    """(his whole sentence, confidence) if a sentence opens on this thing as its subject, gives a cause, and
    says something of the thing's material, kind or condition. A figurative or intention sentence never counts."""
    nouns = thing_nouns(object_class, name)
    if not nouns:
        return None
    noun = _noun_re(nouns)
    subject = re.compile(r"^\W*(?:(?:the|a|an|this|that|my)\s+)?(?:[a-z'-]+\s+){0,2}?" + noun + r"\b(?!-)")
    for sent in _SENT_SPLIT.split(text or ""):
        low = sent.lower().replace("’", "'")
        because = _BECAUSE_RE.search(low)
        if not because or low.rstrip().endswith("?"):
            continue
        sub = subject.search(low[:because.start()])
        if not sub or re.match(r"\W*(?:i|we|you)\b", low):
            continue
        if oh._FIG_RE.search(low) or oh.deontic_frame_start(low) is not None:
            continue
        if not any(not re.fullmatch(noun, m.group(0)) for m in oh._claim_re().finditer(low)):
            continue
        return (sent.strip(), 0.3)     # whole sentence: nothing he said is cut
    return None


def candidates(text: str, things: list[dict]) -> list[dict]:
    """Claims the two places find in `text`. `things`: {object_id, object_class, name, looked_ts} for every
    thing already looked at. Things that share a noun: the one looked at most recently takes the claim.
    Returns {place, object_id, name, claim, confidence, looked_ts}, one per distinct claim and place."""
    low = (text or "").lower()
    out: list[dict] = []
    got: set[tuple[str, str]] = set()
    taken: set[str] = set()      # nouns already given to a more recently looked thing
    for t in sorted(things, key=lambda t: -float(t.get("looked_ts") or 0)):
        nouns = thing_nouns(t["object_class"], t["name"])
        fresh = nouns - taken
        if not fresh or not re.search(r"\b" + _noun_re(fresh) + r"\b", low):
            continue
        taken |= nouns
        for place, fn in (("named", oh.extract), ("explained", explained)):
            res = fn(text, t["object_class"], t["name"])
            if not res:
                continue
            claim_low = res[0].lower()
            # extract() anchors on any name word; over many things only the head noun may
            if place == "named" and not re.search(r"\b" + _noun_re(nouns) + r"\b", claim_low):
                continue
            if (place, claim_low) in got:
                continue
            got.add((place, claim_low))
            out.append({"place": place, "object_id": t["object_id"], "name": t["name"], "claim": res[0],
                        "confidence": res[1], "looked_ts": t.get("looked_ts")})
    return out
