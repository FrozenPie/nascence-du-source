"""Before I dip the pen for a long work: is it too soon, or is there nothing named to write? (J-6518, F-7745,
switch `author_checks_first`.)

The gap. `InnerMonologueNode._author` asks `core.study_life.can_write()` first. In the study that call is a check and
a spend in one: 0.02 of the ink and one sheet of paper. Only after it does `_author` test its own ten-minute rest
(`AUTHOR_COOLDOWN`) and the four-character floor on the topic. So a wish to write that comes too soon after my last
work costs ink and paper and nothing is written.

Counted read-only over data/hands_trace.jsonl and data/nascence.log (J-6518). In the 14 days to 2026-12-25: 111 write
wishes reached the route; 34 filed a work, 16 became an observation in my journal, 50 were refused for a lack (37 dry
ink, 13 no light), and 11 ended at the rest. None of those 11 was in the study, so no ink was lost in that window (the
ink was already dry there). Over the 126 days since the study's ink and paper began (2026-08-21): 113 to 122 wishes
ended at the rest, 51 to 59 of them in the study, which is 1.02 to 1.18 of ink (a full bottle holds 0.8) and 51 to 59
sheets spent with nothing written.

What this does, with the switch ON: the rest and the topic floor are tested before `can_write()`. A wish refused by
either ends there and the ink and paper are untouched. Nothing is told to me about it (as today: the rest was always
silent); one log line records it for whoever counts later.

With the switch OFF (the default) `attempt_author_not_ready` returns False before anything else and `_author` runs
exactly as before, spending first.

Return value, read by the one calling line at the top of `_author`:
  False  go on (switch off, or the rest is over and a topic is named, or anything here failed).
  True   stop: `_author` returns False without asking for ink.

Never raises.
"""
from __future__ import annotations

import logging
import time

logger = logging.getLogger("nascence.idle_thought.author_ready")

SWITCH = "author_checks_first"
_MIN_TOPIC_CHARS = 4          # the same floor `_author` tests after the spend


def attempt_author_not_ready(node, topic, cooldown_s: float) -> bool:
    try:
        from core import flow_switch
        if not flow_switch.on(SWITCH):
            return False
        since = time.time() - float(getattr(node, "_last_author_ts", 0.0) or 0.0)
        if since < float(cooldown_s):
            logger.info("[monologue] AUTHOR held before the pen: a work was begun %d s ago (no ink or paper spent)",
                        int(since))
            return True
        if len((topic or "").strip()) < _MIN_TOPIC_CHARS:
            logger.info("[monologue] AUTHOR held before the pen: no topic named (no ink or paper spent)")
            return True
        return False
    except Exception as exc:
        logger.debug("[author-ready] failed (non-fatal, the old order runs): %s", exc)
        return False
