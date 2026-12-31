"""Deterministic urgency in place of the Salience model call (J-6203; D-0682 as amended by D-1509 (b), travis 12-14).

With switch `salience_retired` on, the Salience node is not asked. Urgency is a rule (internal=low 0.15, human base
0.2, time-pressure words or a human correction=high 0.7, both=pressing 0.9), focus is the Perception entities, the
interrupt follows the same predicate the node used, and the Executive prompt carries no `Salience:` line. The climate
warp, attention bandwidth and somatic tick read `state.salience.urgency` exactly as before.

Switch OFF by default; the flip is Travis's (`python scripts/flow_switch.py on salience_retired`). Off, or on any
failure here, the node runs as it always has.
"""
from __future__ import annotations

import logging

logger = logging.getLogger("nascence.urgency_deterministic")

SWITCH = "salience_retired"
MARK = "deterministic (D-1509)"   # SalienceOutput.reasoning of a rule-made reading; no prompt reads that field


def is_deterministic(salience) -> bool:
    return getattr(salience, "reasoning", None) == MARK


def salience_from_rule(state):
    """The rule-made SalienceOutput for this cycle."""
    from core import urgency_shadow
    from core.schema import SalienceOutput, interrupt_warranted

    input_type = getattr(state, "input_type", "human")
    raw = getattr(state, "raw_input", "") or ""
    correction = None
    if input_type == "human":
        try:
            from core.error_pathway import detect_human_correction
            correction = detect_human_correction(raw)
        except Exception:
            correction = None
    word, _why = urgency_shadow.det_urgency(input_type, raw, correction)
    urgency = urgency_shadow.urgency_number(word)
    perception = getattr(state, "perception", None)
    return SalienceOutput(
        urgency=urgency,
        focus=list(getattr(perception, "entities", None) or []),
        interrupt=interrupt_warranted(urgency),
        reasoning=MARK,
    )


async def attempt_salience(orch):
    """The Salience step of wave 2: the rule when the switch is on, else the node."""
    try:
        from core import flow_switch
        if flow_switch.on(SWITCH):
            state = orch.state
            sal = salience_from_rule(state)
            state.salience = sal
            if sal.interrupt:
                state.interrupt_requested = True
                state.interrupt_urgency = sal.urgency
                state.interrupt_source = "salience"
            return True
    except Exception as exc:
        logger.warning("[urgency] rule failed, asking the Salience node: %s", exc)
    return await orch.nodes["salience"].run(orch.state)
