"""J-3748 step (b) (finding F-6756): the decomposed critic's shadow-alongside on INTERNAL cycles.

DEFAULT OFF (core.schema.CRITIC_INTERNAL_SHADOW_ALONGSIDE) and to stay off: before any flip it needs a larger labelled
sample with the governing labelling fixed in advance, plus the framing-off arm. Observe-only: one judge call on one in
SAMPLE_EVERY eligible internal cycles, logged to data/logs/critic_shadow_alongside.jsonl with its input_type.
"""
from __future__ import annotations

import asyncio
import logging

logger = logging.getLogger("nascence.critic_internal_shadow")

SAMPLE_EVERY = 5
_eligible = 0


def attempt_internal_critic_shadow(orch, input_type: str):
    """Start the shadow task for a sampled internal cycle the legacy critic judged. Returns the task or None.
    Never raises into the cycle."""
    global _eligible
    try:
        from core import schema as _schema
        if not getattr(_schema, "CRITIC_INTERNAL_SHADOW_ALONGSIDE", False) or input_type == "human":
            return None
        state = orch.state
        reflection, critic = getattr(state, "reflection", None), getattr(state, "critic", None)
        draft = (reflection and reflection.draft) or ""
        if not draft or not critic:
            return None
        _eligible += 1
        if (_eligible - 1) % SAMPLE_EVERY:
            return None
        from core import decomposed_critic as _dc
        task = asyncio.create_task(_dc.shadow_alongside(draft, state.raw_input, legacy_approved=bool(critic.approved),
                                                        cycle_id=state.cycle_id, input_type=input_type))
        orch._track_task(task)
        return task
    except Exception as exc:
        logger.debug("[critic_internal_shadow] skipped (non-fatal): %s", exc)
        return None
