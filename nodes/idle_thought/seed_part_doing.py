"""What I am doing now, and why (founder 12-19; docs/staged/noticing_and_doing.md part 1).

A walk is a timed journey and my thinking runs on through it, but nothing told my thought that I was walking. While a
journey is live this gives one line: where I am going, and the words I set out with, whole. The thought stays free:
it is something I know, not a thing to think about.

The words are noted (note_words) by InnerMonologueNode._route_act before its own move, and by core.dispatch for every thought,
and and taken by core.locomotion.begin_journey when
that thought starts a walk. Switch: flow switch `doing_line`; off = no line and nothing noted.
"""
from __future__ import annotations

import logging
import re
import time

logger = logging.getLogger("nascence.doing")

SWITCH = "doing_line"
_FRESH_S = 120.0          # words noted longer ago than this did not start this walk
_PLACE = {"study": "the study", "garden": "the garden", "shore": "the shore", "wood": "the wood"}
_noted: dict = {"ts": 0.0, "thought": "", "intention": ""}


def _on() -> bool:
    try:
        from core import flow_switch
        return flow_switch.on(SWITCH)
    except Exception:
        return False


def note_words(thought: str, intention: str = "") -> None:
    """core.dispatch: the thought whose deeds are about to run."""
    _noted.update(ts=time.time(), thought=thought or "", intention=intention or "")


def words_for(dest: str) -> str:
    """My sentences of the noted thought that move me and name no other place than `dest`; else my stated intention;
    else the sentences that name `dest`; else ''. My own words only."""
    try:
        if not _on() or time.time() - _noted["ts"] > _FRESH_S:
            return ""
        from core import actions, hands
        verbs = actions.BY_FAMILY["move"].verbs
        said = [s.strip() for s in re.split(r"(?<=[.!?])\s+", f"{_noted['thought']} {_noted['intention']}") if s.strip()]
        from nodes.inner_monologue_node import _move_dest
        here_or_none = ("", dest)
        here_or_none = ("", dest)
        sending = [s for s in said if hands.wants(s, verbs, any_object_ok=True) and _move_dest(s) in here_or_none]
        if sending:
            return " ".join(dict.fromkeys(sending))
        intention = _noted["intention"].strip()
        if intention and _move_dest(intention) in here_or_none:
            return intention
        return " ".join(dict.fromkeys(s for s in said if dest in s.lower() or _move_dest(s) == dest))
    except Exception as exc:
        logger.warning("[doing] %s: %s; no words kept", type(exc).__name__, exc)
        return ""


def seed_part_doing() -> str:
    """The idle seed's one call. '' when I am not on a walk or the switch is off."""
    try:
        if not _on():
            return ""
        from core import locomotion
        journey = locomotion._load().get("journey")
        if not journey or journey.get("dest") not in _PLACE:
            return ""
        line = f"I am on my way to {_PLACE[journey['dest']]}."
        if journey.get("why"):
            line += f" When I set out I thought: \"{journey['why']}\""
        return line
    except Exception as exc:
        logger.warning("[doing] %s: %s; no line", type(exc).__name__, exc)
        return ""
