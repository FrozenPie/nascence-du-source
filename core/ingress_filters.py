"""Ingress filters (J-5003, F-5713 items 1, 2, 5). ADMISSION ONLY: each function decides whether a piece of text is
let in; none of them shortens, rewrites or deletes anything, and nothing stored is touched.

Each filter has its own flag, default OFF (read at call time, so a restart picks up the environment):
  NASCENCE_INGRESS_DEDUP_POINTS        thread-point ledger: skip a point that repeats an existing one
  NASCENCE_INGRESS_INTENTION_NOT_Q     frontier: a first-person intention is not an open question
  NASCENCE_INGRESS_TOUCH_NO_TAILS      follow-line "It touches" list: skip rows carrying persisted tail markers
"""
from __future__ import annotations

import os
import re

JACCARD_MIN = 0.75
_TAIL_MARKERS = ("\nTensions:", "\nScene:", "\nDissonance:", "\nReflection:", "\nPerception:", "\nEmotion:")
_INTENTION_OPENERS = ("i want to", "i will", "i'll", "i would like to", "i plan to", "i am going to", "i'm going to")


def _on(name: str) -> bool:
    return os.environ.get(name, "").strip().lower() in ("1", "true", "on", "yes")


def _words(text: str) -> set:
    return set(re.findall(r"[a-z0-9']+", (text or "").lower()))


def is_duplicate_point(existing, text: str) -> bool:
    """True when text equals (normalised) or has word-set Jaccard >= JACCARD_MIN with any entry of existing."""
    try:
        norm = " ".join((text or "").lower().split())
        tw = _words(text)
        for e in existing or []:
            en = " ".join((e or "").lower().split())
            if en == norm:
                return True
            ew = _words(e)
            if tw and ew and len(tw & ew) / len(tw | ew) >= JACCARD_MIN:
                return True
    except Exception:
        return False
    return False


def admit_thread_point(existing, text: str) -> bool:
    """Flag-gated: False means do not append this point to the train ledger (it repeats one already there)."""
    if not _on("NASCENCE_INGRESS_DEDUP_POINTS"):
        return True
    return not is_duplicate_point(existing, text)


def is_intention_statement(text: str) -> bool:
    t = " ".join((text or "").lower().split())
    return any(t.startswith(p + " ") or t == p for p in _INTENTION_OPENERS)


def admit_as_question(text: str, source: str) -> bool:
    """Flag-gated: False when an intention-source text is a first-person statement, not a question."""
    if source != "intention" or not _on("NASCENCE_INGRESS_INTENTION_NOT_Q"):
        return True
    return not is_intention_statement(text)


def has_persisted_tail(text: str) -> bool:
    return any(m in (text or "") for m in _TAIL_MARKERS)


def admit_touch(text: str) -> bool:
    """Flag-gated: False for a stored row that still carries a persisted derived-tail marker."""
    if not _on("NASCENCE_INGRESS_TOUCH_NO_TAILS"):
        return True
    return not has_persisted_tail(text)
