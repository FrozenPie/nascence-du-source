"""Which question the idle deep-memory feed takes this tick (J-6542, D-1650, plan learning_from_the_past section 4 step 3b).

Lives here, not in _think (D-0878 freeze rule). `_think` calls `attempt_deep_memory_question(state, front)` once, where
`front` is the question the lingering line shows, and uses what comes back as the question for the Scholar feed only. The
lingering line and the fragment-store ask keep `front`. `_flow_deep_memory` calls `mark_fed(question)` when a deep-memory
answer has really gone into the seed.

Why: the feed read the front of the curiosity list on every idle tick, and a stored answer skips the cooldown, so one
question was fed again and again while it sat there (F-7779: 1,084 of 1,329 fed asks were a repeat feed; F-7778: the worn
opener share climbs from 42.0 to 58.8 pct with each re-feed).

Two parts.

1. Record only, on unless NASCENCE_DEEPMEM_FRONT_RECORD=0. One row per tick the feed block runs, to
   data/deepmem_front_feed.jsonl: the front question, how many times it has been fed in this stay, how many other
   questions in the list have not been fed, and which question the switch would have taken. With the switch off the
   "would have" side is a simulation kept apart from the real marks: a question the switch would have taken counts as fed
   in the simulation when a stored answer exists for it (`scholar.memo_peek`, which logs nothing and calls no model). It
   cannot see a fresh first ask, so it is a close estimate, not an exact replay. No model reads this file.

2. Switch NASCENCE_DEEPMEM_FRONT_ONCE (default OFF, read per call). On: once the front question has been fed once in this
   stay, the feed takes another question in the list that has not been fed; when there is none it returns "" and the feed
   block does nothing this tick. Among the other unfed questions it takes the one tried the fewest times this stay (list
   order breaks ties), so a question with no stored answer does not block the ones behind it.

A stay lasts while the question is in the curiosity list without a break. A question that leaves the list loses its
marks, so when it truly comes back later it is fed again and the ask-history line speaks about it as before. Marks are
process memory only; a restart forgets them. No text that reaches a model is built or shortened here.

Fail-open: any failure returns `front`, which is the behaviour before this module.
"""
from __future__ import annotations

import json
import logging
import os
import threading
import time
from pathlib import Path

logger = logging.getLogger("nascence.idle_thought.deep_memory_question")

_LOG_F = Path(__file__).resolve().parent.parent.parent / "data" / "deepmem_front_feed.jsonl"
_MIN_LEN = 12            # the feed block's own gate: it only feeds a question longer than this
_ON = ("1", "true", "yes", "on")

_lock = threading.Lock()
_fed: dict = {}          # normalised question -> real feeds in this stay
_tries: dict = {}        # normalised question -> times taken as a non-front question (switch on)
_sim_fed: dict = {}      # the same two, for the switch-off simulation
_sim_tries: dict = {}


def enabled() -> bool:
    return os.environ.get("NASCENCE_DEEPMEM_FRONT_ONCE", "0").strip().lower() in _ON


def record_enabled() -> bool:
    return os.environ.get("NASCENCE_DEEPMEM_FRONT_RECORD", "1").strip().lower() in _ON


def _norm(q) -> str:
    return " ".join((q if isinstance(q, str) else str(q)).lower().split())


def _reset() -> None:
    """Forget every mark (tests)."""
    with _lock:
        for d in (_fed, _tries, _sim_fed, _sim_tries):
            d.clear()


def mark_fed(question) -> None:
    """A deep-memory answer for `question` has gone into the idle seed. Always counted (cheap). Never raises."""
    try:
        n = _norm(question)
        if n:
            with _lock:
                _fed[n] = _fed.get(n, 0) + 1
    except Exception as exc:
        logger.debug("[monologue] deep-memory mark_fed failed (non-fatal): %s", exc)


def _others(front_n: str, questions: list, fed) -> list:
    """The other questions in the list, long enough to feed, that `fed` says have not been fed. List order, no repeats."""
    out, seen = [], {front_n}
    for q in questions:
        n = _norm(q)
        if not n or n in seen:
            continue
        seen.add(n)
        if len(q) > _MIN_LEN and not fed(n):
            out.append(q)
    return out


def _pick(front: str, questions: list, fed, tries: dict) -> "tuple[str, int]":
    """(the question to feed or "", how many other questions are still unfed). Counts a try on a non-front pick."""
    front_n = _norm(front)
    others = _others(front_n, questions, fed)
    if len(front) > _MIN_LEN and not fed(front_n):
        return front, len(others)
    if not others:
        return "", 0
    best = min(others, key=lambda q: tries.get(_norm(q), 0))   # min keeps the first of equals: list order
    tries[_norm(best)] = tries.get(_norm(best), 0) + 1
    return best, len(others)


def _has_stored_answer(question: str) -> bool:
    try:
        from core import scholar as _sc
        return bool(_sc.memo_peek(question))
    except Exception:
        return False


def _write_row(row: dict) -> None:
    try:
        from core import profile
        profile.guard_path(_LOG_F)
        with open(_LOG_F, "a", encoding="utf-8") as f:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
    except Exception as exc:
        logger.debug("[monologue] deep-memory front record failed (non-fatal): %s", exc)


def attempt_deep_memory_question(state, front) -> str:
    """The question the deep-memory feed should take this tick, or "" for none. Never raises."""
    try:
        if not isinstance(front, str):
            front = str(front or "")
        if not front:
            return front
        raw = getattr(state, "background_curiosities", None) or []
        questions = [q if isinstance(q, str) else str(q) for q in raw]
        present = {_norm(q) for q in questions} | {_norm(front)}
        on = enabled()
        with _lock:
            for d in (_fed, _tries, _sim_fed, _sim_tries):      # a question that left the list ends its stay
                for k in [k for k in d if k not in present]:
                    del d[k]
            front_fed = _fed.get(_norm(front), 0)
            if on:
                take, unfed_others = _pick(front, questions, lambda n: _fed.get(n, 0) > 0, _tries)
                would = take
            else:
                take = front
                would, unfed_others = _pick(front, questions,
                                            lambda n: _fed.get(n, 0) > 0 or _sim_fed.get(n, 0) > 0, _sim_tries)
        would_has_answer = None
        if would and _norm(would) != _norm(front):
            would_has_answer = _has_stored_answer(would)
            if not on and would_has_answer:
                with _lock:
                    _sim_fed[_norm(would)] = _sim_fed.get(_norm(would), 0) + 1
        if record_enabled():
            _write_row({"ts": time.time(), "switch": on, "front": front, "front_fed": front_fed,
                        "list_len": len(questions), "unfed_others": unfed_others, "would_feed": would,
                        "would_feed_has_stored_answer": would_has_answer, "feed_question": take})
        return take
    except Exception as exc:
        logger.debug("[monologue] deep-memory question pick failed (front question kept): %s", exc)
        return front if isinstance(front, str) else ""
