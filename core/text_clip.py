"""One place for "shorten this text for a prompt without cutting it mid-thought".

Founder ruling 2026-11-23 (after reading the J-4875 curiosity pack): Du was being shown half-sentences ("I am asking how
internal conflicts within a bee colony affect their") because prompt builders hard-sliced text with `text[:70]`. Each
fix so far was local (pursuits._trunc_words, moment._clip_words, curiosity._trim_words, letters.clip_at_sentence,
follow_line._clip_boundary ...), so the next prompt builder reinvented the slice. This module is the shared helper a
new prompt builder should call instead of slicing.

`clip_sentence(text, limit)` (moved here unchanged from core/letters.py, J-3059 / F-3770; letters keeps the name):
  - text within `limit` is returned unchanged;
  - otherwise it is cut at the last SENTENCE boundary inside the limit, else the last word boundary, else hard-cut
    (unspaced CJK run), and an ellipsis marks that something was dropped;
  - the result, ellipsis included, never exceeds `limit`.

Pure, no I/O, no imports beyond `re`.
"""
from __future__ import annotations

import re

_SENT_END = re.compile(r"[.!?…。！？]+[\"'”’)\]]*")
_CLIP_MIN_FRAC = 0.4         # a sentence boundary earlier than this fraction of the cap would drop most of
                             # the text; fall back to the last word boundary instead


def _clip_bounded(text: str, limit: int) -> str:
    """Cut `text` to at most `limit` chars at the last sentence boundary, else word boundary, with an ellipsis
    when something was dropped. See the module docstring."""
    text = text or ""
    if limit <= 1 or len(text) <= limit:
        return text if len(text) <= limit else text[:max(limit, 0)]
    room = limit - 1                          # leave one char for the ellipsis
    cut = -1
    for m in _SENT_END.finditer(text[:room]):
        e = m.end()
        if e >= len(text) or text[e].isspace():   # a real boundary: followed by whitespace, not "3.5"
            cut = e
    if cut >= room * _CLIP_MIN_FRAC:
        return text[:cut].rstrip() + "…"
    # word boundary: last whitespace inside the room (or the char just past it being whitespace)
    ws = max((i for i, ch in enumerate(text[:room + 1]) if ch.isspace()), default=-1)
    if ws >= room * _CLIP_MIN_FRAC:
        return text[:ws].rstrip() + "…"
    return text[:room].rstrip() + "…"


def clip_sentence(text: str, limit: int) -> str:
    """RETIRED 2026-11-24 (J-4961, founder ruling): text a model reads is never cut, so this returns the text WHOLE and `limit`
    is ignored. Kept only so old imports (lab scripts) keep working; do not add new calls. Text no model reads that needs a
    bound uses `clip_field`; a prompt that is too big is a design question for the founder, never a cut."""
    return text or ""


def clip_field(text: str, limit: int) -> str:
    """Cut `text` to at most `limit` chars for a field NO MODEL READS: a log row, an id, a hash or dedupe key, a UI label, a
    database column. Same behaviour as `clip_sentence` had before 2026-11-24 (sentence, else word boundary, ellipsis).
    Founder ruling 2026-11-24 (J-4961, F-5630): text that reaches a model is NEVER cut; if a prompt is over budget the
    the prompt is brought to the founder as a design question or the lane is sized up; it is never cut. Use this only where nothing model-read follows."""
    return _clip_bounded(text, limit)
