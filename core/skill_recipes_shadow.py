"""S1 shadow skill-recipe log (J-4415, plan memory_review_adoption). OBSERVE-ONLY.

After a thought whose hands fired as a graded-ok MULTI-hand sequence (>=2 hands, every answer grading 'ok' under
core.procedures.is_refusal), append the ordered family sequence + preconditions + outcome to
data/skill_recipes_shadow.jsonl. Nothing reads this at runtime: no retrieval, no readout to Du (D-0434), hands stay
human-written. Purpose: measure how often an identical sequence recurs BEFORE building any retrieval (recurrence()).

Flag: NASCENCE_SKILL_RECIPES_SHADOW (default ON, '0' disables). Restart-gated (read at import). Fail-open."""
from __future__ import annotations

import json
import logging
import os
import time
from pathlib import Path

logger = logging.getLogger(__name__)
ENABLED = os.environ.get("NASCENCE_SKILL_RECIPES_SHADOW", "1") != "0"
_LOG = Path(__file__).resolve().parent.parent / "data" / "skill_recipes_shadow.jsonl"
MIN_HANDS = 2


def build_recipe(hands: list, location: str = "", act_kind: str = "", acted=None) -> dict | None:
    """Pure. A recipe row for a graded-ok multi-hand sequence, else None."""
    from core import procedures
    seq = [h for h in (hands or []) if isinstance(h, dict) and h.get("hand")]
    if len(seq) < MIN_HANDS:
        return None
    if any(procedures.is_refusal(h.get("answer") or "") for h in seq):
        return None
    fams = [str(h["hand"]) for h in seq]
    return {"ts": round(time.time(), 1), "sequence": fams, "key": ">".join(fams), "n": len(fams),
            "preconditions": {"location": (location or "")[:24], "act_kind": act_kind or ""},
            "outcome": "ok", "answers": [(h.get("answer") or "")[:60] for h in seq]}


def record(hands: list, location: str = "", act_kind: str = "", acted=None) -> None:
    """Shadow write (fail-open, fenced like the other world-store writes)."""
    if not ENABLED:
        return
    try:
        rec = build_recipe(hands, location, act_kind, acted)
        if rec is None:
            return
        from core import profile
        path = profile.guard_path(_LOG)
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path, "a", encoding="utf-8") as f:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
    except Exception as exc:
        logger.debug("[skill_recipes_shadow] skipped: %s", exc)


def recurrence(rows: list[dict]) -> dict:
    """Pure measure over recipe rows (or backfilled ones): how often an identical sequence recurs."""
    from collections import Counter
    c = Counter(r["key"] for r in rows)
    ck = Counter((r["key"], r.get("preconditions", {}).get("location", "")) for r in rows)
    n = len(rows)
    rep = sum(v for v in c.values() if v > 1)
    return {"recipes": n, "distinct": len(c), "rows_in_repeated_seq": rep,
            "repeat_rate": round(rep / n, 4) if n else 0.0, "top": c.most_common(10),
            "distinct_with_location": len(ck),
            "rows_in_repeated_seq_loc": sum(v for v in ck.values() if v > 1)}
