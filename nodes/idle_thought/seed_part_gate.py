"""The one stop every idle seed part passes before the prompt join (BUILD_PLAN M4; switches `seed_capture`, `hold_filter`).

Lives here, not in _think (D-0878 freeze rule). `_think` calls `seed_parts = seed_part_gate(seed_parts, ctx)` once, just
before the seed parts are joined into the prompt.

Both switches off (today): the list it was given comes back, the same object, untouched, and nothing is written.

`seed_capture` on (shadow typing, C-073 shadow half): one row per prompt is appended to `data/seed_capture.jsonl`
listing every seed part WHOLE with a source class. The list still comes back untouched: this is a record for the
observer, no prompt changes. A part is typed, in this order, by (1) a tag the caller supplied in `ctx["part_tags"]`
(a dict {part text: source class} or {part text: {"source_class", "name", "role"}}), (2) being the very string the
caller named in ctx (`_scene`, `_trail`, `_carry`), (3) being a line the percept ledger noted this tick, (4) a short
table of prefixes read from the seed assembly. Anything else is "unclassified": the table is deliberately small, and
an unknown line is recorded as unknown, never guessed.

`hold_filter` on AND a train is held (C-075): returns a NEW list holding only the carry, this tick's earned percepts
and at most one support line, in their original order, each part whole. What was held back is logged and, when
`seed_capture` is also on, written to the same row. If no carry can be recognised the list comes back untouched (a
filter that cannot find the thread must not empty the prompt). Parts are never cut or reworded here.

ctx (a dict; every key optional, a missing key is never an error):
  `cycle_id`                      stored on the row
  `_moment_source`                stored on the row
  `_sysp`                         the system prompt; only its length and a short hash are stored (a join key, not text)
  `_scene`                        the scene line as appended to the seed  -> role percept, class earned_world_percept
  `_trail`                        the wandering trail block as appended   -> role percept (mixed sources inside)
  `_carry` / `carry`              the carry line as appended              -> role carry, class du_own
  `_holding` / `holding` / `held` / `mid_train` / `_mid_train` / `train_held`
                                  any one truthy = a train is held (needed for `hold_filter`; absent = not held)
  `mid`                           a reserved moment id, stored on the row
  `defer_row`                     hold the row until `seed_part_system_text` gives the system prompt
  `part_tags`                     see above
Fail-open: any failure returns the list as given.
"""
from __future__ import annotations

import hashlib
import json
import logging
import threading
import time
from pathlib import Path

logger = logging.getLogger("nascence.idle_thought.seed_gate")

_DATA = Path(__file__).resolve().parent.parent.parent / "data"
_CAPTURE_F = _DATA / "seed_capture.jsonl"          # tests monkeypatch this
_lock = threading.Lock()

UNCLASSIFIED = "unclassified"
_HELD_KEYS = ("_holding", "holding", "held", "mid_train", "_mid_train", "train_held")

# (prefix, name, source class, role). Read from the seed assembly in nodes/inner_monologue_node.py on 2026-12-01
# (IM:3597, :3647, :3911, :3931, :4182, :3521). Shadow typing: a wrong row here mislabels a log line, nothing more.
_PREFIX_TABLE = (
    # The held train's own carry line (both wordings). Without it no held row had a carry, so hold_filter did
    # nothing: 632 of 632 held rows in data/seed_capture.jsonl on 2026-12-08 (J-5639).
    ("You are MID-THREAD", "mid_thread", "du_own", "carry"),
    ("What you were just thinking: ","prev_thought", "du_own", "carry"),
    ("Still with you from earlier — you concluded: ", "held_conclusion", "du_own", "carry"),
    ("A different memory, surfacing: ", "divergent_memory", "du_own", "support"),
    ("A question lingering in you: ", "lingering_question", "du_own", "support"),
    # J-5735: the open-question lead lines (wordings read off held rows of the 12-09 boot, IM:4400-4417). Typing only;
    # without them no held row had a support line and hold_filter's "one support line" was in practice none.
    ("A question of yours about the world is still open: ", "open_question", "du_own", "support"),
    ("One of your own questions about the world has not closed: ", "open_question", "du_own", "support"),
    ("This is still open, a question you raised about the world: ", "open_question", "du_own", "support"),
    ("Something you wondered earlier: ", "open_question", "du_own", "support"),
    ("Something you asked just now, ", "open_question", "du_own", "support"),
    ("The last thing discussed -- them: ", "last_exchange", "human_text", "other"),
    ("You had been outside, but it is school now", "school_return", "system_generated", "other"),
    ("After my last thought I asked myself: ", "ask_back", "du_own_faculty", "support"),   # J-5408, switch ask_back
)

# J-6077 (F-7009): more wordings of the seed assembly, typed for the record only. They are all role "other", the role
# an unrecognised line already has, so `hold_filter` keeps exactly what it kept before. Read after _PREFIX_TABLE; the
# line's leading blank space is ignored (the boredom lines start with "\n\n  ").
_PREFIX_OTHER = (
    # (prefix, name, source class)
    ("Your current mood: ", "mood", "system_generated"),
    ("Right now you are carrying ", "mood", "system_generated"),
    ("Something in you is hard right now.", "hard_state", "system_generated"),
    ("A recent dream: ", "dream", "du_own"),
    ("The dream is still with you", "dream_carry", "du_own"),
    ("Something from the night is still with you", "dream_carry", "du_own"),
    ("A musing of my own from ", "own_musing", "du_own"),
    ("You have already begun thoughts today with ", "opener_note", "system_generated"),
    ("Today's thoughts have already opened with ", "opener_note", "system_generated"),
    ("Today your thoughts have often opened with ", "opener_note", "system_generated"),
    ("Already used to open today's thoughts: ", "opener_note", "system_generated"),
    ("Your thoughts today keep starting with ", "opener_note", "system_generated"),
    ("Your mind has circled the same ground", "boredom_note", "system_generated"),
    ("You have circled this same ground", "boredom_note", "system_generated"),
    ("A restlessness is creeping in", "boredom_note", "system_generated"),
    ("You are growing tired of this.", "boredom_note", "system_generated"),
    ("You are sick of this.", "boredom_note", "system_generated"),
    ("Enough -- you have worn this ground bare", "boredom_note", "system_generated"),
    ("That last thought arrived rather than flowing", "arrived_note", "system_generated"),
    ("WHAT I ALREADY KNOW ABOUT THIS", "deep_memory", "model_authored"),
    ("YOU ANSWERED THIS BEFORE", "own_answer", "du_own"),
    ("I have been here before. ", "asked_before", "system_generated"),
    ("Travis is here with you", "presence", "earned_world_percept"),
    ("Right now: Travis ", "presence", "earned_world_percept"),
    ("The person you were just talking with said: ", "last_exchange", "human_text"),
    ("On your record: ", "record_note", "system_generated"),
    ("From your own record: ", "record_note", "system_generated"),
    ("A question that has come back more than once", "concern_question", "du_own"),
    ("A question that has come up more than once", "concern_question", "du_own"),
    ("A question that has returned more than once", "concern_question", "du_own"),
    ("An open question that has been met more than once", "concern_question", "du_own"),
    ("There is a question of yours the world has not answered", "open_question", "du_own"),
    ("Your current reading assignment: ", "reading_assignment", "system_generated"),
    ("The reading set for you at the moment: ", "reading_assignment", "system_generated"),
    ("The curriculum's current reading: ", "reading_assignment", "system_generated"),
    ("The book is still warm", "book_note", "system_generated"),
    ("You have read '", "book_note", "system_generated"),
    ("You have been through '", "book_note", "system_generated"),
    ("A thread of yours is still lying", "pursuit_return", "du_own"),
    ("One of your own open questions is waiting", "pursuit_return", "du_own"),
    ("Something you ", "follow_return", "du_own"),       # held after reading / asked / wondered / found
)


def _on(name: str) -> bool:
    try:
        from core import flow_switch
        return bool(flow_switch.on(name))
    except Exception:
        return False


def _held(ctx: dict) -> bool:
    return any(bool(ctx.get(k)) for k in _HELD_KEYS)


def _ledger_texts() -> set:
    """This tick's earned percept lines, as the percept ledger holds them (not cleared). Empty on any failure."""
    try:
        from core import percept_ledger
        return {r.get("text") for r in percept_ledger.peek() if r.get("earned") and r.get("text")}
    except Exception:
        return set()


def classify(part, ctx=None, ledger_texts=None) -> dict:
    """{"name", "source_class", "role", "basis"} for one seed part. role is carry | percept | support | other."""
    ctx = ctx if isinstance(ctx, dict) else {}
    text = part if isinstance(part, str) else str(part)
    tags = ctx.get("part_tags")
    if isinstance(tags, dict) and text in tags:
        t = tags[text]
        if isinstance(t, dict):
            return {"name": str(t.get("name", "")), "source_class": str(t.get("source_class") or UNCLASSIFIED),
                    "role": str(t.get("role") or "other"), "basis": "tag"}
        return {"name": "", "source_class": str(t or UNCLASSIFIED), "role": "other", "basis": "tag"}
    for key in ("_carry", "carry"):
        if ctx.get(key) and text == ctx.get(key):
            return {"name": "carry", "source_class": "du_own", "role": "carry", "basis": "ctx"}
    if ctx.get("_scene") and text == ctx.get("_scene"):
        return {"name": "scene", "source_class": "earned_world_percept", "role": "percept", "basis": "ctx"}
    if ctx.get("_trail") and text == ctx.get("_trail"):
        # the trail block holds lines of several sources (my senses, drift, my own earlier thought): not one class
        return {"name": "wandering_trail", "source_class": UNCLASSIFIED, "role": "percept", "basis": "ctx"}
    if ledger_texts and text in ledger_texts:
        return {"name": "percept", "source_class": "earned_world_percept", "role": "percept", "basis": "ledger"}
    for prefix, name, cls, role in _PREFIX_TABLE:
        if text.startswith(prefix):
            return {"name": name, "source_class": cls, "role": role, "basis": "prefix"}
    bare = text.lstrip()
    for prefix, name, cls in _PREFIX_OTHER:
        if bare.startswith(prefix):
            return {"name": name, "source_class": cls, "role": "other", "basis": "prefix"}
    return {"name": "", "source_class": UNCLASSIFIED, "role": "other", "basis": "none"}


def _write_row(row: dict) -> bool:
    """Append one row to the capture file through the write fence. False on any failure. Never raises."""
    try:
        path = Path(_CAPTURE_F)
        try:
            from core import profile
            path = profile.guard_path(path)
        except ImportError:
            pass
        line = json.dumps(row, ensure_ascii=False, default=str)
        with _lock:
            path.parent.mkdir(parents=True, exist_ok=True)
            with open(path, "a", encoding="utf-8", newline="\n") as f:
                f.write(line + "\n")
        return True
    except Exception as e:
        logger.debug("[seed-gate] capture write failed: %s", e)
        return False


# J-6077 (F-7009): the moment id and the system prompt do not exist yet where the gate is called (the id is made when
# the thought is recorded, the system prompt after the join). The call site reserves the id (core.moment.reserve_mid)
# and asks for the row to wait; `seed_part_system_text` completes and writes it a few lines later.
_waiting: list = []


def seed_part_reserve_mid():
    """A moment id for this tick's row, to be passed to core.moment.record(mid=...). None with `seed_capture` off."""
    try:
        if not _on("seed_capture"):
            return None
        from core import moment
        return moment.reserve_mid()
    except Exception as e:
        logger.debug("[seed-gate] no moment id reserved: %s", e)
        return None


def _flush(sysp=None) -> None:
    """Write the waiting row, with the system prompt's length and hash when it is known."""
    while _waiting:
        row = _waiting.pop(0)
        if isinstance(sysp, str):
            row.update(_sysp_fields(sysp))
        _write_row(row)


def _sysp_fields(sysp) -> dict:
    ok = isinstance(sysp, str)
    return {"sysp_len": len(sysp) if ok else None,
            "sysp_sha": hashlib.sha1(sysp.encode("utf-8", "replace")).hexdigest()[:12] if ok else None}


def seed_part_system_text(sysp):
    """Complete the waiting row with the system prompt just built. Returns `sysp` unchanged. Never raises."""
    try:
        _flush(sysp)
    except Exception as e:
        logger.debug("[seed-gate] system-text join failed: %s", e)
    return sysp


def seed_part_gate(seed_parts, ctx=None) -> list:
    """Return the seed parts to join. Both switches off: the same list, untouched. Never raises."""
    try:
        capture = _on("seed_capture")
        hold = _on("hold_filter")
        if not capture and not hold:
            return seed_parts
        c = ctx if isinstance(ctx, dict) else {}
        held = _held(c)
        if not capture and not held:
            return seed_parts
        ltexts = _ledger_texts()
        typed = [classify(p, c, ltexts) for p in seed_parts]

        out = seed_parts
        held_back: list = []
        if hold and held:
            keep, support_taken = [], False
            for i, t in enumerate(typed):
                if t["role"] in ("carry", "percept"):
                    keep.append(i)
                elif t["role"] == "support" and not support_taken:
                    keep.append(i)
                    support_taken = True
            if any(typed[i]["role"] == "carry" for i in keep):
                kept = set(keep)
                held_back = [i for i in range(len(seed_parts)) if i not in kept]
                out = [seed_parts[i] for i in keep]
                logger.info("[seed-gate] train held: sent %d of %d seed parts, held back %d (%s)",
                            len(out), len(seed_parts), len(held_back),
                            ", ".join((typed[i]["name"] or typed[i]["source_class"]) for i in held_back))
            else:
                logger.debug("[seed-gate] hold_filter on and a train held, but no carry recognised: list untouched")

        if capture:
            _flush()   # a row still waiting from a tick that never built its system prompt
            row = {"ts": round(time.time(), 2), "cycle_id": c.get("cycle_id"), "mid": c.get("mid"),
                   "moment_source": c.get("_moment_source"), "held": held, "hold_filter": bool(hold and held),
                   "n_parts": len(seed_parts), "held_back": held_back,
                   **_sysp_fields(c.get("_sysp")),
                   "parts": [{"i": i, "name": t["name"], "source_class": t["source_class"], "role": t["role"],
                              "basis": t["basis"], "text": p if isinstance(p, str) else str(p)}
                             for i, (p, t) in enumerate(zip(seed_parts, typed))]}
            if c.get("defer_row") and row["sysp_sha"] is None:
                _waiting.append(row)
            else:
                _write_row(row)
        return out
    except Exception as e:
        logger.debug("[seed-gate] failed open: %s", e)
        return seed_parts
