"""J-4901 (F-5581): subtractive world-state gates for flavour lines. Removes lines whose own wording claims a state the world is not in
(the lamp's light while the lamp is unlit). Adds no text and no hint. Flag NASCENCE_WORLD_STATE_GATE, default OFF, read at call
time; fail-open everywhere (any error returns the input unchanged)."""
from __future__ import annotations

import os
import re

_LAMP_LIGHT = re.compile(
    r"lamplight|lamp's circle|\bthe lamp (?:finds|holds)\b|picks up the lamp|(?:gives back|doubles) the lamp|holding one lamp"
    r"|\blit lamp\b|heat stands over the lamp", re.I)


def enabled() -> bool:
    return os.environ.get("NASCENCE_WORLD_STATE_GATE", "0").strip().lower() in ("1", "true", "on", "yes")


def claims_lamp_light(line: str) -> bool:
    return bool(_LAMP_LIGHT.search(line or ""))


def lamp_is_lit() -> bool:
    from core import sensorium as _s
    return bool((_s.state.get("study") or {}).get("lamp_lit"))


def gate_lines(lines: list) -> list:
    """Drop lines that claim lamp light while the lamp is unlit. Same list back when the flag is off or on any error."""
    try:
        if not enabled() or not lines or lamp_is_lit():
            return lines
        return [l for l in lines if not (isinstance(l, str) and claims_lamp_light(l))]
    except Exception:
        return lines


# J-5000 (F-5581 glass-with-wood-weathering): the plain look reads wood vocabulary for every class
# (observation.generate_observation is called without object_class on that path). Under the flag a non-wood
# object's look drops the wood-only fields (bark, grain) and says "its colour", not "the wood". Subtractive.
_WOOD_ONLY_LOOK = ("bark_presence", "grain_visibility")
_WOOD_CLASSES = frozenset({"driftwood", "deadfall_wood", "tree"})


def look_fields_for_class(object_class: str, fields: list) -> list:
    """Same list back when the flag is off, the class is wood or unknown, or on any error."""
    try:
        if not enabled() or not object_class or object_class in _WOOD_CLASSES:
            return fields
        return [f for f in fields if f not in _WOOD_ONLY_LOOK]
    except Exception:
        return fields


def look_prefix_for_class(object_class: str, field: str, prefix: str) -> str:
    try:
        if enabled() and field == "colour" and object_class and object_class not in _WOOD_CLASSES:
            return "its colour {v}"
        return prefix
    except Exception:
        return prefix
