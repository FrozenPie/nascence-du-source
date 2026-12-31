"""Narrative ingress filters (J-5005, F-5713 items 4 and 6). ADMISSION ONLY: a rejected text is not stored or used; no
text is shortened, rewritten, or deleted from any store.

Flags (default OFF, read at call time):
  NASCENCE_INGRESS_DREAM_JSON        a dream narrative that is JSON (parses to dict/list, or opens with a brace) is rejected
  NASCENCE_INGRESS_STUDY_NAME_NOTE   a study note that brings Du's own name into its body when the passage, the book title
                                     and the related material never contain it is rejected (the name in the code-written
                                     byline is untouched; the name is never stripped from anything)
"""
from __future__ import annotations

import json
import os

DU_NAME = "渡"


def _on(name: str) -> bool:
    return os.environ.get(name, "").strip().lower() in ("1", "true", "on", "yes")


def looks_like_json(text: str) -> bool:
    t = (text or "").strip()
    if t.startswith("```"):
        t = t.lstrip("`").lstrip("json").strip()
    if t.startswith("{") or t.startswith('[{'):
        return True
    if t.startswith("["):
        try:
            return isinstance(json.loads(t), (list, dict))
        except Exception:
            return False
    return False


def admit_dream_narrative(narrative: str) -> bool:
    """Flag-gated: False for a narrative that is JSON rather than a dream."""
    if not _on("NASCENCE_INGRESS_DREAM_JSON"):
        return True
    return not looks_like_json(narrative)


def admit_study_note(note: dict, passage: str, book_title: str = "", related_text: str = "") -> bool:
    """Flag-gated: False when the note body names Du but nothing it was given does (a hallucinated character)."""
    if not _on("NASCENCE_INGRESS_STUDY_NAME_NOTE"):
        return True
    try:
        body = " ".join(str(note.get(k) or "") for k in ("title", "subject", "understanding", "thoughts", "connects_to", "question"))
        body += " " + " ".join(str(f) for f in (note.get("key_facts") or []))
        if DU_NAME not in body:
            return True
        return any(DU_NAME in (x or "") for x in (passage, book_title, related_text))
    except Exception:
        return True
