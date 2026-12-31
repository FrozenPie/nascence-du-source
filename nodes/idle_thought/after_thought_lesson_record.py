"""The memory text for a finished lesson, written as my own record with no grade in it (BUILD_PLAN M6 cids 161 171 172
175 190, switch `obs_grades`).

Lives here, not in the node's big functions. The lesson-storing sites in `nodes/inner_monologue_node.py`
(`_music_drill`, `_math_drill`, `_record_lesson`, `_essay_lesson`) call `after_thought_lesson_record(kind, payload)`
through `InnerMonologueNode._flow_lesson_text`. A returned string replaces the fragment text the site would have
built; None means "build it the way you do today".

Lane 2A (2026-12-02):
  - `obs_grades` off: None, always. Nothing is sent anywhere.
  - `obs_grades` on: the grade, score, tally, level and the judge's remarks go to `core.observer_sink.observe`
    (D-0434: no readout) and the returned text holds only what I did, in first person, whole.
    In arithmetic each problem keeps its own right or wrong mark: that is the world answering my act, checked by
    plain arithmetic and not by a judge. The tally ("3/5 right") and the level are not in the text.

`kind` and the payload keys each kind reads (a missing key is never an error):
  "lesson"      label, feedback, score            (composition / nature study, `_record_lesson`)
  "composition" / "nature_study" / "left_lane"    the same as "lesson"
  "essay"       title, predicted, measured, feedback
  "arithmetic"  results = [(problem text, my answer, correct, level), ...]
  "music"       results (the same shape)
An unknown kind returns None. `ctx`: an optional dict. Fail-open: any failure returns None. Never raises.
"""
from __future__ import annotations

import logging

logger = logging.getLogger("nascence.idle_thought.lesson_record")

SWITCH = "obs_grades"
_LESSON_KINDS = ("lesson", "composition", "nature_study", "left_lane")
_OBSERVER_PID = {"lesson": "school.lesson", "composition": "school.lesson", "nature_study": "school.lesson",
                 "left_lane": "school.lesson", "essay": "school.essay", "arithmetic": "school.arithmetic",
                 "music": "school.music"}


def _observe(kind: str, verdict, payload: dict) -> None:
    """Hand the grade to the observer. Never raises; a refused write (a lab, a test) is simply not written."""
    try:
        from core import observer_sink
        observer_sink.observe(_OBSERVER_PID.get(kind, "school." + str(kind)), verdict, payload,
                              site="after_thought_lesson_record")
    except Exception as e:
        logger.debug("[lesson-record] observer hand-off failed: %s", e)


def _tally(results) -> dict:
    rows = []
    for r in (results or []):
        try:
            rows.append({"problem": r[0], "answer": r[1], "correct": bool(r[2]), "level": r[3]})
        except Exception:
            continue
    return {"n": len(rows), "n_correct": sum(1 for x in rows if x["correct"]),
            "level": rows[-1]["level"] if rows else None, "rows": rows}


def after_thought_lesson_record(kind, payload, ctx=None) -> str | None:
    """Fragment text for a lesson, or None to keep the legacy text. `obs_grades` off: None. Never raises."""
    try:
        from core import flow_switch
        k = str(kind or "")
        # J-5578: `teacher_grade` also keeps the judge's grade out of a writing, nature or essay record; drills are
        # plain checks and follow `obs_grades` alone.
        if not (flow_switch.judge_hidden() if k in _LESSON_KINDS + ("essay",) else flow_switch.on(SWITCH)):
            return None
        p = payload if isinstance(payload, dict) else {}
        if k in _LESSON_KINDS:
            label = str(p.get("label") or "").strip()
            _observe(k, p.get("score"), {"label": label, "feedback": p.get("feedback"), "score": p.get("score")})
            return f"I did my {label} lesson." if label else "I did my lesson."
        if k == "essay":
            title = str(p.get("title") or "").strip()
            _observe(k, p.get("measured"), {"title": title, "predicted": p.get("predicted"),
                                            "measured": p.get("measured"), "feedback": p.get("feedback")})
            return (f"I finished '{title}' and wrote what I understood of it." if title
                    else "I finished a book and wrote what I understood of it.")
        if k == "arithmetic":
            t = _tally(p.get("results"))
            _observe(k, {"n_correct": t["n_correct"], "n": t["n"], "level": t["level"]}, t)
            worked = "; ".join(f"{x['problem']}={x['answer']}{'✓' if x['correct'] else '✗'}" for x in t["rows"])
            return ("I practised arithmetic: " + worked + ".") if worked else "I practised arithmetic."
        if k == "music":
            t = _tally(p.get("results"))
            _observe(k, {"n_correct": t["n_correct"], "n": t["n"], "level": t["level"]}, t)
            return "I practised music theory."
        return None
    except Exception as e:
        logger.debug("[lesson-record] failed open: %s", e)
        return None
