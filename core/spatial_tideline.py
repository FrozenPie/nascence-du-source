"""The tideline's own scene clause (J-4693, D-0928 option A, plan living_world_upgrade).

J-4586 / F-5379 found that standing at_the_tideline vs on_the_shingle changed the rendered scene line in
only ~50% of times (and only when the tide was in), so the standpoint move gave Du almost no new world to
take up. This adds ONE clause, said only from at_the_tideline on the shore, about what the water's edge
itself holds, at every tide state: the wet line and swash (in), the falling-back line (going out), the
bared ribbed flats (out). Deterministic geometry + the one tide clock; zero LLM (world text, not a prompt,
so nothing to register). No band names, numbers or gauge words (D-0434). Pools are strictly synonymous
(same truth conditions), like spatial._PHRASES. Fail-open: any error returns None (the line is unchanged).
"""
from __future__ import annotations

import random

SPATIAL_TIDELINE_CLAUSE = True     # restart-gated; flag off = the line is exactly what it was

_POOLS = {
    "full": ["the swash slides up the stones almost to your feet, the wet line dark and close",
             "the swash runs up almost to your feet, the stones dark and wet around you"],
    "coming in": ["the swash is climbing the stones toward you, the wet line darkening as it comes",
                  "each swash reaches a little further up the stones toward you, the wet line darkening"],
    "going out": ["the swash is falling back down the stones, leaving them dark and wet behind it",
                  "each swash draws back down the stones, the stones it leaves dark and wet"],
    "out": ["the wet sand lies bared below you, firm and ribbed, the swash a long way down",
            "the flats lie bared below you, ribbed and shining, the swash a long way down"],
}


def scene_clause_tideline(room: str, sp_name: str | None, tide_word: str | None) -> str | None:
    """The tideline clause for this standpoint and tide word ('out'/'going out'/'coming in'/'full'),
    or None for any other room/standpoint, flag off, or unknown tide word."""
    if not SPATIAL_TIDELINE_CLAUSE or room != "shore" or sp_name != "at_the_tideline":
        return None
    try:
        return random.choice(_POOLS[tide_word])
    except Exception:
        return None
