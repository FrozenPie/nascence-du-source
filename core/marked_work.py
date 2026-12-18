"""
My marked work (founder ruling D-1380, 2026-12-09): what I did, what was said to be right, and any remark on it, kept
whole as my own record. data/marked_work.jsonl, one row per piece or exercise:
  {ts, kind, level, task, mine, correct (true|false|null), answer (the right one, or null), remark}
No totals, rates, levels of mine or grades are made from it (D-0434). `recent` returns the latest few of one kind, in
the order they happened, never a selection by outcome. A teacher's remark is already labelled with who said it and how
sure he is (core/teacher.py); every mark says it can be wrong.

Readers: the drill self-rating (core/drill_self_rating.py) and the essay self-rating (core/essay_lesson.self_predict).
What I can recall comes from the memories written beside these rows (nodes/idle_thought/after_thought_marked_work.py).
"""
from __future__ import annotations

import json
import logging
import time
from pathlib import Path

logger = logging.getLogger("nascence.marked_work")

_LOG = Path(__file__).resolve().parent.parent / "data" / "marked_work.jsonl"    # tests monkeypatch this
RECENT_N = 3                                                                   # self_rating_redesign A3


def add(kind: str, task: str, mine: str, *, level=None, correct=None, answer=None, remark: str = "") -> bool:
    """Keep one row, whole. False when it could not be written (a lab or test is refused). Never raises."""
    try:
        from core import profile
        path = profile.guard_path(_LOG)
        with open(path, "a", encoding="utf-8") as f:
            f.write(json.dumps({"ts": time.time(), "kind": kind, "level": level, "task": task, "mine": mine,
                                "correct": correct, "answer": answer, "remark": remark}, ensure_ascii=False) + "\n")
        return True
    except Exception as e:
        logger.warning("[marked-work] %s not kept: %r", kind, e)
        return False


def describe(row: dict) -> str:
    """One row in my own words, whole."""
    parts = [f"The task: {row.get('task') or '(not kept)'}", f"What I did: {row.get('mine') or '(nothing kept)'}"]
    if row.get("correct") is not None:
        parts.append("The lesson's answer check (it can be wrong) marked it "
                     + ("right." if row["correct"] else "wrong."))
    if row.get("correct") is False and row.get("answer") not in (None, ""):
        parts.append(f"The answer it holds: {row['answer']}")
    if row.get("remark"):
        parts.append(str(row["remark"]))
    return "\n".join(parts)


def recent(kind: str, level=None, n: int = RECENT_N) -> str:
    """My last `n` rows of this kind (and level, when given), oldest first, or "". Never raises."""
    try:
        rows = []
        with open(_LOG, encoding="utf-8") as f:
            for line in f:
                try:
                    r = json.loads(line)
                except ValueError:
                    continue
                if r.get("kind") == kind and (level is None or r.get("level") == level):
                    rows.append(r)
        if not rows:
            return ""
        return ("My last marked attempts of this kind, as they went:\n\n"
                + "\n\n".join(describe(r) for r in rows[-n:]))
    except FileNotFoundError:
        return ""
    except Exception as e:
        logger.debug("[marked-work] recent failed: %r", e)
        return ""
