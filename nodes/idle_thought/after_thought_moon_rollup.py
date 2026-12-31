"""P2 moon roll-up hook (J-4246, journal_consolidation_pyramid.md). Lives here, not in _think (D-0878 freeze rule).

Called by one line right after the week roll-up block. Flag NASCENCE_JOURNAL_MOON_ROLLUP (default OFF): off means
nothing runs. Own try/except, own local imports.

Also runs the next rung up, the solstice capstone (J-6048, its own flag), after the moon rung.
"""
from __future__ import annotations

import logging

logger = logging.getLogger("nascence.idle_thought.moon_rollup")


async def after_thought_moon_rollup(call_json, urls) -> list:
    """The calendar rungs above the week: the moon, then the solstice. Returns the moon streams rolled."""
    rolled = await _moon_rung(call_json, urls)
    from nodes.idle_thought.after_thought_solstice_rollup import after_thought_solstice_rollup
    await after_thought_solstice_rollup(call_json, urls)
    return rolled


async def _moon_rung(call_json, urls) -> list:
    """Roll the last completed moon (once per stream), then grade it in SHADOW. Returns streams rolled."""
    try:
        from core import journal_rollup as _jw
        if not _jw.moon_enabled():
            return []
        mid, rolled = await _jw.moon_rollup(call_json, urls)
        if rolled:
            logger.info("[monologue] moon roll-up %s: %s", mid, ", ".join(rolled))
            try:
                from core import journal_grounding_shadow as _jgs
                await _jgs.observe_moon_rolled(mid, rolled)
            except Exception as exc:
                logger.debug("[monologue] moon grounding shadow failed (non-fatal): %s", exc)
        return rolled
    except Exception as exc:
        logger.debug("[monologue] moon roll-up failed (non-fatal): %s", exc)
        return []
