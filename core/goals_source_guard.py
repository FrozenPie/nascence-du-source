"""J-4429 / F-5131: keep the Goals register from ending a whole kind because its source file failed to read.

core/goals.py reads frontier.light.json through _read_json, which returns {} on any read or parse error. At the
2026-11-20 09:36 tick that ended all 25 questions as gone (they were reborn 10 minutes later). This helper checks
the source itself: if it is unreadable, or has no open list, while the previous register held questions of that
kind, the previous records are carried forward for the tick and a source_unreadable row is logged instead.
Fail-open: any error in this helper returns the inputs unchanged.
"""
from __future__ import annotations

import json
from pathlib import Path


def question_source_ok(path: Path) -> tuple[bool, str]:
    """True when frontier.light.json parses to a dict with an 'open' list (an empty list is a real answer)."""
    try:
        d = json.loads(Path(path).read_text(encoding="utf-8"))
    except FileNotFoundError:
        return False, "missing"
    except Exception as exc:
        return False, f"unparseable: {type(exc).__name__}"
    if not isinstance(d, dict) or not isinstance(d.get("open"), list):
        return False, "no open list"
    return True, ""


def attempt_carry_questions(prev_goals: dict, cur: list, light_path: Path, now: float) -> tuple[list, list]:
    """Returns (cur, log_rows). When the question source is unreadable and the prior register held questions,
    those prior question records are appended to cur unchanged and one source_unreadable row is returned."""
    try:
        prev_q = [g for g in prev_goals.values() if isinstance(g, dict) and g.get("kind") == "question"]
        if not prev_q:
            return cur, []
        ok, why = question_source_ok(light_path)
        if ok:
            return cur, []
        have = {g["id"] for g in cur}
        carried = [dict(g) for g in prev_q if g.get("id") not in have]
        return list(cur) + carried, [{"ts": now, "event": "source_unreadable", "kind": "question",
                                      "source": Path(light_path).name, "why": why, "carried": len(carried)}]
    except Exception:
        return cur, []
