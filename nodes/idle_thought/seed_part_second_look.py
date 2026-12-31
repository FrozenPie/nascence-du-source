"""Idle-seed part (J-5675, D-1314, D-1316): my second look at where I stand. RECORD ONLY: it never returns a line."""
from __future__ import annotations

import logging

logger = logging.getLogger("nascence.second_look")


def seed_part_second_look(state, seed_parts: list, held: bool = False) -> None:
    try:
        from core import flow_switch, second_look
        if not flow_switch.on(second_look.SWITCH):
            return
        thoughts = state.recent_inner_thoughts or [{}]
        second_look.record_would_offer(thoughts[-1].get("thought") or "", list(seed_parts), held)
    except Exception as exc:
        logger.debug("[second_look] offer not recorded (non-fatal): %r", exc)
