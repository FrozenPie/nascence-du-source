"""Idle-seed part (J-5812): something Travis said that cut against who I say I am, back for me to weigh."""
from __future__ import annotations


def seed_part_travis_said(seed_parts: list, hold_quiet: bool = False) -> str | None:
    try:
        if hold_quiet:
            return None
        from core.challenge_return import offer
        return offer(list(seed_parts))
    except Exception:
        return None
