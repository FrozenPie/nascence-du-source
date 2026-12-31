"""Maths way down, node side (D-1491, J-5982): the second taught re-attempt at rung 2 and the "stayed wrong" flag.

Called once from InnerMonologueNode._math_drill after the first taught re-attempt. Switch NASCENCE_MATH_WAYDOWN, OFF by
default; off returns (None, ans) untouched, no call. The second re-attempt carries the method text plus the computed
first step (core/math_waydown.py, plain Python, never the answer). The result is logged by the caller as before; only
the independent first attempt is scored. Fails open.
"""
from __future__ import annotations

import logging

logger = logging.getLogger("nascence.idle_thought.math_waydown")


async def attempt_math_waydown(node, prob: dict, base: str, schema: str, tokens: int, taught: bool, ans: str):
    """Return (persistent, ans): persistent is True when a miss stayed wrong after the taught re-attempt(s), False when
    the re-attempt landed, None when the way down is off or there was no re-attempt."""
    try:
        from core import math_drill, math_waydown
        if not math_waydown.enabled() or not taught:
            return None, ans
        if math_drill.grade(ans, prob["answer"]):
            return False, ans
        if math_waydown.rung2_due(math_drill._load()):
            data = await node._solve_attempt(
                base + "You tried this twice and it did not come out right. Here is the method: "
                + math_drill.method_hint(prob["level"]) + math_waydown.layer_now(prob)
                + " Now work it once more, carefully, using the method." + schema,
                math_drill.ask(prob, retry=True)[1], require_answer=True, max_tokens=tokens)
            if data:
                ans2 = str(data.get("answer", "")).strip()
                if math_drill.grade(ans2, prob["answer"]):
                    return False, ans2
        return True, ans
    except Exception as e:
        logger.debug("[math-waydown] attempt failed open: %s", e)
        return None, ans
