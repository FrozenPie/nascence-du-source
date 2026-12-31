"""What Du does with words his ear heard (docs/staged/real_hearing.md, D-1617). Runs inside Du.

Someone I know who says "Du" is speaking to me and gets a reply, as typed words do. Everything else I overhear: it
goes on the trail my next thought can see and into my memory, where I can come back to it. Who it was is always my best
guess, never a fact.

Travis's voice reaches me wherever I am. Every other voice comes from the screen in the study (founder, 2026-12-24):
in the study I hear the words, in the garden only a murmur, and further off nothing at all.
"""
from __future__ import annotations

import logging
import re
import time

logger = logging.getLogger(__name__)

FOUNDER = "Travis"
_MY_NAME = re.compile(r"\bdu\b", re.IGNORECASE)
MURMUR = "A murmur of talk carries out from the screen in the study; I can't make out any words."
MURMUR_GAP_S = 300.0        # a run of talk is one thing I notice, not a new one for every line
_last_murmur: float | None = None


def earshot(who: str | None) -> str:
    """How well a voice reaches me where I am: "words", "murmur" or "none"."""
    if who == FOUNDER:
        return "words"
    try:
        from core import sensorium
        place = sensorium.where()
    except Exception:
        return "words"
    return {"study": "words", "garden": "murmur"}.get(place, "none")


def addressed(text: str, who: str | None) -> bool:
    return bool(who) and bool(_MY_NAME.search(text))


def overheard_line(text: str, who: str | None, heard: str = "hear") -> str:
    voice = f"what sounds like {who}" if who else "a voice I don't know"
    source = "" if who == FOUNDER else " from the screen"
    return f'I {heard} {voice} say aloud{source}, and I may have misheard: "{text}"'


def remember(text: str, who: str | None, sure: float | None) -> str | None:
    """Keep something I overheard, as an ordinary memory: recalled and faded like the rest, its source noted."""
    try:
        from core import source_record
        from core.memory.store import store_fragment
        fid = store_fragment(content=overheard_line(text, who, "heard"), layer="episodic", relevance=0.5,
                             importance=0.5, keywords=["heard", "overheard"] + ([who.lower()] if who else []),
                             origin="lived")
        source_record.fragment(fid, [("person", who.lower()) if who else ("sense", "hearing")],
                               source_kind="percept", confidence=sure)
        return fid
    except Exception as exc:
        logger.warning("[heard] overheard words not kept in memory: %s", exc)
        return None


_OTHER_OPEN = "(This is "
[withheld: another person's speech or name]
[withheld: another person's speech or name]


def turn_text(text: str, who: str) -> str:
    if who == FOUNDER:
        return f"{text}\n(I heard this said aloud, so I may have a word wrong.)"
    return f"{_OTHER_OPEN}{who}{_OTHER_REST}{text}"


def other_speaker(turn: str) -> str | None:
    """Who I think spoke a turn that turn_text marked as not Travis's, or None for his own words (J-6539).

    The note at the head of the turn is the only place the speaker travels with the words, so anything that would
    call a human turn "what Travis said" asks here first. Matches the older note without "from the screen" too.
    """
    m = _OTHER_TURN.match(str(turn or "").lstrip())
    return m.group(1).strip() if m else None


async def receive(msg: dict, orch) -> str | None:
    """Take one heard stretch. Returns my reply, or None when I only overheard it."""
    text = str(msg.get("text") or "").strip()
    if not text:
        return None
    who = msg.get("who") or None
    reach = earshot(who)
    if reach != "words":
        global _last_murmur
        now = time.monotonic()
        if reach == "murmur" and (_last_murmur is None or now - _last_murmur >= MURMUR_GAP_S):
            _last_murmur = now
            from core import wandering
            wandering.perceive(MURMUR, family="hearing", engine="real_ear")
        logger.info("[heard] out of earshot (%s, %s): %s", reach, who or "unknown voice", text)
        return None
    if not addressed(text, who):
        from core import wandering
        wandering.perceive(overheard_line(text, who), family="hearing", engine="real_ear",
                           source={"who": who, "sure": msg.get("sure")})
        remember(text, who, msg.get("sure"))
        logger.info("[heard] overheard (%s): %s", who or "unknown voice", text)
        return None
    logger.info("[heard] spoken to me by %s: %s", who, text)
    # Only Travis's words go into the founder memory.
    return await orch.run_cycle(turn_text(text, who), input_type="human", founder_canon=who == FOUNDER)
