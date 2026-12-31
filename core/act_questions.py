"""Questions around acts, stage 0: RECORD ONLY (plan docs/staged/questions_around_acts.md, I-0259, J-6624).

When I will a hand act, and again when the world has answered it, this module writes down the plain questions a
part of my own mind could put to me, and for each one what my own records hold at that moment. Nothing is shown to
me, no model is called, and nothing reads the rows: no prompt, no seed, no gauge, no hand, no dispatcher branch.

    before(...)   core/dispatch.py, one line just before the hand fires.
    after(...)    core/dispatch.py, one line after the answer (or the world's refusal) is known.

Both always return None and never raise. They read; the only thing they write is one appended row in
data/logs/act_questions.jsonl. They change no behavioural state: no intention, no ledger, no flag, no argument.

A row (one per moment of an act) carries:
    origin        hand_act_before | hand_act_after_refusal | hand_act_after_success. The record does not assume a
                  question starts from a hand act: a question raised by something seen (origin "observation") can use
                  the same row shape later. That pathway is not built here.
    act_id        sha1(cycle|family|deed)[:12], the same id as hand_outcome_affect_shadow's deed_id, so the before row,
                  the after row and the shadow row of one act join.
    cycle, prev_cycle, thought, thought_sha    the thought that willed it (whole) and the thought before it, so a
                  later read can tell three outcomes apart: the knowledge was available (this row), it appeared in my
                  next thought, my next intention or act changed (both read later from the stored thoughts).
    questions     each: qid, form, text, and what my records hold, kept apart by where it comes from:
                    experience     what I have seen or done (my deed record, what I held), each with source and age
                    told_or_read   what I was told or read, each with source and age
                    general        None: what I know in general is my thought model's, and no model is called here
                    known / unknown   False and "I do not know." when my records hold nothing
                  A past answer is evidence about then (each item says about: "then"), never a statement about now.

Answers come only from my own records: data/deed_records.jsonl (the deed record, read only), what I held for
certain at the act (core/result_row's own held readers: a staged intention, the walk I am on, a question shown to
me, a reply), and where I last handled a thing I named (core/item_recall, my own deeds; an item's current place is
never read as an answer). Every text is whole. The code never picks the missing thing out of the world's sentence.

Look and move get no questions: they are how I find things out.

Switch `act_questions_record`, ON unless set off (no line in core/flow_switch.py, the hand_outcome_affect_shadow
pattern):
    off: env NASCENCE_FLOW_ACT_QUESTIONS_RECORD=0 in the launcher, or
         python scripts/flow_switch.py off act_questions_record --force   (hot, within 10 s)
Rollback: switch off (no row is written, nothing else changes), or remove the two call lines in core/dispatch.py.
The log file may be deleted at any time; nothing depends on it.
"""
from __future__ import annotations

import hashlib
import json
import logging
import os
import re
import time
from pathlib import Path

logger = logging.getLogger("nascence.act_questions")

SWITCH = "act_questions_record"
ROW_V = 1
_DATA = Path(__file__).resolve().parent.parent / "data"
_LOG = _DATA / "logs" / "act_questions.jsonl"        # tests point this at a temp path
_DEEDS = _DATA / "deed_records.jsonl"                # my deed record; read only here

ORIGINS = ("hand_act_before", "hand_act_after_refusal", "hand_act_after_success")   # "observation" and others: later
NO_QUESTIONS = ("look", "move", "intention", "wrist")

BEFORE = (
    ("why", "Why do I want to {deed}?"),
    ("what_will_happen", "What will happen if I do?"),
    ("need_where", "What do I need for it, and where is that?"),
    ("how_much", "How much is needed?"),
)
AFTER_REFUSAL = (
    ("why_not", "Why did this not work?"),
    ("what_missing", "What was missing?"),
    ("how_get", "How can I get what was missing?"),
    ("where_else", "Where else is there some?"),
    ("how_make", "How could I make it so?"),
    ("met_before", "Have I met this before, and what did I do then?"),
)
AFTER_SUCCESS = (
    ("what_changed", "What changed?"),
    ("what_learned", "What did I learn?"),
)
UNKNOWN = "I do not know."
GENERAL_NOTE = "not filled at stage 0: no model call"

_TOLD_HANDS = ("ask", "read", "letter")              # deed-record hands whose answer is something told to me or read
_STOP = frozenset("""the and for with from into onto that this these those then than there here where when what
which while will would shall should could have has had not but are was were been being its his her their your you
him them out off over under about after before again some any all one two more most very just now still only also
too can may might must want wants going let get got put set take took make made does did doing done""".split())
_cache: dict = {"key": None, "rows": []}
_last: dict = {"cycle": "", "prev": ""}


def enabled() -> bool:
    """ON unless set off. A name present in data/flow_switches.json is decided by the file; else the env line."""
    try:
        from core import flow_switch
        if SWITCH in flow_switch._file_switches():
            return bool(flow_switch.on(SWITCH))
        return os.environ.get(flow_switch.ENV_PREFIX + SWITCH.upper(), "1").strip().lower() in ("1", "true", "on")
    except Exception:
        return False


# ── reading my own records (read only) ──────────────────────────────────────────────────────────────────────────
def deed_rows(path=None) -> list:
    """My deed record, oldest first, each row as stored. Cached on the file's size and mtime. Missing = []."""
    p = Path(path or _DEEDS)
    try:
        st = p.stat()
        key = (str(p), st.st_size, st.st_mtime_ns)
        if _cache["key"] == key:
            return _cache["rows"]
        rows = []
        with open(p, "r", encoding="utf-8") as f:
            for line in f:
                try:
                    r = json.loads(line)
                    if isinstance(r, dict) and r.get("ts") and r.get("answer"):
                        rows.append(r)
                except ValueError:
                    continue
        rows.sort(key=lambda r: float(r.get("ts") or 0.0))
        _cache["key"], _cache["rows"] = key, rows
        return rows
    except OSError:
        return []


def _held_now(fam: str, obj: str, thought: str, cycle_id) -> list:
    """What I held for certain at this act: the result row's own readers, reused (read only)."""
    try:
        from core import result_row as _rr
        return (_rr._held_intention(fam, obj, thought) + _rr._held_walk(fam) + _rr._held_question()
                + _rr._held_reply(cycle_id))
    except Exception as exc:
        logger.debug("[act_questions] held read failed open: %s", exc)
        return []


def _items_now() -> list:
    """The things I can carry, with my own handling history (core/item_recall, read only)."""
    try:
        from core import item_recall as _ir
        return _ir.collect_items()
    except Exception as exc:
        logger.debug("[act_questions] item read failed open: %s", exc)
        return []


def _age_words(age_s: float) -> str:
    try:
        from core import item_recall as _ir
        return _ir._age_words(age_s)
    except Exception:
        return ""


def _is_refusal(text: str) -> bool:
    try:
        from core import procedures as _proc
        return bool(_proc.is_refusal(text or ""))
    except Exception:
        return False


def words(text: str) -> set:
    return {w for w in re.findall(r"[a-z]+", (text or "").lower()) if len(w) > 2 and w not in _STOP}


def _same_hand(row_hand, fam: str) -> bool:
    h = str(row_hand or "")
    return bool(fam) and (h == fam or h.startswith(fam + "."))


def _item(r: dict, now: float, kind: str) -> dict:
    """One thing my deed record holds, whole, with its source and its age. Evidence about then."""
    ts = float(r.get("ts") or 0.0)
    age = max(0.0, now - ts)
    told = str(r.get("hand") or "").split(".")[0] in _TOLD_HANDS
    return {"source": "told_or_read" if told else "deed_record", "kind": kind, "hand": r.get("hand") or "",
            "deed": r.get("deed") or "", "place": r.get("place") or "", "ts": ts, "age_s": round(age),
            "age": _age_words(age), "text": str(r.get("answer") or ""), "refusal": _is_refusal(r.get("answer") or ""),
            "about": "then", "ref": {k: r.get(k) for k in ("rid", "mid", "fid", "cycle_id") if r.get(k)}}


def _q(when: str, form: str, text: str, act_id: str, lookup: str, items=None, **extra) -> dict:
    items = list(items or [])
    exp = [i for i in items if i.get("source") != "told_or_read"]
    told = [i for i in items if i.get("source") == "told_or_read"]
    q = {"qid": "q" + hashlib.sha1(f"{act_id}|{when}|{form}".encode("utf-8")).hexdigest()[:12], "form": form,
         "text": text, "lookup": lookup, "experience": exp, "told_or_read": told, "general": None,
         "general_note": GENERAL_NOTE, "known": bool(items)}
    if lookup != "none" and not items:
        q["unknown"] = UNKNOWN
    q.update(extra)
    return q


def _earlier(rows: list, now: float) -> list:
    return [r for r in rows if float(r.get("ts") or 0.0) < now - 1.0]


def last_same(rows: list, fam: str, here: str) -> dict | None:
    """My newest deed-record row for the same hand at the same place."""
    for r in reversed(rows):
        if _same_hand(r.get("hand"), fam) and (r.get("place") or "") == (here or ""):
            return r
    return None


def since_about(rows: list, after_ts: float, fam: str, about: set, limit: int = 3) -> list:
    """Deeds of another hand, later than after_ts, whose own deed words share a word with this deed: something I
    did since that could have met it. Looks are not deeds that meet anything."""
    out = []
    for r in reversed(rows):
        if float(r.get("ts") or 0.0) <= after_ts:
            break
        h = str(r.get("hand") or "")
        if _same_hand(h, fam) or h.split(".")[0] in ("look", "move") or h.split(".")[0] in _TOLD_HANDS:
            continue
        if about & words(str(r.get("deed") or "") + " " + h.replace("_", " ")):
            out.append(r)
            if len(out) >= limit:
                break
    return out


def percepts_of(rows: list, about: set, limit: int = 2) -> list:
    """My newest looks whose own deed words name a thing this deed names."""
    out = []
    for r in reversed(rows):
        if str(r.get("hand") or "").split(".")[0] == "look" and about & words(r.get("deed") or ""):
            out.append(r)
            if len(out) >= limit:
                break
    return out


def others_about(rows: list, fam: str, here: str, about: set, limit: int = 5) -> list:
    """What else my record holds that shares a word with my deed: other hands, other places, things told or read."""
    out = []
    for r in reversed(rows):
        if _same_hand(r.get("hand"), fam) and (r.get("place") or "") == (here or ""):
            continue
        if about & (words(r.get("deed") or "") | words(r.get("answer") or "")):
            out.append(r)
            if len(out) >= limit:
                break
    return out


def _held_items(held: list) -> list:
    return [{"source": "held", "kind": h.get("kind") or "", "text": str(h.get("text") or ""), "ref": h.get("ref"),
             "how": h.get("how") or "", "ts": h.get("staged_ts"), "age_s": None, "about": "then"}
            for h in (held or []) if isinstance(h, dict)]


def _where_items(deed: str, obj: str, items: list, now: float) -> list:
    """Where I last handled a thing my own deed phrase names (my deeds only, never the item's current place)."""
    out = []
    try:
        from core import item_recall as _ir
        text = f"{deed} {obj}"
        for it in (items or []):
            if not _ir._says(text, it):
                continue
            if it.get("carried"):
                out.append({"source": "senses", "kind": "carried", "item": it.get("key"), "text": "I have it with me",
                            "ts": now, "age_s": 0, "age": _age_words(0), "about": "now"})
                continue
            h = _ir.last_handled(it)
            if h:
                age = max(0.0, now - h["ts"])
                out.append({"source": "deed", "kind": h["kind"], "item": it.get("key"), "place": h["place"],
                            "text": "%s at %s" % (h["kind"], h["place"]), "ts": h["ts"], "age_s": round(age),
                            "age": _age_words(age), "about": "then"})
    except Exception as exc:
        logger.debug("[act_questions] where read failed open: %s", exc)
    return out


def _act_id(cycle_id, fam: str, deed: str) -> str:
    return hashlib.sha1(f"{cycle_id}|{fam}|{deed}".encode("utf-8")).hexdigest()[:12]


def _base(origin: str, fam, deed, obj, cand, thought, cycle_id, here, reader, now) -> dict:
    c = cand if isinstance(cand, dict) else {}
    thought = "" if thought is None else str(thought)
    return {"row_v": ROW_V, "ts": round(now, 2), "origin": origin, "act_id": _act_id(cycle_id, fam, deed),
            "cycle": cycle_id or "", "prev_cycle": _last["prev"] if _last["cycle"] == (cycle_id or "") else _last["cycle"],
            "hand": fam, "deed": deed or "", "object": obj or "", "clause": str(c.get("clause") or ""),
            "place": here or "", "reader": bool(reader), "thought": thought,
            "thought_sha": hashlib.sha1(thought.encode("utf-8")).hexdigest()[:14]}


# ── the rows (pure: everything they read is handed in, so the replay runs the same code) ────────────────────────
def build_before(fam, deed, obj, cand, thought, cycle_id, here, reader=False, now=None, rows=None, held=None,
                 items=None) -> dict | None:
    fam, deed, obj = str(fam or ""), str(deed or ""), str(obj or "")
    if not fam or fam in NO_QUESTIONS:
        return None
    now = time.time() if now is None else float(now)
    rows = _earlier(rows or [], now)
    row = _base("hand_act_before", fam, deed, obj, cand, thought, cycle_id, here, reader, now)
    aid, about = row["act_id"], words(f"{deed} {obj}")
    last = last_same(rows, fam, here)
    since = since_about(rows, float(last["ts"]), fam, about) if last else []
    qs = [_q("before", "why", BEFORE[0][1].format(deed=deed or "do this"), aid, "own_thought", _held_items(held),
             answer_is_my_thought=True)]
    happen = ([_item(last, now, "last_answer_same_hand_here")] if last else []) + [_item(r, now, "deed_since") for r in since]
    qs.append(_q("before", "what_will_happen", BEFORE[1][1], aid, "deed_record", happen,
                 unmet_earlier_answer=bool(last and _is_refusal(last.get("answer") or "") and not since)))
    lacking = [r for r in reversed(rows) if _same_hand(r.get("hand"), fam) and _is_refusal(r.get("answer") or "")][:1]
    qs.append(_q("before", "need_where", BEFORE[2][1], aid, "deed_record+item_recall",
                 [_item(r, now, "earlier_refusal_same_hand") for r in lacking] + _where_items(deed, obj, items, now)))
    qs.append(_q("before", "how_much", BEFORE[3][1], aid, "deed_record",
                 [_item(r, now, "last_look_at_named_thing") for r in percepts_of(rows, about)]))
    row["questions"] = qs
    return row


def build_after(fam, deed, obj, cand, thought, ans, why, cycle_id, here, reader=False, now=None, rows=None,
                outcome="", refusal_kind="", refusal_why="") -> dict | None:
    fam, deed, obj = str(fam or ""), str(deed or ""), str(obj or "")
    if not fam or fam in NO_QUESTIONS or outcome not in ("landed", "refused"):
        return None
    now = time.time() if now is None else float(now)
    rows = _earlier(rows or [], now)
    refused = outcome == "refused"
    row = _base("hand_act_after_refusal" if refused else "hand_act_after_success", fam, deed, obj, cand, thought,
                cycle_id, here, reader, now)
    aid, about, answer = row["act_id"], words(f"{deed} {obj}"), "" if ans is None else str(ans)
    row.update(outcome=outcome, world_answer=answer, refusal_kind=refusal_kind or "", refusal_why=refusal_why or "")
    last = last_same(rows, fam, here)
    row["same_answer_as_last_here"] = bool(last and answer and str(last.get("answer") or "") == answer)
    if refused:
        same = [r for r in reversed(rows) if _same_hand(r.get("hand"), fam) and answer
                and str(r.get("answer") or "") == answer][:3]
        since = since_about(rows, float(same[0]["ts"]), fam, about) if same else []
        other = [_item(r, now, "other_record_sharing_my_deed_words") for r in others_about(rows, fam, here, about)]
        qs = [_q("after", f, t, aid, "none", left_to_my_own_thought=True) for f, t in AFTER_REFUSAL[:2]]
        qs += [_q("after", f, t, aid, "deed_record", other) for f, t in AFTER_REFUSAL[2:5]]
        qs.append(_q("after", "met_before", AFTER_REFUSAL[5][1], aid, "deed_record",
                     [_item(r, now, "same_answer_before") for r in same] + [_item(r, now, "deed_since") for r in since],
                     met_since=bool(since)))
    else:
        qs = [_q("after", "what_changed", AFTER_SUCCESS[0][1], aid, "deed_record",
                 [_item(last, now, "last_answer_same_hand_here")] if last else []),
              _q("after", "what_learned", AFTER_SUCCESS[1][1], aid, "none", left_to_my_own_thought=True)]
    row["questions"] = qs
    return row


# ── the two call lines ──────────────────────────────────────────────────────────────────────────────────────────
def _write(row: dict) -> None:
    from core import profile, shadow_log
    shadow_log.append(profile.guard_path(_LOG), row)


def _note_cycle(cycle_id) -> None:
    c = cycle_id or ""
    if c != _last["cycle"]:
        _last["prev"], _last["cycle"] = _last["cycle"], c


def before(fam, deed, obj, cand, thought, cycle_id="", here="", reader=False) -> None:
    """core/dispatch.py, just before the hand fires. Record only; always None; never raises."""
    try:
        if not enabled() or not fam or fam in NO_QUESTIONS:
            return None
        _note_cycle(cycle_id)
        row = build_before(fam, deed, obj, cand, thought, cycle_id, here, reader, rows=deed_rows(),
                           held=_held_now(str(fam), str(obj or ""), str(thought or ""), cycle_id), items=_items_now())
        if row:
            _write(row)
    except Exception as exc:
        logger.debug("[act_questions] before failed (non-fatal): %s", exc)
    return None


def after(fam, deed, obj, cand, thought, ans, why="", cycle_id="", here="", reader=False) -> None:
    """core/dispatch.py, after the answer. A hand that did not take the words, or raised, is not an outcome of
    acting and gets no row. Record only; always None; never raises."""
    try:
        if not enabled() or not fam or fam in NO_QUESTIONS:
            return None
        from core import hand_outcome_affect_shadow as _hoa, hands as _h
        world_refusal = str((_h.WORLD_REFUSAL or {}).get("why") or "")
        outcome, kind = _hoa.read_outcome(ans, why, world_refusal)
        if not outcome:
            return None
        _note_cycle(cycle_id)
        row = build_after(fam, deed, obj, cand, thought, ans, why, cycle_id, here, reader, rows=deed_rows(),
                          outcome=outcome, refusal_kind=kind,
                          refusal_why=(world_refusal or str(why or "")) if outcome == "refused" else "")
        if row:
            _write(row)
    except Exception as exc:
        logger.debug("[act_questions] after failed (non-fatal): %s", exc)
    return None
