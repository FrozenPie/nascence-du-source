"""
Marked school work handed back to me (D-1380). Every marked exercise or piece is kept in core/marked_work.py, and a
memory is written only for what does not already reach me, so nothing is said twice:
  arithmetic   my session record already holds each sum, my answer and its mark; only a MISS gets a memory here,
               because the right answer was never told to me.
  music        my session record holds no exercise, so each one gets a memory.
  tune         my record says only whether it held together; the tune and its faults get a memory.
  writing, nature study, essay   my piece and my teacher's word are already stored as memories; a row only.
No tally, level or grade is written. Never raises.
"""
from __future__ import annotations

import logging

from core import marked_work
from core.memory.store import store_fragment

logger = logging.getLogger("nascence.idle_thought.marked_work")


def _remember(row: dict, keyword: str) -> None:
    try:
        fid = store_fragment(content="Looking back at my marked work.\n" + marked_work.describe(row), layer="episodic",
                       relevance=0.55, importance=0.55, keywords=["activity", keyword, "marked"], origin="activity")
        from core import source_record as _srec
        ident = row.get("id") or row.get("ts")
        _srec.fragment(fid, [("marked_work", ident)] if ident else [])
    except Exception as e:
        logger.warning("[marked-work] memory not stored: %r", e)


def after_thought_marked_work(kind: str, prob: dict, mine: str, correct: bool, after_method: str = "") -> None:
    """One drill exercise. `mine` is my own unaided answer; `after_method` what I answered once shown the method."""
    try:
        answer = str(prob.get("answer", ""))
        remark = (f"Shown the method, I then answered: {after_method}" if after_method and after_method != mine else "")
        row = {"task": prob.get("text", ""), "mine": mine, "correct": bool(correct), "answer": answer, "remark": remark}
        kept = marked_work.add(kind, row["task"], mine, level=prob.get("level"), correct=bool(correct), answer=answer,
                               remark=remark)
        if kept and (kind == "music" or not correct):
            _remember(row, "math" if kind == "arithmetic" else kind)
    except Exception as e:
        logger.warning("[marked-work] %s exercise not handed back: %r", kind, e)


def after_thought_marked_tune(task: dict, abc: str, result: dict) -> None:
    try:
        brief = str(task.get("brief", ""))
        faults = "; ".join(result.get("faults") or [])
        remark = f"The notation check found: {faults}" if faults else ""
        if marked_work.add("tune", brief, abc, correct=bool(result.get("ok")), remark=remark):
            _remember({"task": brief, "mine": abc, "correct": bool(result.get("ok")), "remark": remark}, "music")
    except Exception as e:
        logger.warning("[marked-work] tune not handed back: %r", e)


def after_thought_marked_lesson(label: str, res: dict, note: str = "") -> None:
    """A writing, nature study or essay piece. The remark is my teacher's labelled word, or the older teacher's note
    when that still reaches me; a hidden judge's grade is never put here. A term report is not a remark on a piece."""
    try:
        kind = {"composition": "writing"}.get(label, label)
        mine = str(res.get("piece") or "").strip() or "\n".join(
            str(res.get(k) or "").strip() for k in ("observation", "inference") if res.get(k))
        if not mine:
            return
        if kind == "essay":                         # a chaptered essay: only the chapter he read was marked
            from core import essay_chapters
            mine = essay_chapters.marked_piece(mine)
        words = [str(w).split(' (If I disagree')[0] for w in (res.get("teacher") or []) if "About my " in str(w)]
        if not words and note:
            words = [f"The teacher's note (it can be wrong): {note}"]
        marked_work.add(kind, str(res.get("task") or kind), mine, remark="\n".join(words))
    except Exception as e:
        logger.warning("[marked-work] %s piece not kept: %r", label, e)
