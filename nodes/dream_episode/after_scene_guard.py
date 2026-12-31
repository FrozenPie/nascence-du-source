"""Two text guards for the collision dreamer (J-5922, F-6916). Each sits behind its own flow switch, default OFF, and
fails open: with the switch off, or on any error, the text comes back exactly as it went in.

  dream_echo_guard     : a scene that goes on past its prose into the prompt it was given ('NEW:', 'The dream so far:',
                         a chat token such as <|im_start|>) keeps the prose before the marker. What follows a marker is
                         the prompt read back, never my own dream text, so it is dropped, not shortened. A scene with
                         under 40 characters of prose before the marker is returned empty (the caller drops the scene).
  dream_pole_cut_guard : a pole line that was cut mid-word when it was STORED (subconscious_node._label_from_corrections
                         keeps 120 characters; the tension rest records 160) is not given to the dreamer. The pole is
                         left out, never completed or trimmed: the lost words cannot be recovered.

Names: `cut_echo`, `pole_is_cut`. Both are pure functions of their arguments plus the switch."""
from __future__ import annotations

import logging
import re

logger = logging.getLogger(__name__)

MIN_PROSE = 40            # same floor as the dreamer's own min_chars
STORE_CUT_LENGTHS = (120, 160)   # the two stored-label slice widths (see module docstring)
_ENDS = (".", "!", "?", '"', "\u201d", "\u2019", ")", "'", "\u2026")

# Whole-marker patterns; case-sensitive on purpose ('NEW:' is the prompt's own marker, not a word I write).
_ECHO_RE = re.compile(r"<\|[A-Za-z_]+\|>|\bNEW:|\bThe dream so far:")


def _on(name: str) -> bool:
    try:
        from core import flow_switch
        return bool(flow_switch.on(name))
    except Exception as exc:
        logger.debug("[dream-guard] switch %s unreadable (off): %r", name, exc)
        return False


def cut_echo(text: str) -> str:
    """`text` with everything from the first echoed prompt marker onward removed; '' when too little prose is left."""
    try:
        if not text or not _on("dream_echo_guard"):
            return text
        m = _ECHO_RE.search(text)
        if not m:
            return text
        keep = text[:m.start()].rstrip()
        logger.warning("[dream-guard] scene echoed %r after %d chars of prose; echo dropped", m.group(0), len(keep))
        return keep if len(keep) >= MIN_PROSE else ""
    except Exception as exc:
        logger.debug("[dream-guard] cut_echo failed (open): %r", exc)
        return text


def pole_is_cut(raw) -> bool:
    """True when `raw` (the pole text as stored, before any strip) has the signature of a stored mid-word cut: exactly
    a stored slice width long and not ending on sentence punctuation. Only with the switch on."""
    try:
        if not isinstance(raw, str) or not _on("dream_pole_cut_guard"):
            return False
        for s in (raw, raw.rstrip()):
            if len(s) in STORE_CUT_LENGTHS and not s.endswith(_ENDS):
                return True
        return False
    except Exception:
        return False
