"""SHADOW ONLY (J-5483, idea I-0074): the Witness's percept with its own body's sounds tagged '(yours)',
logged beside the untagged percept it was really given. Nothing here reaches a model or changes the live
percept; the only reader is a later hand read, and promotion needs its own ruling.

A key is tagged only where the act behind it is his alone (core/soundscape act sites). Two keys whose
timestamp core/companion.py also writes are left untagged and counted as `ambiguous`. Ongoing sounds an
act leaves behind (fire_crackle, kettle_sing, woodpile_settle) are not acts and are not tagged."""
from __future__ import annotations

import json
import time
from pathlib import Path

LOG_NAME = "lane2_self_sound_shadow.jsonl"

SELF_SOUNDS = frozenset({
    "footsteps_shingle", "footsteps_leafmould", "footsteps_floorboards", "footsteps_grass_soil",
    "page_turn", "pen_scratch", "chair_desk_scrape", "log_on_fire", "door_sound", "gate_latch",
    "bed_watering", "herb_cut", "sow_dig", "saw_rasp", "cat_call", "kettle_fill", "kettle_pour",
})
AMBIGUOUS_ACTOR = frozenset({"wood_snap", "wood_haul_clatter"})


def after_percepts_self_sound(percepts: dict, render, log_path) -> None:
    """One row per tick that carries any sound (so the share with a self-sound has a denominator).
    `render` is lane2.percept_lines. Never mutates `percepts`; fail-open."""
    try:
        world = percepts.get("world") or {}
        sounds = [str(s) for s in (world.get("sounds") or [])]
        if not sounds:
            return
        tagged = [f"{s} (yours)" if s in SELF_SOUNDS else s for s in sounds]
        row = {"ts": time.time(), "place": world.get("place"),
               "self": [s for s in sounds if s in SELF_SOUNDS],
               "ambiguous": [s for s in sounds if s in AMBIGUOUS_ACTOR],
               "sounds": sounds, "sounds_tagged": tagged,
               "untagged": render(percepts),
               "tagged": render({**percepts, "world": {**world, "sounds": tagged}})}
        with open(Path(log_path), "a", encoding="utf-8") as f:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
    except Exception:
        pass
