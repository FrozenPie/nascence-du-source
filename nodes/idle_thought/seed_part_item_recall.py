"""A thing I handled and do not have to hand: where I last left it, from my own deed (J-6267, D-1567 A).

Fires when my last thought names an item I do not have to hand, or a deed on it just failed (the pail not in my hands).
Reads core/item_recall.py only. Each line says it is from my own deed or from how I remember the room, gives a coarse age,
and says I may be wrong. Empty for an item I carry or one lying where I stand. Switch: env NASCENCE_ITEM_RECALL (off).
"""
from __future__ import annotations

import logging

logger = logging.getLogger("nascence.item_recall")


def seed_part_item_recall(state, hold_quiet: bool = False) -> str | None:
    try:
        from core import item_recall as _ir
        if not _ir.enabled():
            return None
        from core import sensorium as _s
        thoughts = getattr(state, "recent_inner_thoughts", None) or []
        prev = str(thoughts[-1].get("thought", "")) if thoughts else ""
        lines = _ir.recall_lines(prev, _ir.collect_items(), (_s.state or {}).get("location", "study"))
        return " ".join(lines) if lines else None
    except Exception as exc:
        logger.debug("item recall seed failed (non-fatal): %s", exc)
    return None
