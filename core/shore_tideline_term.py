"""Thermal / light standpoint term for at_the_tideline (J-4878, D-0928 A follow-on, F-5552; plan living_world_upgrade).

thermal.field_at and light.field_at are standpoint-blind at the shore: at_the_tideline and on_the_shingle read the
same number. This adds ONE small additive term each, only from standpoint "at_the_tideline" on the shore:
  thermal  a little cooler: damp air off the swash (more when the water is up the stones, less with the flats bared)
  light    a little brighter by day: sky glare off wet sand and the swash (most with the flats bared and shining)
Pure functions of (standpoint, tide clock, sky): no state, no store, no write (the world-store write fence is not
engaged), zero LLM (nothing to register). The tide comes from the ONE tide clock (world_clock.tide). The terms are
numbers inside the existing fields; nothing is named to Du (D-0434, world answers, never leads, no hint).
Flag: TIDELINE_FIELD_TERM, default OFF, restart-gated. Flag off = both fields exactly as they were. Fail-open: any
error returns 0.0.
"""
from __future__ import annotations

TIDELINE_FIELD_TERM = False        # restart-gated; False = field_at unchanged

STANDPOINT = "at_the_tideline"
_MAX_COOL = 0.05                   # thermal scale 0..1: at most this much cooler (damp air off the swash)
_MAX_GLINT = 0.04                  # light scale 0..1: at most this much brighter by day (reflection off wet sand)


def _on(place: str, standpoint) -> bool:
    return bool(TIDELINE_FIELD_TERM) and place == "shore" and standpoint == STANDPOINT


def thermal_term(place: str, standpoint, now: float | None = None) -> float:
    """Additive, <= 0: damp cool air off the swash. Strongest when the water is up the stones."""
    try:
        if not _on(place, standpoint):
            return 0.0
        from core import world_clock as _wc
        level = float(_wc.tide(now)["level"])
        return -_MAX_COOL * (0.35 + 0.65 * max(0.0, min(1.0, level)))
    except Exception:
        return 0.0


def light_term(place: str, standpoint, sky: float, now: float | None = None) -> float:
    """Additive, >= 0: reflected sky off wet sand and the swash. Needs a lit sky; strongest with the flats bared."""
    try:
        if not _on(place, standpoint) or sky <= 0.0:
            return 0.0
        from core import world_clock as _wc
        level = float(_wc.tide(now)["level"])
        wet_sand = 1.0 - max(0.0, min(1.0, level))        # bared, shining flats at low water
        return _MAX_GLINT * max(0.0, min(1.0, sky)) * (0.4 + 0.6 * wet_sand)
    except Exception:
        return 0.0
