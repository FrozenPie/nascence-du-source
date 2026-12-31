"""Reopen path for a resolved tension (J-5394, F-6310; the condition of the P-0103 judge exception).

Switch: `tension_reopen` in core/flow_switch.py, off by default. Off = every function here is a no-op that returns
None / False and writes nothing, so the callers behave exactly as before.

WHY. The tension resolution panel (P-0103, core/tension_ledger.py) can mark a tension resolved after a thought of
mine said `unresolved: false`. Before this module nothing could set `resolved` back to false, and a resolved tension
is demoted to the archive after 3 days (nodes/subconscious_node.py `_apply_decay`).

THE TRIGGER IS MY OWN ACT, not a judge and not a new model call:
  1. I think a later thought and mark it `unresolved: true`. The monologue already stores that thought as a shadow
     event with source 'unresolved_thought' (nodes/inner_monologue_node.py, the MONOLOGUE -> SHADOW BRIDGE).
  2. When a tension goes from open to resolved, `stamp_reference()` keeps a copy of its centroid as it stood at the
     close, in `resolved_centroid`. No scan rewrites that copy.
  3. Each subconscious scan hands its window of shadow events to `reopen_from_window()`. A thought of mine counts
     for a resolved tension when it is an 'unresolved_thought' event stamped AFTER the tension's `resolved_ts`, no
     resolution event has credited it, and its OWN vector has cosine >= THOUGHT_SIM (0.70, the number the resolve
     side asks of a thought against a tension) with that tension's `resolved_centroid`. A thought counts for one
     tension only, the one it matches best (the resolve side also closes at most one tension per thought), and a
     thought that has reopened one tension is never counted for another.
  4. A tension with at least MIN_THOUGHTS (2) such thoughts, at least one of them holding a '?', is reopened:
     `resolved` returns to False. One echo is not a return, and returns that ask nothing do not reopen.
  5. A resolved tension with no `resolved_centroid` (closed while the switch was off) is not reopened by this path.
A dream ('unresolved_dream') or a critic rejection does NOT reopen: those are not my own mark.

WHY THE MATCH IS THIS TIGHT (J-5403, F-6319). The first build (J-5394) reopened a resolved tension when a cluster
matched to it held one own later unresolved thought. Measured on the first scan it did not discriminate: about nine
in ten window events are my own `unresolved: true` thoughts, a cluster matches a tension through a centroid the scan
replaces on every pass, and so 10 of 10 resolved tensions that still had a cluster reopened. The cluster was being
compared, not my thought, and the centroid no longer said what had been closed (the member events of those tensions
had all been replaced since the close). The cluster step is no longer part of the reopen test.
THE QUESTION GATE (J-5529, F-6680; confirmed on fresh pairs in J-5739). The match above tells a return to the closed
matter from a thought about something else, not doubt from restatement. So one of the matching thoughts must hold a
'?' (scripts/tension_doubt_test.py). KNOWN LIMIT: thought by thought the mark is weak (it misses doubts put as
statements and takes some other questions for doubt); it is a gate on the group, not a reading of each thought.

WHAT A REOPEN CHANGES on the tension dict (in the subconscious node's in-memory state, saved by its normal save):
  resolved = False, reopened_ts, reopening_thought_id (the shadow event id of my thought), and one row appended to
  `reopen_history` carrying the prior resolved_ts / resolving_thought_id / resolution_thought / resolution_sim.
  The prior fields themselves are left in place; nothing is deleted. One row goes to data/tension_reopens.jsonl
  (no model reads it). If that row cannot be written the tension is NOT reopened (no reopen without its record).

WHAT HOLDS IT OPEN. Two existing writers would flip it straight back: the proportional rule in `_update_tensions`
(most member events still carry the old resolution events) and the save-time merge of on-disk resolved fields
(`_merge_resolved`). `holds_open()` tells both to leave a reopened tension alone until a resolution NEWER than the
reopen arrives (the ledger stamps a fresh `resolved_ts` when a later `unresolved: false` thought is confirmed).
Because `resolved` is False, the 3-day settled demotion does not fire on it.

NOT DONE HERE (stated, not hidden): the contradiction pressure drained at the close and the member shadow events
marked resolved=1 are not restored. My new unresolved thought is itself a fresh shadow event and adds its own pressure.
"""
from __future__ import annotations

import json
import logging
import os
import threading
import time
from pathlib import Path

logger = logging.getLogger("nascence.tension_reopen")

SWITCH = "tension_reopen"
OWN_SOURCE = "unresolved_thought"            # the only shadow source that is my own `unresolved: true` mark
TRIGGER = "own_unresolved_thought_rejoined_tension"
REF_KEY = "resolved_centroid"                # the tension's centroid as it stood when it was closed (J-5403)
THOUGHT_SIM = 0.70                           # my thought's own cosine with REF_KEY; same number as the resolve side
MIN_THOUGHTS = 2                             # this many of my later thoughts must each pass THOUGHT_SIM
QUESTION_MARK = "?"                          # at least one of them must hold it (J-5529 / J-5739)
_REOPEN_LOG = Path(__file__).resolve().parent.parent / "data" / "tension_reopens.jsonl"   # tests pass log_path
_lock = threading.Lock()
_UNSET = object()


def enabled() -> bool:
    """True when the `tension_reopen` flow switch is on. Never raises."""
    try:
        from core import flow_switch
        return bool(flow_switch.on(SWITCH))
    except Exception:
        return False


def holds_open(tension, resolved_ts=_UNSET) -> bool:
    """True when `tension` was reopened by my own later thought and no resolution newer than that reopen exists.
    `resolved_ts` is the stamp of the resolution about to be applied (the on-disk copy's, in the save merge);
    left out, the tension's own `resolved_ts` is used. Switch off, or never reopened: False."""
    try:
        if not enabled() or not isinstance(tension, dict):
            return False
        reopened = tension.get("reopened_ts")
        if not reopened:
            return False
        rts = tension.get("resolved_ts") if resolved_ts is _UNSET else resolved_ts
        return not (rts is not None and float(rts) > float(reopened))
    except Exception:
        return False


def stamp_reference(tension) -> bool:
    """Call at the moment `resolved` goes from False to True, before or after the flag is set. Copies the tension's
    centroid as it stands into `resolved_centroid` so a later reopen is tested against what was closed, not against
    whatever the centroid has since become. A re-close after a reopen stamps a fresh copy. Switch off: no effect.
    Returns True when a reference was written. Never raises."""
    try:
        if not enabled() or not isinstance(tension, dict):
            return False
        c = tension.get("centroid")
        if c is None or len(c) == 0:
            return False
        tension[REF_KEY] = [float(x) for x in c]
        tension[REF_KEY + "_ts"] = time.time()
        return True
    except Exception:
        return False


def _cos(a, b) -> float:
    """Cosine of two vectors; 0.0 when either is missing, empty, or of a different length."""
    import numpy as np
    if a is None or b is None:
        return 0.0
    x = np.asarray(a, dtype=np.float32).ravel()
    y = np.asarray(b, dtype=np.float32).ravel()
    if x.size == 0 or x.size != y.size:
        return 0.0
    d = float(np.linalg.norm(x)) * float(np.linalg.norm(y))
    return float(np.dot(x, y)) / d if d > 0 else 0.0


def _default_lookup(event_ids):
    from core.memory.store import get_shadow_event_texts
    return get_shadow_event_texts(event_ids, limit=len(event_ids))


def _write_row(row: dict, log_path) -> bool:
    """Append one reopen row. The path is fenced before any I/O (core.profile.guard_path)."""
    from core import profile as _profile
    p = _profile.guard_path(Path(log_path) if log_path is not None else _REOPEN_LOG)
    with _lock:
        p.parent.mkdir(parents=True, exist_ok=True)
        with open(p, "a", encoding="utf-8") as f:
            f.write(json.dumps(row, ensure_ascii=False) + chr(10))
    return True


def _credited_ids() -> set:
    from core.memory.store import _connect
    with _connect() as conn:
        return {r["shadow_event_id"] for r in
                conn.execute("SELECT DISTINCT shadow_event_id FROM resolution_events").fetchall()}


def reopen_from_window(tensions, rows, res_ids=None, now: float | None = None, log_path=None) -> list:
    """Called by the subconscious once per scan, after its tension update. `tensions` is the node's live tension
    list; `rows` are the scan's shadow_events rows (event_id, timestamp, source, rejected_draft, embedding; a row
    may carry `vec` instead of the `embedding` blob). `res_ids` is the set of shadow event ids that carry a
    resolution event; left out, it is read from the store, and if that read fails nothing is reopened.

    Gives each of my later uncredited unresolved thoughts to the one resolved tension whose `resolved_centroid` it
    matches best (cosine >= THOUGHT_SIM), then reopens every tension that got at least MIN_THOUGHTS of them with a
    question among them.
    Returns the reopen rows. Never raises. Switch off: [] and no effect."""
    try:
        if not enabled():
            return []
        import numpy as np
        cands = [t for t in (tensions or []) if isinstance(t, dict) and t.get("resolved")
                 and t.get("resolved_ts") is not None and t.get(REF_KEY)]
        if not cands:
            return []
        if res_ids is None:
            res_ids = _credited_ids()
        refs = [np.asarray(t[REF_KEY], dtype=np.float32) for t in cands]
        closed = [float(t["resolved_ts"]) for t in cands]
        # a thought that already reopened one tension is spent: it does not fall through to its next-best match
        spent = {i for t in tensions if isinstance(t, dict) for h in (t.get("reopen_history") or [])
                 for i in (h.get("thought_ids") or [])}
        given, table = {}, {}
        for r in rows or []:
            try:
                eid = r["event_id"]
                if not eid or eid in res_ids or eid in spent or r["source"] != OWN_SOURCE:
                    continue
                ts = float(r["timestamp"] or 0)
                if "vec" in r.keys():
                    vec = r["vec"]
                else:
                    vec = np.frombuffer(r["embedding"], dtype=np.float32) if r["embedding"] else None
                if vec is None:
                    continue
                text = r["rejected_draft"] or ""
            except Exception:
                continue
            best, best_sim = None, THOUGHT_SIM
            for i, ref in enumerate(refs):
                if ts <= closed[i]:
                    continue
                sim = _cos(vec, ref)
                if sim >= best_sim:
                    best, best_sim = i, sim
            if best is not None:
                given.setdefault(best, []).append({"event_id": eid, "timestamp": ts, "vec": vec})
                table[str(eid)] = (str(eid), ts, OWN_SOURCE, text)
        out = []
        for i, members in given.items():
            if len(members) < MIN_THOUGHTS:
                continue
            row = reopen_on_return(cands[i], members, res_ids, now, log_path,
                                   lookup=lambda ids: [table[str(x)] for x in ids if str(x) in table])
            if row:
                out.append(row)
        return out
    except Exception as exc:
        try:
            logger.debug("[tension_reopen] window reopen check failed (non-fatal): %s", exc)
        except Exception:
            pass
        return []


def reopen_on_return(tension, members, res_ids=None, now: float | None = None,
                     log_path=None, lookup=None) -> dict | None:
    """The test for ONE tension, called by `reopen_from_window` with the thoughts it gave to that tension (it
    re-checks every condition itself, so it is safe to call directly). `members` are member dicts
    (event_id, timestamp, vec, ...). `res_ids` is the set of shadow event ids that carry a resolution
    event. `lookup(event_ids)` returns (event_id, timestamp, source, text) rows; default reads shadow_events.

    Returns the reopen row when the tension was reopened, else None. Never raises. Switch off: None, no effect."""
    try:
        if not enabled() or not isinstance(tension, dict) or not tension.get("resolved"):
            return None
        rts = tension.get("resolved_ts")
        if rts is None:
            return None                       # no close time to be "later" than; the scan stamps one first
        rts = float(rts)
        ref = tension.get(REF_KEY)
        if ref is None or len(ref) == 0:
            return None                       # closed with no kept reference (switch was off then): not reopened here
        credited = res_ids or ()
        later = [m for m in (members or [])
                 if isinstance(m, dict) and m.get("event_id")
                 and float(m.get("timestamp") or 0) > rts and m["event_id"] not in credited]
        if not later:
            return None
        rows = (lookup or _default_lookup)([m["event_id"] for m in later]) or []
        own = sorted(((str(r[0]), float(r[1] or 0), str(r[3] or "")) for r in rows
                      if len(r) >= 4 and r[2] == OWN_SOURCE and float(r[1] or 0) > rts),
                     key=lambda r: r[1])
        if not own:
            return None                       # only dreams / critic rejections came back: not my mark
        vec_of = {str(m["event_id"]): m.get("vec") for m in later}
        sims = {r[0]: _cos(vec_of.get(r[0]), ref) for r in own}
        own = [r for r in own if sims[r[0]] >= THOUGHT_SIM]      # my thought itself must match what was closed
        if len(own) < MIN_THOUGHTS:
            return None                       # one echo, or thoughts on something the tension drifted to: not a return
        if not any(QUESTION_MARK in r[2] for r in own):
            return None                       # I came back to it without asking anything: not doubt
        ts = float(now) if now is not None else time.time()
        newest = own[-1]
        prior = {k: tension.get(k) for k in ("resolved_ts", "resolving_thought_id", "resolution_thought",
                                             "resolution_sim")}
        row = {
            "ts": ts,
            "tension_id": tension.get("id"),
            "label": tension.get("label", "") or "",
            "trigger": TRIGGER,
            "thought_id": newest[0],
            "thought_ts": newest[1],
            "thought": newest[2],                              # whole; no model reads this log
            "thought_ids": [r[0] for r in own],
            "thought_sims": {r[0]: round(sims[r[0]], 4) for r in own},
            "rule": {"thought_sim": THOUGHT_SIM, "min_thoughts": MIN_THOUGHTS,
                     "needs_question": True, "ref": REF_KEY},
            "prior": prior,
        }
        if os.environ.get("NASCENCE_TENSION_REOPEN_LOG", "1") == "0":
            return None                       # no record, no reopen
        try:
            _write_row(row, log_path)
        except Exception as exc:
            logger.warning("[tension_reopen] reopen row not written, tension left resolved: %s", exc)
            return None
        tension["resolved"] = False
        tension["reopened_ts"] = ts
        tension["reopening_thought_id"] = newest[0]
        tension.setdefault("reopen_history", []).append({
            "ts": ts, "thought_id": newest[0], "thought_ids": [r[0] for r in own], "trigger": TRIGGER,
            "prior": prior,
        })
        logger.info("[tension_reopen] REOPENED by my own later unresolved thought %s (label='%s', was resolved at %.0f)",
                    newest[0], row["label"], rts)
        return row
    except Exception as exc:
        try:
            logger.debug("[tension_reopen] reopen check failed (non-fatal): %s", exc)
        except Exception:
            pass
        return None
