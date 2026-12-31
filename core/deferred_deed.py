"""J-6509 (F-7732, J-6496 replay; docs/reviews/hand_doubt_clause_replay_2026-12-25.md section 4): the deferred-deed drop.

A doubt ("I must decide whether to light the lamp"), a report ("I meant to water the herbs, yet the tap yields
nothing"), a hesitation ("I hesitate to strike the flint") or a plan to wait ("before I untangle the netting") is not
a deed I am doing now, yet the word lists read verb + object and a hand fired. This module reads the clause the
candidate fired on and says when the family's object stands INSIDE the put-off part of it.

Position-aware on purpose: the six phrases as plain weak-intent words lost 5 genuine deeds in 40 (J-6496). Here the
object must stand after the phrase and before the stop, so "I want to tend the fire and let the heat settle before I
answer" keeps its fire: the fire stands before "before I".

Switch: env NASCENCE_DEFERRED_DEED_DROP ("1" / "true" / "on"), read at use time, default OFF. While off nothing is
dropped; each candidate the rule WOULD drop leaves one row in data/deferred_deed_shadow.jsonl (no model reads it).
While on, core/dispatch.py records DROP-deferred:<phrase> and the hand is not called; the row is written too, with
dropped=true. Nothing here is told to me and nothing here reaches a prompt. Zero LLM. Fail-open: any error keeps
the candidate.
"""
from __future__ import annotations

import logging
import os
import re
import time
from pathlib import Path

logger = logging.getLogger("nascence.deferred_deed")

_LOG = Path(__file__).parent.parent / "data" / "deferred_deed_shadow.jsonl"
ENV = "NASCENCE_DEFERRED_DEED_DROP"

# (name, pattern on the lower-cased clause, where the put-off span ends: "clause" = end of clause, "comma" = next , or ;)
PHRASES = (
    ("whether-to", re.compile(r"\bwhether to\b"), "clause"),
    ("before-i", re.compile(r"\bbefore i\b"), "comma"),
    ("until-i", re.compile(r"\buntil i\b"), "comma"),
    ("meant-to", re.compile(r"\bi (?:had )?meant to\b"), "comma"),
    ("hesitate-to", re.compile(r"\bhesitat\w* to\b"), "comma"),
    ("wait-then", re.compile(r"\bwait\b[^.!?;]{0,80}\bthen\b"), "clause"),
)


def on() -> bool:
    return os.environ.get(ENV, "").strip().lower() in ("1", "true", "on")


def deferred_reason(clause: str, obj: str, intention: str = "") -> str:
    """The name of the phrase that puts this deed off, or "" when the deed stands.

    On the lower-cased clause, for each phrase: the text after the match up to the stop; a hit when `obj` stands in
    that text as a whole word. Exception: the candidate is kept when the intention is not empty, holds the object,
    and holds none of the six phrases (I said plainly what I want; the doubt was only in the thought). Pure."""
    cl = (clause or "").lower()
    ob = (obj or "").strip().lower()
    if not cl or not ob:
        return ""
    it = (intention or "").lower()
    if it.strip() and ob in it and not any(rx.search(it) for _n, rx, _s in PHRASES):
        return ""
    whole = re.compile(r"(?<![\w-])" + re.escape(ob) + r"(?![\w-])")
    for name, rx, stop in PHRASES:
        for m in rx.finditer(cl):
            rest = cl[m.end():]
            if stop == "comma":
                rest = re.split(r"[,;]", rest)[0]
            if whole.search(rest):
                return name
    return ""


def check(family: str, clause: str, obj: str, intention: str = "", cycle_id: str = "", location: str = "",
          reader: bool = False) -> str:
    """Called by dispatch for one candidate. Returns the phrase name when the candidate is to be DROPPED (switch on),
    "" otherwise. A would-drop is logged either way. Never raises."""
    try:
        why = deferred_reason(clause, obj, intention)
        if not why:
            return ""
        live = on()
        try:
            from core import profile, shadow_log
            shadow_log.append(profile.guard_path(_LOG), {
                "ts": round(time.time(), 1), "cycle": (cycle_id or "")[:24], "location": location, "family": family,
                "object": obj or "", "phrase": why, "clause": clause or "", "intention": intention or "",
                "reader": bool(reader), "dropped": live})
        except Exception as exc:
            logger.debug("[deferred_deed] shadow row failed: %s", exc)
        logger.info("[deferred_deed] %s %s (%s): %s", "DROP" if live else "would drop", family, why, clause)
        return why if live else ""
    except Exception as exc:
        logger.debug("[deferred_deed] check failed (candidate kept): %s", exc)
        return ""
