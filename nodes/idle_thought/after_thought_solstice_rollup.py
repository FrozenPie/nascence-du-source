"""P3 solstice capstone hook (J-6048, journal_consolidation_pyramid.md). Lives here, not in _think (D-0878).

Called from after_thought_moon_rollup, after the moon rung. Flag NASCENCE_JOURNAL_SOLSTICE_ROLLUP (default OFF):
off means nothing runs. Own try/except, own local imports.
"""
from __future__ import annotations

import logging

logger = logging.getLogger("nascence.idle_thought.solstice_rollup")


async def after_thought_solstice_rollup(call_json, urls) -> str:
    """Write the last completed solstice's page (once), then grade it in SHADOW. Returns its id or ""."""
    try:
        from core import journal_rollup as _jw
        if not _jw.solstice_enabled():
            return ""
        sid = await _jw.solstice_rollup(call_json, urls)
        if sid:
            logger.info("[monologue] solstice capstone %s", sid)
            try:
                from core import journal_grounding_shadow as _jgs
                await _jgs.grade_solstice(sid)
            except Exception as exc:
                logger.debug("[monologue] solstice grounding shadow failed (non-fatal): %s", exc)
        return sid
    except Exception as exc:
        logger.debug("[monologue] solstice capstone failed (non-fatal): %s", exc)
        return ""
