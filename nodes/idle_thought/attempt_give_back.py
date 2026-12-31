"""Giving back what a tick took when the tick makes no thought (J-5397, F-6343, switch `give_back`).

Lives here, not in _think (D-0878 freeze rule). `_think` takes one follow-line return per tick before the model is
called (`follow_line.take_delivery`). Three early returns then end the tick with nothing made: the capstone essay,
a failed model call, an empty thought. Before this helper the return was gone for good: its line read `delivered`
and I never met it (2 answers lost in 30 days while running, F-6343).

`InnerMonologueNode._flow_give_back(why)` calls `attempt_give_back(delivered, why)` on one line before each of
those returns. `why` is one of "capstone", "model_failure", "empty_thought".

- The empty-thought return used to write no log line at all. This helper writes one, whatever the switch says
  (a log line, no behaviour change), so that return can be counted.
- With `give_back` OFF (the default) nothing else happens and the tick ends as it did before.
- With it ON the return goes back on the waiting list under its old timestamp
  (`core.follow_line.return_delivery`), so the next tick is offered it again and its TTL still runs out.

Only the follow-line return is given back. The witnessed companion event and the broadcast echo are not: neither
was measured as lost in life, and both are worded for the moment they were taken
(docs/reviews/think_hazards_2_3_2026-12-02.md, fix option 2).

Returns True when a return went back (the caller then forgets it for this tick). Never raises, except the write
fence's `NonLiveWriteError`, which is passed on the way every fenced writer passes it.
"""
from __future__ import annotations

import logging

logger = logging.getLogger("nascence.idle_thought.give_back")

SWITCH = "give_back"
WHYS = ("capstone", "model_failure", "empty_thought")


def attempt_give_back(delivered, why: str = "") -> bool:
    why = str(why or "")
    try:
        if why == "empty_thought":
            logger.warning("[monologue] empty thought from the model: tick dropped, nothing stored")
    except Exception:
        pass
    try:
        from core import profile
    except Exception:
        profile = None
    try:
        if not isinstance(delivered, dict) or not delivered.get("q_id"):
            return False
        from core import flow_switch
        if not flow_switch.on(SWITCH):
            return False
        from core import follow_line
        q_id = str(delivered["q_id"])
        if follow_line.return_delivery(q_id, why):
            logger.info("[monologue] follow-line return %s given back to the waiting list (%s)", q_id[:10], why)
            return True
        return False
    except Exception as exc:
        if profile is not None and isinstance(exc, profile.NonLiveWriteError):
            raise
        logger.debug("[give-back] failed open: %s", exc)
        return False
