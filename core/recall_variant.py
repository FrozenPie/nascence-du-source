"""J-6799 (F-8112): recall variant for human turns. Flag NASCENCE_RECALL_SIM_SLOTS=1, default OFF.

On stage 0 recall found less than plain search mostly because of how the passage slots are spent. With the flag on,
a human turn (a) ranks the similarity tier slots without the recency multiplier where the router said "recent", and
(b) gets EXTRA_EPISODIC_SLOTS more episodic similarity slots. The 5-newest-episodic step is unchanged. Passages are
whole, so the prompt grows by about that many passages."""
from __future__ import annotations

import os

ENV = "NASCENCE_RECALL_SIM_SLOTS"
EXTRA_EPISODIC_SLOTS = 5


def for_turn(input_type: str | None) -> bool:
    return os.environ.get(ENV) == "1" and input_type == "human"


def plan(active: bool, time_bias: str, tier_slots: dict) -> tuple[str, dict]:
    """(recency bias used for ranking, slots per tier) for one retrieve() call. Inactive = the inputs unchanged."""
    if not active:
        return time_bias, tier_slots
    slots = {**tier_slots, "episodic": tier_slots["episodic"] + EXTRA_EPISODIC_SLOTS}
    return ("all" if time_bias == "recent" else time_bias), slots
