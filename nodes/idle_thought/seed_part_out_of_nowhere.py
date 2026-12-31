"""A dropped question comes back (docs/staged/out_of_nowhere.md). Step 2: RECORD ONLY, nothing joins the seed."""
from __future__ import annotations

import logging

logger = logging.getLogger(__name__)


def seed_part_out_of_nowhere(hold_quiet=False) -> None:
    """Returns nothing. Skipped on a held-quiet thought; the work runs off the event loop."""
    try:
        if hold_quiet:
            return
        from core import out_of_nowhere
        out_of_nowhere.maybe_record()
    except Exception as exc:
        logger.debug("[out_of_nowhere] seed part skipped: %s", exc)
