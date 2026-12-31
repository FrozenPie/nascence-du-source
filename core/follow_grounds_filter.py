"""Follow line grounds filter, SHADOW stage (J-5539; D-1095, J-5132 Q1/Q2).

A study note is never proof, and his other own writing is a third class that would be shown apart and labelled.
This module only COUNTS what that filter would take out of the grounds the follow line is handed: it changes no
episode, no order and no prompt. One row per follow-line ask goes to follow_grounds_shadow.jsonl, beside the
evidence log. Counts and fragment ids only, no memory text.

Not computed: which other passages would take the freed shortlist places. The flip would filter inside
evidence_recall._candidates, so that they back-fill.
"""

import json
import logging
from collections import Counter
from pathlib import Path

logger = logging.getLogger(__name__)

LOG_NAME = "follow_grounds_shadow.jsonl"
# his own writing other than study notes (journal_week also holds the world's weekly record, which is not his)
OWN_WRITING_ORIGINS = ("understanding", "essay", "journal")


def ground_class(episode: dict) -> str:
    """'study_note' (never grounds), 'own_writing' (third class) or 'ground'."""
    origin = episode.get("origin") or ""
    if origin == "study":
        return "study_note"
    if origin in OWN_WRITING_ORIGINS:
        return "own_writing"
    if origin == "journal_week" and str(episode.get("content") or "").lstrip().startswith("[my week"):
        return "own_writing"
    return "ground"


def shadow(episodes: list, source: str, train_id: str | None, ts: float, log_dir) -> dict | None:
    """Log what the filter would have done to this follow-line ask. Never raises, never alters `episodes`."""
    if source != "follow_line":
        return None
    try:
        classed = [(ground_class(e), e) for e in episodes]
        n = Counter(c for c, _ in classed)
        row = {"ts": round(ts, 1), "train_id": train_id, "n_returned": len(episodes),
               "n_study_note": n["study_note"], "n_own_writing": n["own_writing"], "n_ground": n["ground"],
               "would_be_ungrounded": bool(episodes) and not n["ground"],
               "excluded": [{"fragment_id": e.get("fragment_id"), "origin": e.get("origin"), "class": c}
                            for c, e in classed if c != "ground"]}
        with open(Path(log_dir) / LOG_NAME, "a", encoding="utf-8") as f:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
        return row
    except Exception as exc:
        logger.debug("[follow_grounds] shadow count failed (non-fatal): %s", exc)
        return None
