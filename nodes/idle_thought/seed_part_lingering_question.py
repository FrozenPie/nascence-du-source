"""The idle seed's "A question lingering in you" line, minus questions the cycle has already thought through (J-5018).

Lives here, not in _think (D-0878 freeze rule). `_think` calls `seed_part_lingering_question(state)` once and uses the
question it returns for the seed line, the Scholar lookup and the memory ask. The ignition caller calls `mark_cycled(q)`
after the cycle it fired on `q` has finished. Until the next Curiosity run replaces background_curiosities the idle seed
then shows the next question that has not been cycled, and nothing when all have.

Flag NASCENCE_LINGER_SKIP_CYCLED (default OFF): off returns background_curiosities[0] exactly as before. Process-memory
marks only (a restart forgets them; a fresh Curiosity run writes new questions anyway). Own try/except, fail-open to the
old behaviour.
"""
from __future__ import annotations

import logging
import os
import threading

logger = logging.getLogger("nascence.idle_thought.lingering_question")

_MAX_MARKS = 64
_cycled: list[str] = []
_lock = threading.Lock()


def enabled() -> bool:
    return os.environ.get("NASCENCE_LINGER_SKIP_CYCLED", "0").strip().lower() in ("1", "true", "yes", "on")


def _norm(q) -> str:
    return " ".join((q if isinstance(q, str) else str(q)).lower().split())


def mark_cycled(question) -> None:
    """Record that a cycle on `question` has finished. Always records (cheap); the flag only gates reading."""
    try:
        n = _norm(question)
        if not n:
            return
        with _lock:
            if n in _cycled:
                _cycled.remove(n)
            _cycled.append(n)
            del _cycled[:-_MAX_MARKS]
    except Exception as exc:
        logger.debug("[monologue] mark_cycled failed (non-fatal): %s", exc)


def seed_part_lingering_question(state) -> str:
    """The question the lingering line should show now, or "" when there is none. Never raises."""
    try:
        qs = getattr(state, "background_curiosities", None) or []
        if not qs:
            return ""
        first = qs[0] if isinstance(qs[0], str) else str(qs[0])
        if not enabled():
            return first
        with _lock:
            done = set(_cycled)
        for q in qs:
            s = q if isinstance(q, str) else str(q)
            if _norm(s) and _norm(s) not in done:
                return s
        return ""
    except Exception as exc:
        logger.debug("[monologue] lingering question failed (non-fatal): %s", exc)
        try:
            q0 = state.background_curiosities[0]
            return q0 if isinstance(q0, str) else str(q0)
        except Exception:
            return ""
