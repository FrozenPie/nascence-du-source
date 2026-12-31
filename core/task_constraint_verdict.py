"""J-6576 (F-7826, plan error_pathway): LOG-ONLY second verdict beside the Task-Constraint Effector.

core.task_constraints.check marks an arithmetic constraint met when the expected number appears anywhere in the
reply, and a met-at-first check wrote nothing, so "met, but the reply ends on another number" could not be counted.
One row per arithmetic constraint the effector checked, about the reply that stands (the retry's when there was one):
cycle id, expression, expected, the old verdicts, the last number the reply states and the strict verdict. No reply
or input text is kept (input_chars only, to spot a constraint read out of a long paste).

FIREWALL: data/task_constraint_verdict_log.jsonl is for offline counting. No cognitive path reads it, nothing here
changes a verdict, a retry or a word Du sees. Kill switch NASCENCE_TASK_VERDICT_LOG=0.

The strict rule is the one of scripts/model_eval._final_number (J-6520); D-1648 keeps the live checker unchanged.
scripts/_test_J-6576_task_constraint_verdict.py holds the two to the same answers.
"""
from __future__ import annotations

import logging
import os
import re
import time
from pathlib import Path

from core import task_constraints as _tc

logger = logging.getLogger(__name__)

ON = os.environ.get("NASCENCE_TASK_VERDICT_LOG", "1") != "0"
_LOG = Path(__file__).resolve().parent.parent / "data" / "task_constraint_verdict_log.jsonl"
_DIGITS = re.compile(r"\d+(?:,\d{3})*(?:\.\d+)?")


def last_number(text: str, want: float) -> float | None:
    """The last number the reply states, or None. Digits always count; number words from ten up, plus the word
    forms of `want` itself (below ten they are ordinary prose: 'one breath', 'two hands')."""
    low = (text or "").lower()
    words = {form: float(n) for n in range(10, 1000) for form in _tc._int_words(n)}
    if float(want) == int(want) and 0 <= int(want) < 10:
        words.update({form: float(want) for form in _tc._int_words(int(want))})
    rx = r"(?<![\w-])(" + "|".join(re.escape(w) for w in sorted(words, key=len, reverse=True)) + r")(?![\w-])"
    found = [(m.start(), float(m.group(0).replace(",", ""))) for m in _DIGITS.finditer(low)]
    found += [(m.start(), words[m.group(1)]) for m in re.finditer(rx, low)]
    return max(found)[1] if found else None


def attempt_strict_verdict(cycle_id: str, constraint: dict, verdict: dict, output: str, raw_input: str) -> None:
    """Append the row for one arithmetic constraint. Never raises; returns nothing to the caller."""
    try:
        if not ON or constraint.get("kind") != "arithmetic":
            return
        want = float(constraint["expected"])
        got = last_number(output, want)
        row = {"ts": time.time(), "cycle_id": cycle_id or "", "expression": constraint.get("expression", ""),
               "expected": want, "met_first": bool(verdict.get("satisfied_first")),
               "met_final": bool(verdict.get("satisfied_final")), "retried": bool(verdict.get("retried")),
               "last_number": got, "strict_ok": got is not None and abs(got - want) < 1e-9,
               "input_chars": len(raw_input or "")}
        from core import profile, shadow_log
        shadow_log.append(profile.guard_path(_LOG), row)
    except Exception as exc:
        logger.debug("[constraint] strict verdict row skipped (non-fatal): %s", exc)
