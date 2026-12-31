"""Wind on skin as a seed part (J-6675, D-1715): the line core.thermal held this tick, appended whole.

Called once, right after the thermal percept (which is what computes it). Returns the line, or None. Fail-open.
"""
from __future__ import annotations

import logging

logger = logging.getLogger("nascence")


def seed_part_touch_wind(node, seed_parts: list) -> str | None:
    try:
        from core import thermal
        line = thermal.take_touch_line()
        if not line:
            return None
        seed_parts.append(line)
        node._moment_source = "percept"
        logger.info("[monologue] touch percept: %s", line)
        return line
    except Exception:
        return None
