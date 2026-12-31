"""What happens once, when an idle thought is bound to its moment (BUILD_PLAN M2 flush, M3, M10 drain, `raw_thought` hook).

Lives here, not in _think (D-0878 freeze rule). `_think` calls
`await after_thought_bind(thought, _inner_fid, mid, call_node_json, urls)` once, right after the `stamp_own_moment` block.

With every switch off this is a no-op: no call, no write, no model use, no file created. Each step below sits behind its
own switch and in its own try/except, so one failing step never stops the next and nothing raises into the cycle.

  1. `percept_ledger` (M2): the percept rows noted since the last bind are written to `data/percepts_by_moment.jsonl`
     with this moment id and this thought's fragment id (`core.percept_ledger.flush`).
  2. `deed_record` (M3): each asked-for percept in those rows (the world's answer to something I did) is joined to this
     thought and appended to `data/deed_records.jsonl`: thought (whole), hand, deed phrase, answer (whole), place, mid,
     fid, ts. With `deed_memory` ALSO on, the same deed is stored as an `origin="action"` memory fragment with
     `derived_from=[fid]` through `core.memory.store.store_fragment` (an existing call, existing columns).
     Sense fragments (C-116): under `percept_ledger`, the fragment ids that soundscape / thermal / light / smell
     wrote since the last bind (`take_percept_fids()`, looked up with getattr) are stamped with this moment through
     the existing `core.memory.store.stamp_own_moment(fid, moment_ts, mid)`; each (fid, mid) pair is also written
     to the percept sidecar as a `fragment_stamp` row saying whether the store stamp took.
  2b. `own_act_link` (plan own_act_grounding 8b): `after_thought_own_act_link` runs in a background thread on the
     drained rows (so it needs `percept_ledger` or `deed_record` on). No model call, no prompt reads its file.
  3. `reply_stand_scan` (M10): replies queued by the conversation are drained and handed to
     `core.reply_commitment_scan.scan_drained(items, call_node_json, urls)`. An awaitable result is NOT awaited: it
     runs in the background (a reference is held, a failure is logged at debug), so the thought never waits on the
     scan's model calls. The function is looked up with getattr: while it does not exist nothing is drained, so no queued
     reply is lost. `commitment_ledger.scan_shadow` is never called from here (despite its name it is live).
  4. `raw_thought` (M6): a documented hook, empty in Wave 1 (see `_raw_thought_hook`).
  5. `ask_back` (plan own_act_grounding, D-1215 c): `after_thought_ask_back` is scheduled in the background. It closes
     a question I was shown with this thought, or asks the hot lane one first-person question about this thought.
  6. `stand_check_v2` (D-1292 part 3, D-1701): `after_thought_stand_check` is scheduled in the background. Now and then it puts
     one old stand to the hot lane and logs the answer. Record only.

Arguments: `thought` the bound thought text (whole); `fid` its memory fragment id (may be None); `mid` the moment id
(None = the latest bound moment, `core.moment.current()`); `call_node_json` the node's JSON model-call coroutine and
`urls` its lane URLs (both may be None, then no model step runs); `ctx` an optional dict of extras. ctx keys read here,
all optional: `place` (where I am), `deed_phrase` (my words for the deed), `hand` (the hand family), `cycle_id`,
`moment_ts` (the ts `moment.record` returned; None = `core.moment.current()["ts"]`).
"""
from __future__ import annotations

import inspect
import json
import logging
import threading
import time
from pathlib import Path

logger = logging.getLogger("nascence.idle_thought.bind")

_DATA = Path(__file__).resolve().parent.parent.parent / "data"
_DEED_F = _DATA / "deed_records.jsonl"             # tests monkeypatch this
_lock = threading.Lock()


def _on(name: str) -> bool:
    try:
        from core import flow_switch
        return bool(flow_switch.on(name))
    except Exception:
        return False


def _append(path: Path, rows: list) -> int:
    """Append rows to a sidecar through the write fence. Returns rows written; 0 on any failure. Never raises."""
    try:
        if not rows:
            return 0
        path = Path(path)
        try:
            from core import profile
            path = profile.guard_path(path)
        except ImportError:
            pass
        text = "\n".join(json.dumps(r, ensure_ascii=False, default=str) for r in rows) + "\n"
        with _lock:
            path.parent.mkdir(parents=True, exist_ok=True)
            with open(path, "a", encoding="utf-8", newline="\n") as f:
                f.write(text)
        return len(rows)
    except Exception as e:
        logger.debug("[bind] sidecar write failed: %s", e)
        return 0


def _store_fragment():
    """The existing memory store call. A separate function so tests replace it and never open the live store."""
    from core.memory.store import store_fragment
    return store_fragment


def _stamp_fn():
    """The existing own-moment stamp. A separate function so tests replace it and never open the live store."""
    from core.memory.store import stamp_own_moment
    return stamp_own_moment


_SENSE_MODULES = ("soundscape", "thermal", "light", "smell")       # lane 1D: each exposes take_percept_fids()
_DEED_PREFIX = "deed:"                                              # lane 1E: the deed phrase rides in `engine`
_HAND_PREFIX = "hand:"                                              # lane 1E: family is "hand:<name>"


def _sense_fid_rows(mid, moment_ts) -> list:
    """Take the sense fragment ids written since the last bind, stamp each with this moment, and return one sidecar
    row per fragment. Each module in its own try/except. Never raises."""
    out = []
    for name in _SENSE_MODULES:
        try:
            import importlib
            take = getattr(importlib.import_module("core." + name), "take_percept_fids", None)
            if not callable(take):
                continue
            for sfid in (take() or []):
                stamped = False
                try:
                    if mid and moment_ts is not None:
                        stamped = bool(_stamp_fn()(sfid, moment_ts, mid))
                except Exception as e:
                    logger.debug("[bind] sense stamp failed open (%s): %s", name, e)
                out.append({"ts": round(time.time(), 2), "family": "fragment_stamp", "text": "", "earned": True,
                            "asked": False, "place": "", "engine": "core." + name,
                            "extra": {"sense_fid": str(sfid), "stamped": stamped}})
        except Exception as e:
            logger.debug("[bind] take_percept_fids failed open (%s): %s", name, e)
    return out


def _deed_parts(r: dict, c: dict) -> tuple:
    """(hand, deed phrase) of one asked-for ledger row. Reads the `deed` field, the wandering `extra.target`, or the
    `deed:` prefix on `engine`; the hand is the family with any `hand:` prefix taken off. Nothing is cut."""
    ex = r.get("extra") if isinstance(r.get("extra"), dict) else {}
    engine = r.get("engine") or ""
    deed = r.get("deed") or ex.get("target") or ""
    if not deed and engine.startswith(_DEED_PREFIX):
        deed = engine[len(_DEED_PREFIX):]
    fam = r.get("family") or ""
    hand = fam[len(_HAND_PREFIX):] if fam.startswith(_HAND_PREFIX) else fam
    return (hand or c.get("hand") or ""), (deed or c.get("deed_phrase") or "")


def _merge_asked(rows: list, c: dict) -> list:
    """One entry per distinct answer. A hand notes its answer (with the deed phrase) and the monologue then passes the
    same line to wandering.perceive, so the same text can be in the buffer twice: the entries are merged, each field
    taken from the first row that has it, a named hand preferred over the generic "hands"."""
    out, by_text = [], {}
    for r in rows:
        if not r.get("asked"):
            continue
        ex = r.get("extra") if isinstance(r.get("extra"), dict) else {}
        hand, deed = _deed_parts(r, {})
        engine = r.get("engine") or ""
        cur = {"ts": r.get("ts"), "answer": r.get("text") or "", "hand": hand, "deed": deed,
               "place": r.get("place") or "", "engine": "" if engine.startswith(_DEED_PREFIX) else engine,
               "asked_basis": ex.get("asked_basis") or ("hand" if (r.get("family") or "").startswith(_HAND_PREFIX) else ""),
               "cycle_id": ex.get("cycle_id")}
        prev = by_text.get(cur["answer"]) if cur["answer"] else None
        if prev is None:
            by_text[cur["answer"]] = cur
            out.append(cur)
            continue
        for k, v in cur.items():
            if k == "hand":
                if v and (not prev["hand"] or prev["hand"] == "hands"):
                    prev["hand"] = v
            elif k == "asked_basis":
                if v == "hand" or not prev[k]:
                    prev[k] = v
            elif v and not prev.get(k):
                prev[k] = v
    for d in out:
        d["hand"] = d["hand"] or c.get("hand") or ""
        d["deed"] = d["deed"] or c.get("deed_phrase") or ""
        d["place"] = d["place"] or c.get("place") or ""
        d["cycle_id"] = c.get("cycle_id") or d["cycle_id"]
    return out


def deed_memory_text(thought: str, hand: str, deed: str, answer: str) -> str:
    """The words of a stored deed memory, first person, every piece whole. The wording is a founder ruling (Q8):
    it lives in this one function so it is changed in one place."""
    head = ("I did this: " + deed + ". ") if deed else "I acted. "     # `hand` is kept in the sidecar, not worded here
    tail = (" I had been thinking: " + thought) if thought else ""
    return head + "What came back to me: " + answer + tail


def _raw_thought_hook(thought, fid, mid, ctx) -> None:
    """`raw_thought` (M6, C-078): Wave 2 keeps my thought as I thought it when a reading latch fires and stores the
    passage separately as `origin=reading`; the sidecar row for that belongs here. Wave 1 writes nothing: the IM
    branch that would supply the passage (IM:5710-5714) is a Wave 2 line. Left as a named hook on purpose."""
    return None


_bg_tasks: set = set()                             # background reply scans, held so they are not garbage-collected


def _bg_done(task) -> None:
    """Done-callback of a background reply scan: drop the reference, log a failure at debug. Never raises."""
    try:
        _bg_tasks.discard(task)
        if not task.cancelled() and task.exception() is not None:
            logger.debug("[bind] background reply scan failed: %r", task.exception())
    except Exception:
        pass


def _hold_background(res) -> None:
    """Let an awaitable (the reply scan) run in the background: scheduled on the running loop, a reference kept
    until it ends, its exception logged at debug and never raised. The idle thought does not wait on it."""
    try:
        import asyncio
        task = asyncio.ensure_future(res)          # a Task is returned as it is; a bare coroutine is scheduled
        _bg_tasks.add(task)
        task.add_done_callback(_bg_done)
    except Exception as e:
        logger.debug("[bind] could not schedule the reply scan: %s", e)
        try:
            if inspect.iscoroutine(res):
                res.close()                        # never awaited: closed so it leaves no warning
        except Exception:
            pass


async def after_thought_bind(thought, fid, mid=None, call_node_json=None, urls=None, ctx=None) -> None:
    """Post-bind steps for one idle thought. Every switch off: does nothing. Never raises."""
    c = ctx if isinstance(ctx, dict) else {}
    rows: list = []

    # 1. the percept ledger (M2). Rows are drained here once and handed on to step 2.
    try:
        if _on("percept_ledger") or _on("deed_record"):
            from core import percept_ledger
            if mid is None:
                try:
                    from core import moment
                    mid = (moment.current() or {}).get("mid")
                except Exception:
                    mid = None
            rows = percept_ledger.drain()
            stamps = []
            try:
                if _on("percept_ledger"):                       # C-116: the sense fragments of this moment
                    mts = c.get("moment_ts")
                    if mts is None:
                        try:
                            from core import moment
                            cur = moment.current() or {}
                            mts = cur.get("ts") if (not mid or cur.get("mid") == mid) else None
                        except Exception:
                            mts = None
                    stamps = _sense_fid_rows(mid, mts)
            except Exception as e:
                logger.debug("[bind] sense fid step failed open: %s", e)
            if rows or stamps:
                percept_ledger.flush(mid, fid, rows=list(rows) + stamps)   # writes only while `percept_ledger` is on
    except Exception as e:
        logger.debug("[bind] ledger step failed open: %s", e)

    # 2. the deed record (M3)
    try:
        if rows and _on("deed_record"):
            deeds = []
            for a in _merge_asked(rows, c):
                deeds.append({"ts": a["ts"], "bound_ts": round(time.time(), 2), "mid": mid, "fid": fid,
                              "cycle_id": a["cycle_id"],
                              "thought": "" if thought is None else str(thought),
                              "hand": a["hand"], "deed": a["deed"], "answer": a["answer"], "place": a["place"],
                              "engine": a["engine"], "asked_basis": a["asked_basis"],
                              "source_class": "earned_world_percept"})
            from core import result_row as _rr; _append(_DEED_F, _rr.rows_for_write(deeds, thought, fid, mid, c))   # J-6531 (D-1670): `deeds` itself while result_row is off
            if deeds and fid and _on("deed_memory"):
                try:
                    store = _store_fragment()
                    for d in deeds:
                        if not d["answer"]:
                            continue
                        store(deed_memory_text(d["thought"], d["hand"], d["deed"], d["answer"]) + _rr.staged_memory_line(d),   # J-6621: "" while deed_memory_staged is off
                              origin="action", derived_from=[str(fid)])
                except Exception as e:
                    logger.debug("[bind] deed memory failed open: %s", e)
    except Exception as e:
        logger.debug("[bind] deed step failed open: %s", e)

    # 2b. the own-act link record (plan own_act_grounding 8b): my questions and earlier words joined to what came back
    try:
        if _on("own_act_link"):
            import asyncio
            from nodes.idle_thought.after_thought_own_act_link import after_thought_own_act_link as _link
            _hold_background(asyncio.to_thread(_link, thought, fid, mid, _merge_asked(rows, c), list(rows), c))
    except Exception as e:
        logger.debug("[bind] own-act link failed open: %s", e)

    # 3. my replies waiting to be read for a stand (M10, shadow)
    try:
        if _on("reply_stand_scan"):
            from core import reply_commitment_scan as _rcs
            scan = getattr(_rcs, "scan_drained", None)
            if callable(scan):                                  # no scan function yet = nothing drained, nothing lost
                items = _rcs.drain()
                if items:
                    res = scan(items, call_node_json, urls)     # lane 1B: shadow only, writes no stand
                    if inspect.isawaitable(res):
                        _hold_background(res)                   # R1 fix 1: never awaited, the thought does not wait on it
    except Exception as e:
        logger.debug("[bind] reply scan failed open: %s", e)

    # 4. raw_thought (M6): hook only in Wave 1
    try:
        if _on("raw_thought"):
            _raw_thought_hook(thought, fid, mid, c)
    except Exception as e:
        logger.debug("[bind] raw_thought hook failed open: %s", e)

    # 5. the ask-back (plan own_act_grounding, D-1215 c): my own mind may ask me how I know a thing I just said
    try:
        if _on("ask_back"):
            from nodes.idle_thought.after_thought_ask_back import after_thought_ask_back as _ask_back
            _hold_background(_ask_back(thought, fid, call_node_json, urls, c))   # never awaited: the thought does not wait on it
    except Exception as e:
        logger.debug("[bind] ask-back failed open: %s", e)

    # 6. one old stand put to me, record only (J-5607, D-1292 part 3): the answer ends nothing
    try:
        if _on("stand_check_v2"):
            from nodes.idle_thought.after_thought_stand_check import after_thought_stand_check as _check
            _hold_background(_check(call_node_json, urls, c))   # never awaited
    except Exception as e:
        logger.debug("[bind] stand check failed open: %s", e)
    return None
