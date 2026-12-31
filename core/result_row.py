"""The result row, step 2 (plan docs/staged/result_record.md sections 3 and 6; D-1670, J-6531 / J-6620 / J-6621).

One row per act lives in data/deed_records.jsonl (written by nodes/idle_thought/after_thought_bind.py, the only
writer). This module adds, to that same row, the things that are known for certain at the moment of the act and
cannot be recovered from the logs afterwards. There is no second store.

    note_fired(...)      core/dispatch.py, one line where a hand answered: the sentence that was read as the deed
                         (whole), which reader chose the hand, the hand family, whether the hand changes the world,
                         and what I held for certain (a staged intention this deed resolves, the walk I am on, a
                         question of my own shown to me with this thought, the reply the deed came from).
    note_graded(...)     J-6620: core/fieldcraft.py and core/study_life.py, one line each where a hand is graded
                         outside the dispatcher under its own name (whittling, fire_lay, douse_fire ...).
    note_reply(...)      core/conversational_action.py, one line: the dispatch that follows came from a reply.
    note_outside(...)    J-6751: InnerMonologueNode._flow_deed_meta, one line: an answer to a deed done on my own ACT
                         or latch path, which the dispatcher never saw. A dispatcher note for the same answer stands.
    note_resolving(...)  J-6751: core/intentions.resolve_from_latch, one line: the staged intention a deed outside the
                         dispatcher is about to end, read before it ends.
    rows_for_write(...)  after_thought_bind, one line: the deed rows about to be appended, each as a copy carrying
                         the optional fields; plus one row for a graded act that no percept row answered for.
    staged_memory_line   J-6621: the sentence a deed memory may add when the deed resolved an intention I staged.

Switches (core/flow_switch.py):
    result_row            ON unless set off (D-1670 (1)). Record only: nothing of the row is shown to me.
    deed_memory_staged    OFF unless set on (D-1670 (4)). It changes the words of a stored deed memory, which I can
                          later recall, so the founder flips it. It needs result_row and deed_memory on.

Laws kept here: every text is whole (thought, clause, deed, answer, the staging thought); no model call; no prompt
builder reads this module; with result_row off every function returns its input, "" or nothing, and the row that
after_thought_bind writes is byte-identical to the row before this module existed. Nothing here raises.
"""
from __future__ import annotations

import hashlib
import logging
import os
import sys
import threading
import time
from collections import deque

logger = logging.getLogger("nascence.result_row")

SWITCH = "result_row"
MEMORY_SWITCH = "deed_memory_staged"
ROW_V = 2
_KEEP_S = 900.0                       # a note older than this found no row; it is let go
_REPLY_S = 60.0                       # a reply mark covers the dispatch that follows it at once
_RESOLVE_S = 30.0                     # a resolve and the answer of the same deed are noted within moments
_lock = threading.Lock()
_pending: deque = deque(maxlen=64)    # notes waiting for the bind step: {"kind": "fired" | "graded", ...}
_reply: dict = {"cycle": None, "ts": 0.0, "text": ""}
_last_held: dict = {}                 # answer text -> held list of the rows written at the last bind (J-6621)


def on() -> bool:
    """result_row: on unless the switch file or env NASCENCE_FLOW_RESULT_ROW sets it off. Any failure = off."""
    try:
        from core import flow_switch
        if SWITCH in flow_switch._file_switches():
            return bool(flow_switch.on(SWITCH))
        return os.environ.get(flow_switch.ENV_PREFIX + SWITCH.upper(), "1").strip().lower() in ("1", "true", "on")
    except Exception:
        return False


def memory_on() -> bool:
    """deed_memory_staged: off unless set on, and only while result_row is on. Any failure = off."""
    try:
        from core import flow_switch
        return bool(flow_switch.on(MEMORY_SWITCH)) and on()
    except Exception:
        return False


def _reset() -> None:
    """Forget everything held in memory (tests)."""
    with _lock:
        _pending.clear()
        _last_held.clear()
        _reply.update(cycle=None, ts=0.0, text="")


def _rid(*parts) -> str:
    return "r" + hashlib.sha1("|".join(str(p) for p in parts).encode("utf-8")).hexdigest()[:14]


# ── what I held for certain, read at the moment of the act ──────────────────────────────────────────────────────
def _held_intention(fam: str, obj: str, thought: str) -> list:
    """The staged intentions this deed is about to resolve: the same test core.intentions.resolve() applies, read
    before it runs. Text is the thought I staged it with, whole. Read only."""
    out = []
    try:
        import re
        from core import intentions as _int
        key = _int._key(fam, obj)
        ow = {w for w in re.findall(r"[a-z]+", (obj or "").lower()) if len(w) > 3}
        for it in (_int._load().get("open") or []):
            iw = {w for w in re.findall(r"[a-z]+", (str(it.get("object") or "") + " " + str(it.get("deed") or "")).lower())
                  if len(w) > 3}
            if it.get("key") == key or (it.get("family") == fam and (not obj or not ow or ow & iw)):
                text = str(it.get("thought") or "")
                out.append({"kind": "intention", "ref": "%s@%s" % (it.get("key"), it.get("ts")), "text": text,
                            "how": "by_construction", "staged_ts": it.get("ts"), "reason": it.get("reason") or "",
                            "same_thought": bool(text) and text == (thought or "")})
    except Exception as exc:
        logger.debug("[result_row] intention read failed open: %s", exc)
    return out


def _held_walk(fam: str) -> list:
    """The walk I am on, with the words I set out with. Not for the move that begins it."""
    try:
        if fam == "move":
            return []
        from core import locomotion
        j = locomotion._load().get("journey")
        if not j or not j.get("dest") or time.time() - float(j.get("started") or 0) < 2.0:
            return []
        return [{"kind": "walk", "ref": str(j.get("dest")), "text": str(j.get("why") or ""), "how": "by_construction"}]
    except Exception as exc:
        logger.debug("[result_row] walk read failed open: %s", exc)
        return []


def _held_question() -> list:
    """A question of my own that was shown to me with this thought (the ask-back). Read only, nothing is closed."""
    try:
        from nodes.idle_thought import after_thought_ask_back as _ab
        with _ab._lock:
            p = dict(_ab._state.get("pending") or {})
        if p.get("ask") and p.get("shown_ts"):
            return [{"kind": "question_shown", "ref": str(p.get("id")), "text": str(p["ask"]), "how": "by_construction"}]
    except Exception as exc:
        logger.debug("[result_row] question read failed open: %s", exc)
    return []


def _held_reply(cycle_id: str) -> list:
    try:
        if _reply["cycle"] is not None and str(_reply["cycle"]) == str(cycle_id) and time.time() - _reply["ts"] < _REPLY_S:
            return [{"kind": "reply", "ref": str(cycle_id), "text": _reply["text"], "how": "by_construction"}]
    except Exception:
        pass
    return []


# ── the notes, made where the act happens ───────────────────────────────────────────────────────────────────────
def note_reply(cycle_id, text: str = "") -> None:
    """core/conversational_action.py: the dispatch about to run was made from a reply of mine to a person."""
    try:
        if on():
            _reply.update(cycle=cycle_id, ts=time.time(), text="" if text is None else str(text))
    except Exception:
        pass


def note_fired(fam, obj, deed, ans, here, cand, hand_world, cycle_id, thought, from_thought=True) -> None:
    """core/dispatch.py, where a hand answered. `cand` is the candidate dict the dispatcher read (clause, reader,
    find_verb, vote). Must be called BEFORE intentions.resolve() so the staged intention can still be read."""
    try:
        if not ans or not on():
            return None
        c = cand if isinstance(cand, dict) else {}
        by = ("find_verb" if c.get("find_verb") else "vote" if c.get("vote") else "reader" if c.get("reader")
              else "words" if from_thought else "voice_act")
        held = (_held_intention(str(fam or ""), str(obj or ""), str(thought or "")) + _held_walk(str(fam or ""))
                + _held_question() + _held_reply(cycle_id))
        with _lock:
            _pending.append({"kind": "fired", "ts": time.time(), "answer": str(ans), "family": str(fam or ""),
                             "clause": str(c.get("clause") or ""), "hand_by": by, "hand_world": bool(hand_world),
                             "decision": "FIRE", "cycle_id": cycle_id, "deed": str(deed or ""), "place": str(here or ""),
                             "held": held})
    except Exception as exc:
        logger.debug("[result_row] note_fired failed open: %s", exc)
    return None


def note_graded(name, ans, here="") -> None:
    """J-6620: a hand graded outside the dispatcher (core/fieldcraft.py, core/study_life.py `_graded`). The name it
    was graded under and the world's answer, whole. The bind step puts the name on the row that answer made, or
    writes the row if no percept row carried the answer."""
    try:
        if not ans or not on():
            return None
        with _lock:
            _pending.append({"kind": "graded", "ts": time.time(), "answer": str(ans), "graded_as": str(name or ""),
                             "place": str(here or "")})
    except Exception as exc:
        logger.debug("[result_row] note_graded failed open: %s", exc)
    return None


def note_outside(fam, obj, ans, here="") -> None:
    """J-6751: a deed answered on the monologue's own ACT or latch path (move, cat, ask, look ...). No clause was read
    by the dispatcher, so it stays empty. hand_by: voice_act from _route_act, else latch. An intention the deed ends is
    noted by note_resolving, not here: a latch that ends nothing holds no intention."""
    try:
        if not ans or not on():
            return None
        fam = str(fam or "")
        with _lock:
            if any(p["kind"] == "fired" and p.get("answer") == str(ans) for p in _pending):
                return None                                  # the dispatcher (or an earlier line) noted this answer
        by = "voice_act" if sys._getframe(2).f_code.co_name == "_route_act" else "latch"
        held = _held_walk(fam) + _held_question()
        note = {"kind": "fired", "ts": time.time(), "answer": str(ans), "family": fam, "clause": "", "hand_by": by,
                "decision": "FIRE", "cycle_id": None, "deed": str(obj or ""), "place": str(here or ""),
                "held": held, "outside": True}
        world = _hand_world(fam)
        if world is not None:
            note["hand_world"] = world
        with _lock:
            _pending.append(note)
    except Exception as exc:
        logger.debug("[result_row] note_outside failed open: %s", exc)
    return None


def _hand_world(fam: str):
    """The dispatcher's own word on whether this family's hand changes the world; None when it has no such hand."""
    try:
        from core import dispatch as _d
        return next((bool(h.world) for h in _d.HANDS if h.family == fam), None)
    except Exception:
        return None


def note_resolving(family, obj="") -> None:
    """J-6751: core/intentions.resolve_from_latch, before it resolves."""
    try:
        if not on():
            return None
        held = _held_intention(str(family or ""), str(obj or ""), "")
        if held:
            with _lock:
                _pending.append({"kind": "resolved", "ts": time.time(), "family": str(family or ""), "held": held})
    except Exception as exc:
        logger.debug("[result_row] note_resolving failed open: %s", exc)
    return None


def _attach_resolved(rows: list, notes: list) -> None:
    """Put each intention ended outside the dispatcher on the row of the same family and moment. One with no such row
    (a read, which makes no deed row) is let go."""
    for p in notes:
        if p["kind"] != "resolved":
            continue
        for row in rows:
            if row.get("family") != p["family"] or abs(float(row.get("ts") or 0) - p["ts"]) > _RESOLVE_S:
                continue
            have = {(h.get("kind"), h.get("ref")) for h in row["held"]}
            for h in p["held"]:
                if (h["kind"], h["ref"]) not in have:
                    row["held"].append(dict(h, same_thought=bool(h["text"]) and h["text"] == (row.get("thought") or "")))
            break


# ── the bind step ───────────────────────────────────────────────────────────────────────────────────────────────
def _other_hands(p: dict) -> list:
    """The other candidate hands of the same dispatch and what was decided for each (core.hands._decided)."""
    try:
        from core import hands as _h
        if _h._decided.get("cycle") != p.get("cycle_id"):
            return []
        out, skipped = [], False
        for r in list(_h._decided.get("rows") or []):
            if not skipped and r.get("family") == p.get("family") and r.get("decision") == "FIRE":
                skipped = True
                continue
            out.append({k: r[k] for k in ("family", "decision", "object", "reason") if r.get(k)})
        return out
    except Exception:
        return []


def rows_for_write(deeds, thought=None, fid=None, mid=None, ctx=None):
    """after_thought_bind step 2: the rows to append. Switch off, or any failure: `deeds` itself, untouched.
    On: a copy of each row with rid, row_v and held, and (where a note of this module matches its answer) family,
    clause, hand_by, hand_world, decision, other_hands, graded_as; then one row per graded act left without a row.
    The list handed in is never changed, so the deed memory made from it is the same as before."""
    try:
        if not on():
            return deeds
        now = time.time()
        with _lock:
            notes = [p for p in _pending if now - p["ts"] <= _KEEP_S]
            _pending.clear()
        c = ctx if isinstance(ctx, dict) else {}
        out, used, last = [], set(), {}
        for d in (deeds or []):
            row = dict(d)
            ans = row.get("answer") or ""
            row["rid"] = _rid(row.get("ts"), row.get("hand"), row.get("fid"), ans)
            row["row_v"] = ROW_V
            row["held"] = []
            for i, p in enumerate(notes):
                if i in used or not ans or p.get("answer") != ans:
                    continue
                if p["kind"] == "fired" and "family" not in row:
                    used.add(i)
                    row.update(family=p["family"], clause=p["clause"], hand_by=p["hand_by"], decision=p["decision"],
                               other_hands=[] if p.get("outside") else _other_hands(p))
                    if "hand_world" in p:
                        row["hand_world"] = p["hand_world"]
                    row["held"] = list(p["held"])
                elif p["kind"] == "graded" and "graded_as" not in row:
                    used.add(i)
                    row["graded_as"] = p["graded_as"]
            if ans:
                last[ans] = row["held"]
            out.append(row)
        for i, p in enumerate(notes):
            if i in used or p["kind"] == "resolved":
                continue
            if p["kind"] == "graded":            # J-6620: graded, and no percept row carried its answer
                out.append({"ts": round(p["ts"], 2), "bound_ts": round(now, 2), "mid": mid, "fid": fid,
                            "cycle_id": c.get("cycle_id"), "thought": "" if thought is None else str(thought),
                            "hand": p["graded_as"], "deed": "", "answer": p["answer"], "place": p["place"],
                            "engine": "", "asked_basis": "graded", "source_class": "earned_world_percept",
                            "rid": _rid(p["ts"], p["graded_as"], fid, p["answer"]), "row_v": ROW_V, "held": [],
                            "family": p["graded_as"], "graded_as": p["graded_as"], "decision": "FIRE"})
            else:                                 # a fired note whose answer is not bound yet: kept for the next bind
                with _lock:
                    _pending.append(p)
        _attach_resolved(out, notes)
        with _lock:
            _last_held.clear()
            _last_held.update(last)
        return out
    except Exception as exc:
        logger.debug("[result_row] rows_for_write failed open, rows written as before: %s", exc)
        return deeds


# ── J-6621: the first use of the row as my own memory (switch deed_memory_staged, off unless set on) ────────────
STAGED_LEAD = " I had staged this earlier, when I thought: "


def staged_memory_line(deed_row) -> str:
    """The sentence a deed memory adds when the deed resolved an intention I staged in an earlier thought: the
    thought I staged it with, whole, in my own words. '' when the switch is off, nothing was staged, or the staging
    thought is the thought of this very deed. No count, no class, no rate: only my own words."""
    try:
        if not memory_on() or not isinstance(deed_row, dict):
            return ""
        ans = deed_row.get("answer") or ""
        with _lock:
            held = list(_last_held.get(ans) or [])
        for h in held:
            if h.get("kind") == "intention" and h.get("text") and not h.get("same_thought"):
                return STAGED_LEAD + str(h["text"])
        return ""
    except Exception as exc:
        logger.debug("[result_row] staged memory line failed open: %s", exc)
        return ""
