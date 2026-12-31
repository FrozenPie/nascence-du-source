"""J-4126 (from J-2815 / F-4918, plan emotion_rethink): keep the pre-affect prior honest.

Flag NASCENCE_EMOTION_PRIOR_CLEAN (default OFF, read at call time; takes effect when set before start):
  - no invented feeling word: a charged-memory candidate with no recorded primary emotion
    carries primary "" instead of "fear" / (joy if valence>0 else fear), and the note then
    names no feeling at all (not even the "unease"/"warmth" stand-in);
  - the cue has storage markup ('[gist · episodic]', '[Active imagination]') removed.
The cue is never shortened here (no-cut rule); only markup is removed. The Emotion prompt is unchanged.
"""
import os
import re

_TAG_IMAGINATION = re.compile(r"\[Active imagination\]")
_TAG_DOT = re.compile(r"\[[^\]\n]{1,60}\s·\s[^\]\n]{1,60}\]")


def enabled() -> bool:
    return os.environ.get("NASCENCE_EMOTION_PRIOR_CLEAN", "0").strip().lower() in ("1", "true", "on", "yes")


def clean_cue(text: str) -> str:
    """Strip the storage tags '[a · b]' and '[Active imagination]'; collapse whitespace. Never cuts content.
    Source labels ('[Travis said to me]', '[From ...]', '[My study note: ...]') stay: they say whose words
    these are. A cue that is nothing but storage tags is returned as it was."""
    t = _TAG_IMAGINATION.sub(" ", text or "")
    t = _TAG_DOT.sub(" ", t)
    return re.sub(r"\s+", " ", t).strip() or (text or "")
