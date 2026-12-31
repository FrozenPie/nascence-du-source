"""Boilerplate ingress filter for reading fragments (J-5004, F-5713 item 3). ADMISSION ONLY: decides whether a sitting
piece is stored as a memory fragment or used in the ambient pool; it never shortens text and deletes nothing stored.

Flag NASCENCE_INGRESS_READING_BOILERPLATE (default OFF; read at call time). Off: every function admits.
"""
from __future__ import annotations

import logging
import os
import re

logger = logging.getLogger("nascence.ingress")

_MARKERS = re.compile(
    r"project gutenberg|gutenberg-tm|gutenberg literary archive|distributed proofreaders|\betext\b|\be-text\b|"
    r"\*\*\*\s*(?:start|end) of (?:the|this) project|proofread(?:ing)? (?:by|team)|proofreading team|"
    r"transcriber'?s note|terms of (?:this )?(?:license|licence)|full project gutenberg|"
    r"redistribut\w+ .{0,60}(?:copyright|licen[cs]e)|public domain.{0,40}(?:united states|copyright)",
    re.I)


def enabled() -> bool:
    return os.environ.get("NASCENCE_INGRESS_READING_BOILERPLATE", "").strip().lower() in ("1", "true", "on", "yes")


_PREFIX = re.compile(r"^\[From '[^\n]*?'\]\s?")


def _body(text: str) -> str:
    """The stored '[From 'Title'] ' prefix is not the passage: a book TITLE may say 'Project Gutenberg'."""
    return _PREFIX.sub("", text or "", count=1)


def boilerplate_reason(text: str) -> str:
    """'' if text reads as book prose (or cannot be judged); else a short reason: 'gutenberg' (header/footer/licence/
    etext/proofreading line) or a core.reading.front_matter_reason label (contents lists, headings...). Pure, fail-open."""
    try:
        t = _body(text)
        if _MARKERS.search(t):
            return "gutenberg"
        from core.reading import front_matter_reason
        return front_matter_reason(t)
    except Exception:
        return ""


def admit_reading_piece(text: str) -> bool:
    """Flag-gated: False = read it (bookmark advances) but do not store it as a fragment."""
    if not enabled():
        return True
    # D-1717, J-6677: a looked-up page (core/web_research.store_finding) is not a book sitting piece (F-7960).
    if (text or "").lstrip().startswith("[Looked up:"):
        return True
    reason = boilerplate_reason(text)
    if reason:   # J-6045: the only trace of a drop, so D-1255's "drops a real row" can be checked. Log only.
        logger.info("[ingress] reading piece not admitted (%s), %d chars: %r", reason, len(text or ""), text or "")
    return not reason


def first_admitted(rows, key: str = "content"):
    """The first row whose text is admitted (flag off: simply the first row); None if none. Rows are read, never changed."""
    for r in rows or []:
        try:
            if admit_reading_piece(r[key] or ""):
                return r
        except Exception:
            return r
    return None
