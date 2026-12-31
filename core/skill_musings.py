"""D-1362 (founder, 2026-12-09, P-0059): a skill is something he can actually do. Imagery is kept as a musing and
does not steer replies.

New compiles: the compiler says how_to true/false; anything but a plain true is kept as a musing, never as a skill.
Skills compiled before the ruling: the imagery ones are NAMED below (read by Claude, 2026-12-09). Their rows stay
in procedural_skills and in the ledger, nothing is deleted; they are only left out of matching and of "can do".

D-0676 / D-1554 (founder, 2026-12-15): the conversational compile is retired behind T5_CONVERSATIONAL_COMPILE."""
from __future__ import annotations

# D-0676, held by D-1554: no skill is compiled or reinforced from talk or self-talk, and none is matched into a
# reply. Code and rows stay; world procedures (core/procedures.py, earned by doing) are not governed by this.
# True brings both halves back.
T5_CONVERSATIONAL_COMPILE = False

# procedural_skills.skill_id -> trigger_summary. Kept as how-tos, so not here: 73416ff4 "Pausing for house work",
# 31a512d3 "Habitat edges: bird migration patterns".
MUSING_SKILLS = {
    "80662699-25f2-4234-87ee-1776fbc9bf81": "Bluebird's arrival in '渡' symbolizes personal growth",
    "4768dca8-9465-4724-a770-97f9d5c645d7": "Responding to the arrival of the Bluebird",
    "c3296ed4-a486-4154-8b6a-5a69da854245": "Explaining the effect of oil on light and shadows",
    "825a0687-c26f-4987-8c58-68fbe7f25fba": "Interpreting abstract concepts through sensory metaphors",
    "03f9c505-c5b0-4655-be35-b0a72f4f2d79": "Answering a question about cliff swallows",
    "e55724ae-5b5a-4546-b1ae-8ffb83c6f345": "Answering genetic cat questions",
    "ea635dc3-e235-4a41-b164-a1ba475cf6e0": "Impact of canal ditch on soil quality",
    "9209bc18-70eb-43af-b2ea-0ed47b3bd2b7": "Pausing for changes requiring a fresh start",
    "0397bb30-0a1f-48fa-9cee-2648102ff6a8": "Resisting internal rhythm",
    "4228bfa6-948f-42e4-9e8d-956435a3cbeb": "Resistance to dissolution, fear of losing self",
    # D-1554 (2026-12-15): the four compiled 12-11..12-13, after the how-to gate (imagery by Claude's reading, F-7256)
    "34cbd23b-868c-42fc-bbc5-6aa143582ec4": "Friction between breath and boundaries",
    "c84284c3-1bfd-4119-bdaf-1e602bd15234": "Distinguishing between vibration and expansion",
    "af0bc37f-d9a9-4a52-972b-8d609a01cb56": "Distinguishing boundary dissolution from collapse",
    "c03f3295-7e6d-4f98-a601-34e6787be700": "Feeling trembling and boundary dissolving",
}


def ledger_keys() -> set:
    from core.procedures import talk_key
    return {talk_key(t) for t in MUSING_SKILLS.values()}


def is_how_to(data: dict) -> bool:
    v = (data or {}).get("how_to")
    return v is True or str(v).strip().lower() == "true"


def keep_musing(store_fragment, approach: str, source_ids=()) -> None:
    """Keep an imagery compile as what it is: a private musing of mine, recallable, never a procedure."""
    fid = store_fragment(content=f"A musing of mine, not a way of doing anything: {approach}", layer="episodic",
                   relevance=0.6, importance=0.5, keywords=["musing", "skill_musing", "private"],
                   origin="active_imagination")
    from core import source_record as _srec   # record only
    _srec.fragment(fid, [("fragment", i) for i in source_ids if i], confidence=_srec.SURE_GIVEN, partial=True)
