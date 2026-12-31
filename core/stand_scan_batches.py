"""J-5777 / D-1318 (Travis): the commitment scan sees ALL my stands, over several whole calls when one window is too
small. This replaces the relevant-only selection of D-0864. Same packing idea as core/stand_judge_batches.py.

Switch `stand_scan_batches` (core/flow_switch.py), default OFF: the caller makes its one call as before.

On: the held stands are packed as whole lines, in order, into window-sized batches; each batch is one call with the same
system prompt and the same thought. Nothing is cut and no stand is chosen by relevance. While everything fits one window
there is one call with the same text as with the switch off.

Merging: the new stand is taken from the FIRST batch only (one answer per thought, as before: more calls must not mean
more chances to form a stand). Dissolutions are collected from every batch, each only for ids that batch was shown.
A failed first call is a failed scan. A failed later call, or a stand line too big for the window, leaves those stands
unread: they stay held and do not count the scan as survived.
"""
from __future__ import annotations

import logging

logger = logging.getLogger("nascence.commitment")

SWITCH = "stand_scan_batches"
_MARGIN_TOKENS = 200          # chat template and role markers
_CHARS_PER_TOKEN = 3          # the same estimate core.model_client._cap_prompt uses
SCAN_MAX_TOKENS = 900         # J-6349: one scan reply; 400 cut replies mid-JSON (salvage log 12-18). The batch room subtracts it


def _line(c: dict) -> str:
    return f"  [{c['id']}] {c['statement']} (survived {c.get('scans', 0)} scans)"


def _head(text: str) -> str:
    return f"CURRENT THOUGHT:\n{text}\n\nRECENT ACTIVE COMMITMENTS:\n"


def plan_batches(active: list, room: int) -> tuple[list, set]:
    """([[stand, ...], ...], ids of stands whose own line exceeds `room`). Whole lines, in order. With no room at all
    (the thought alone fills the window) everything goes in one whole call, which _cap_prompt then reports."""
    if room <= 0:
        return [list(active)], set()
    batches: list = []
    unfit: set = set()
    cur: list = []
    size = 0
    for c in active:
        n = len(_line(c))
        if n > room:
            unfit.add(c["id"])
            continue
        add = n + (1 if cur else 0)
        if cur and size + add > room:
            batches.append(cur)
            cur, size, add = [], 0, n
        cur.append(c)
        size += add
    if cur:
        batches.append(cur)
    return batches, unfit


async def ask(call_json, base_urls, system: str, text: str, active: list, max_tokens: int = SCAN_MAX_TOKENS) -> tuple:
    """(data | None, unread_ids, number_of_calls). `data` has the shape of one scan reply."""
    from core.model_client import _num_ctx_for
    urls = [base_urls] if isinstance(base_urls, str) else list(base_urls or [])
    ctx = min((_num_ctx_for(u) for u in urls), default=_num_ctx_for(""))
    head = _head(text)
    room = (ctx - max_tokens - _MARGIN_TOKENS) * _CHARS_PER_TOKEN - len(system) - len(head)
    batches, unread = plan_batches(active, room)
    if unread:
        logger.warning("[commitment] PROMPT OVER BUDGET: %d stand line(s) fit no scan window; not sent, not cut",
                       len(unread))
    batches = batches or [[]]
    merged: dict | None = None
    dissolutions: list = []
    calls = 0
    for i, batch in enumerate(batches):
        ids = {c["id"] for c in batch}
        listed = "\n".join(_line(c) for c in batch) or "  (none yet)"
        calls += 1
        try:
            data = await call_json(base_urls, system, head + listed,
                                   max_tokens=max_tokens, temperature=0.0, tier=3)
        except Exception as exc:
            if i == 0:
                raise
            logger.debug("[commitment] scan batch %d failed (its stands unread): %s", i, exc)
            data = None
        if not data:
            if i == 0:
                return None, unread, calls
            unread |= ids
            continue
        if merged is None:
            merged = dict(data)
        dissolutions += [d for d in (data.get("dissolutions") or [])
                         if isinstance(d, dict) and str(d.get("id", "")).strip() in ids]
    merged["dissolutions"] = dissolutions
    return merged, unread, calls
