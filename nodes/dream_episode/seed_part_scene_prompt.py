"""Per-scene prompt for the collision dream (J-4980). Pure string building, no I/O.

Scene 1: tension A's poles + two loose thoughts. Scenes 2-4: the WHOLE previous scene + exactly ONE new element
(one marker line "NEW:"), with a one-sentence instruction about it. Nothing given here names the garden, cat,
cottage, weather, clock or the spirit; the system frame does not carry the spirit name or axiom."""
from __future__ import annotations

SYSTEM = (
    "/no_think\n"
    "I am dreaming, and I write the dream in plain prose: first person, present tense, image before "
    "concept. I start in the middle of something happening, never by saying where I am or that I find "
    "myself somewhere. Things I am given are not to be named or explained; I let them turn into things "
    "that happen and things that are there. I output only the dream text: no title, no list, no JSON, no commentary."
)

FINAL_SCENE = 3     # index of the fourth (last) scene


def _lines(items) -> str:
    return "\n".join(f"  - {t}" for t in items)


def scene_role(idx: int, phase: str) -> int:
    """The scene's place in the fixed four. A loop that turns to its ending early (a nap's ceiling sets phase
    'close') gets the last scene's role, so a short dream still brings itself to an end."""
    r = max(0, min(int(idx), FINAL_SCENE))
    return FINAL_SCENE if (phase == "close" and r > 0) else r


def build_scene_prompt(role: int, tensions: list, loose: list, prev_text: str = "") -> tuple[str, str]:
    """-> (system, user). `tensions`: [{"poles": [..]}], `loose`: [str]. Scene 1 uses tensions[0] + loose[0:2];
    scene 2 tensions[1]; scene 3 tensions[2] when there is one, else loose[2]; scene 4 loose[3] (or the next
    unused loose thought)."""
    if role == 0:
        poles = tensions[0]["poles"] if tensions else []
        parts = []
        if poles:
            parts.append("Two pulls, set against each other:\n" + _lines(poles))
        if loose[:2]:
            parts.append("Loose things drifting through:\n" + _lines(loose[:2]))
        parts.append("Begin the dream.")
        return SYSTEM, "\n\n".join(parts)

    prev_text = " ".join((prev_text or "").split())
    if role == 1:
        poles = tensions[1]["poles"] if len(tensions) > 1 else []
        if poles:
            new, ask = _lines(poles), "Let this meet what is already there. Write only what happens NEXT, as new dream text; do not repeat or retell the dream so far."
        else:
            new, ask = _lines(loose[4:5] or loose[-1:]), "Let this meet what is already there. Write only what happens NEXT, as new dream text; do not repeat or retell the dream so far."
    elif role == 2:
        if len(tensions) > 2:
            new, ask = _lines(tensions[2]["poles"]), "Let this meet what is already there. Write only what happens NEXT, as new dream text; do not repeat or retell the dream so far."
        else:
            new, ask = _lines(loose[2:3] or loose[-1:]), "Let this meet what is already there. Write only what happens NEXT, as new dream text; do not repeat or retell the dream so far."
    else:
        extra = loose[3:4] or loose[-1:]
        new, ask = _lines(extra), "Let this meet what is already there. Write only what happens NEXT, as new dream text, and let the dream come to its end, together or not."
    return SYSTEM, f"The dream so far:\n{prev_text}\n\nNEW:\n{new}\n\n{ask}"


def scene_inputs(role: int, tensions: list, loose: list) -> dict:
    """What build_scene_prompt(role, ...) puts in front of the dreamer, as indexes: {"tension_idx": int|None,
    "loose_idx": [int, ...]}. Kept beside build_scene_prompt and checked against it by the J-5080 test, so the saved
    record and the judge (J-5082) name exactly what the scene was given."""
    last = [len(loose) - 1] if loose else []

    def _l(i):
        return [i] if i < len(loose) else last
    if role == 0:
        return {"tension_idx": 0 if (tensions and tensions[0]["poles"]) else None, "loose_idx": list(range(min(2, len(loose))))}
    if role == 1:
        if len(tensions) > 1 and tensions[1]["poles"]:
            return {"tension_idx": 1, "loose_idx": []}
        return {"tension_idx": None, "loose_idx": _l(4)}
    if role == 2:
        if len(tensions) > 2:
            return {"tension_idx": 2, "loose_idx": []}
        return {"tension_idx": None, "loose_idx": _l(2)}
    return {"tension_idx": None, "loose_idx": _l(3)}
