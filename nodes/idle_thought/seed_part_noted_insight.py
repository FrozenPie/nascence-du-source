"""Idle-seed part (J-5605, D-1293 b): a sentence I once noted, close to something in front of me now."""
from __future__ import annotations


def seed_part_noted_insight(seed_parts: list, hold_quiet: bool = False) -> str | None:
    try:
        if hold_quiet:
            return None
        from core.noted_insights import match
        return match(list(seed_parts), "idle")
    except Exception:
        return None
