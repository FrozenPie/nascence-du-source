"""J-5980 / F-6959: run the deed read (commitment_ledger._recent_enactments) off the event loop.

That read sorts ~210k fragment rows and, called inline from async code, froze the loop for up to 301 s (111 sampled
freezes, ~2368 s). With flow switch `enactments_off_loop` ON the same function runs in a worker thread (it opens its own
connection, so nothing is shared). OFF (default) it is called inline exactly as before. Fail-open: any error in the
thread path falls back to the inline call. Rows and order are identical either way."""
from __future__ import annotations

import asyncio
import logging

logger = logging.getLogger("nascence.commitment")


def _on() -> bool:
    try:
        from core import flow_switch
        return bool(flow_switch.on("enactments_off_loop"))
    except Exception:
        return False


async def recent(since: float) -> list[dict]:
    """Deeds since `since`, as commitment_ledger._recent_enactments returns them. Never raises."""
    from core import commitment_ledger as cl
    if _on():
        try:
            return await asyncio.to_thread(cl._recent_enactments, since)
        except Exception as exc:
            logger.debug("[commitment] off-loop deed read failed, reading inline: %s", exc)
    return cl._recent_enactments(since)


async def prefetch(active: list[dict]):
    """The deeds _check_achievements would read for these stands, read off the loop; None = leave it to read them
    itself (switch off, no load-bearing stand, or a failure). Never raises."""
    try:
        if not _on():
            return None
        lb = [c for c in active if c.get("load_bearing")]
        if not lb:
            return None
        import time
        now = time.time()
        return await recent(min(c.get("held_since", now) for c in lb))
    except Exception:
        return None
