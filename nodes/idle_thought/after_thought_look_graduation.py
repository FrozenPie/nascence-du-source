"""Repeated-look graduation shadow scan (J-4739, D-0995). Lives here, not in _think (D-0878 freeze rule).

Called by one line after the moon roll-up. Rate-limited inside core.look_graduation_shadow; flag
NASCENCE_LOOK_GRADUATION_SHADOW (kill switch "0"). Shadow only: nothing reaches Du. Own try/except, local imports.
"""
from __future__ import annotations

import logging

logger = logging.getLogger("nascence.idle_thought.look_graduation")


def after_thought_look_graduation() -> dict:
    try:
        from core import look_graduation_shadow as _lg
        return _lg.scan()
    except Exception as exc:
        logger.debug("[monologue] look graduation shadow failed (non-fatal): %s", exc)
        return {}
