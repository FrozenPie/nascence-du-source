"""A follow-line return over several idle sittings, every ground whole (J-5597, D-1290, switch `return_sittings`).

A return with 12 whole grounds runs 20k to 26k characters (F-6509). Here its sections (core.follow_line.render_items)
are packed, in order and each WHOLE, into sittings of about SITTING_CHARS; a section longer than that sits alone.
Nothing is cut, dropped, selected or summarised. Every sitting opens with the same head (his own question) and says
which sitting it is; only the last carries the closing question and the `settled` field.

The rule that keeps a ground from being lost: the record STAYS on the waiting list until he has met every sitting. A
sitting counts as met only when its tick made a thought (follow_line.settle_later). So:
  empty thought, model failure, capstone, cancelled tick, any other early return -> the same sitting is offered again;
  restart -> the list and the count of sittings met are on disk (data/follow_line_pending.json), he goes on from there;
  switch turned off mid-way -> the next tick is given the whole return at once, as before the switch;
  no sitting met for LINE_TTL_S -> the usual expiry: the WHOLE return becomes the question's frontier finding.
A started return goes before every other waiting one and is the last the cap would push out.

core.follow_line calls pick / offer / met / age_from; every one is a no-op for a record that was never split.
"""
from __future__ import annotations

import logging

from core import follow_line as _fl
from core import prompt_lines as _plines   # sitting notes (J-6255)
from core import profile

logger = logging.getLogger("nascence.idle_thought.follow_sittings")

SWITCH = "return_sittings"
SITTING_CHARS = 8000          # packing target for the sections after the head; never a cut


def on() -> bool:
    return _fl._flow_on(SWITCH)


def pack(sections: list, budget: int) -> list:
    """Consecutive groups of whole sections; a group closes before the section that would take it past `budget`."""
    groups, cur, size = [], [], 0
    for s in sections:
        if cur and size + len(s) + 1 > budget:
            groups.append(cur)
            cur, size = [], 0
        cur.append(s)
        size += len(s) + 1
    if cur:
        groups.append(cur)
    return groups


def split(rec: dict) -> list | None:
    """The sitting texts for one waiting record, or None when it fits one sitting (delivered as before). Also None
    when the sections no longer add up to the text that was rendered: then the whole text goes, never a rebuild."""
    ent = rec.get("ent") or {}
    items = [t for _, t in _fl.render_items(ent, rec.get("cargo") or {}, rec.get("judged") or {}) if t]
    close = _fl.closing_for(rec.get("cargo"))
    rebuilt = " ".join(items) + " " + close
    if _fl._fresh_text({"ent": ent, "text": rebuilt}) != _fl._fresh_text(rec):
        logger.warning("[follow_line] return sections differ from the rendered text: delivered whole in one sitting")
        return None
    groups = pack(items[1:], SITTING_CHARS)
    n = len(groups)
    if n < 2:
        return None
    parts = []
    for k, group in enumerate(groups, 1):
        note = (_plines.render("idle.follow.sitting.first", n=n) if k == 1 else
                _plines.render("idle.follow.sitting.last", n=n) if k == n else _plines.render("idle.follow.sitting.mid", k=k, n=n))
        parts.append(" ".join([items[0], note] + group + ([close] if k == n else [])))
    return parts


def _met_count(rec: dict) -> int:
    return int((rec.get("sittings") or {}).get("met") or 0)


def age_from(rec: dict) -> float:
    """What the TTL counts from: the last sitting he met, else when the return was placed."""
    return (rec.get("sittings") or {}).get("last_met") or rec["ts"]


def push_out_order(rec: dict) -> tuple:
    """Sort key for the cap: unstarted first, then oldest."""
    return (_met_count(rec) > 0, rec["ts"])


def pick(pending: dict) -> str:
    """Which waiting return this tick gets: a started one first, else the oldest."""
    started = [k for k, v in pending.items() if _met_count(v)] if on() else []
    return min(started or pending, key=lambda k: pending[k]["ts"])


def offer(q_id: str, rec: dict) -> dict | None:
    """The delivery for this tick, the record left on the waiting list. None = not a many-sitting return (or the
    switch is off): the caller delivers it the old way."""
    if not on():
        return None
    try:
        s = rec.get("sittings")
        if not s:
            parts = split(rec)
            if not parts:
                return None
            s = rec["sittings"] = {"parts": parts, "met": 0, "last_met": None}
        n, k = len(s["parts"]), s["met"]
        if k >= n:
            return None
        s["offered"] = True
        ent = rec.get("ent") or {}
        text = _fl._fresh_text({"ent": ent, "text": s["parts"][k]})
        more = k < n - 1
        stop = "delivered_part" if more else "delivered"
        if not more:
            _fl._set_line(q_id, state="delivered", delivered=_fl._now())
            _fl._publish(q_id, ent.get("kind", "question"), ent.get("source", ""), ent.get("slot", ""), "delivered",
                         (rec.get("cargo") or {}).get("status", "undetermined"))
        _fl._ride("monologue", "follow_line:return", "bucket", q_id, ent.get("kind", "question"),
                  ent.get("source", ""), ent.get("slot", ""), stop, f"sitting={k + 1}/{n}", len(text))
        _fl._pending_save()
        return {"q_id": q_id, "text": text, "source": ent.get("source", ""), "q": ent.get("q", ""), "more": more}
    except profile.NonLiveWriteError:
        raise
    except Exception as exc:
        logger.warning("[follow_line] sitting not offered (%s: %s)", type(exc).__name__, exc)
        return None


def met(q_id: str) -> bool:
    """He made a thought on a tick that carried a sitting. True = more sittings are owed, so nothing is settled yet.
    False = settle as usual (the last sitting, now moved to _DELIVERED, or a record that was never split)."""
    rec = _fl._PENDING.get(q_id)
    s = (rec or {}).get("sittings")
    if not s or not s.pop("offered", False):
        return False
    s["met"] += 1
    s["last_met"] = _fl._now()
    more = s["met"] < len(s["parts"])
    if not more:
        _fl._DELIVERED[q_id] = _fl._PENDING.pop(q_id)
    _fl._pending_save()
    return more
