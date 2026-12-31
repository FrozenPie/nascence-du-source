"""Attention schema on cycles with no recall pass (J-6033, from F-6998).

`_compute_attention` sits inside the recall-pass loop of `Orchestrator._run_cycle_impl`, so a task-mode cycle
(`max_rebind` 0) never computes it: no attention line for the Executive, Reflection or the buffer, urgency does not
reach bandwidth, and fixation history skips the cycle. With switch `attention_on_skip` on, it is computed once on
those cycles, with the urgency shadow hook beside it. Cycles with one or more passes are not touched.

Switch OFF by default (it adds a line to prompts on task cycles); the flip is Travis's.
"""
from __future__ import annotations

import logging

logger = logging.getLogger("nascence.attention_no_pass")

SWITCH = "attention_on_skip"


def attempt_attention_without_pass(orch, max_passes: int) -> bool:
    """True when the schema was computed here. Never raises."""
    try:
        if max_passes > 0:
            return False
        from core import flow_switch
        if not flow_switch.on(SWITCH):
            return False
        orch._compute_attention()
    except Exception as exc:
        logger.debug("[attention] no-pass compute failed (non-fatal): %s", exc)
        return False
    try:
        from core import urgency_shadow
        urgency_shadow.observe_attention(orch.state)
    except Exception:
        pass
    return True
