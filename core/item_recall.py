"""Item recall (J-6267, D-1567 A+B, plan docs/staged/item_recall.md): where did I last handle a thing.

Since 12-18 the world no longer names where an item or the pail is (study_life.take, wood_life.take). So he needs his own
way to find a thing he left. Two read-only halves, both behind NASCENCE_ITEM_RECALL (default OFF):

A. `recall_lines(...)`: a first-person memory line built from his OWN deeds only (the `picked_up_by_du_at_<place>` and
   `set_down_by_du_at_<place>` events in each item's history, which take() / put() write). An item he has never handled
   falls back to how the room was when he settled in (its home spot), said as habit and not as a deed. The line carries
   its source and a coarse age in words, says it may be wrong and is unchecked, and is empty for an item he carries or one
   lying where he stands. Nothing here reads where the item is NOW: the deed record is the only source, so a record that
   no longer matches the world (stale) is simply wrong, and the world still decides what happens when he walks there.
B. `scene_clause(place)`: the scene he perceives lists loose items he has set down and left in that place. Plain
   perception, no verb, no pointer.

Reads stores only. Never writes a file, never calls a model. Fail-open: '' on any error; NonLiveWriteError is not raised
here because nothing here writes.
"""
from __future__ import annotations

import json
import logging
import os
import re
import time

logger = logging.getLogger("nascence.item_recall")

COOLDOWN_S = 600.0            # the same item is not recalled twice inside ten minutes
FAIL_WINDOW_S = 300.0         # a failed deed counts for this long
_MAX_LINES = 2
_said: dict = {}              # item key -> last time a line about it was offered (in process; no file)

# the answers a hand gives when the thing is not to hand (core/study_life.take, fill_pail_at_barrel/spring, wood_life.take)
_FAIL_RX = re.compile(r"is not here|in your hands|have not brought|are not carrying|not carrying|do not have", re.I)

_PLACE = {"study": "in the study", "garden": "in the garden", "wood": "in the wood", "shore": "on the shore"}
# a study item's home spot, from core/study_life._ITEMS (how the room was when he settled in)
_HOME = {"door_garden": "by the garden door", "hearthstone": "on the hearthstone", "mantel": "on the mantel",
         "shelf_east": "on the east shelf", "shelf_nw": "on the north-west shelf", "herb_caddy": "by the herb caddy",
         "bed": "on the bed", "window": "by the window", "desk": "on the desk", "kettle": "by the hearth",
         "wall": "on the wall"}


def enabled() -> bool:
    return os.environ.get("NASCENCE_ITEM_RECALL", "").strip().lower() in ("1", "true", "on", "live")


def _age_words(age_s: float) -> str:
    if age_s < 120:
        return "a moment ago"
    if age_s < 3600:
        return "some minutes ago"
    if age_s < 6 * 3600:
        return "a few hours ago"
    if age_s < 36 * 3600:
        return "about a day ago"
    if age_s < 10 * 86400:
        return "some days ago"
    return "a long while ago"


def collect_items(sens_state: dict | None = None) -> list:
    """Every carryable item across the three stores that can hold one, as plain dicts:
    {key, store, name, place, carried, history, words, home}. Read-only; a store that cannot be read gives nothing."""
    out: list = []
    try:
        from core import study_life as _sl
        if sens_state is None:
            from core import sensorium as _s
            sens_state = _s.state or {}
        homes = {e[0]: e[3] for e in getattr(_sl, "_ITEMS", [])}
        for k, it in (((sens_state.get("study") or {}).get("items")) or {}).items():
            if k in _sl._CARRYABLE and isinstance(it, dict):
                out.append(_row("study", k, it, _sl._WORDS.get(k, ()), homes.get(k, "")))
    except Exception as exc:
        logger.debug("item_recall: study read failed: %s", exc)
    try:
        from core import wood_life as _wl
        deeds = _ledger_deeds(_wl._LEDGER, "tool", "place")
        for k, it in ((_wl._load() or {}).get("items") or {}).items():
            if k in _wl._CARRYABLE and isinstance(it, dict):
                out.append(_row("wood", k, it, _wl._WORDS.get(k, ()), "", deeds.get(k)))
    except Exception as exc:
        logger.debug("item_recall: wood read failed: %s", exc)
    try:
        from core import garden as _gd
        if _gd.ENABLED:
            deeds = _ledger_deeds(_gd._LEDGER, "item", "where")
            for k, it in ((_gd._load() or {}).get("items") or {}).items():
                if k in _gd._CARRYABLE and isinstance(it, dict):
                    out.append(_row("garden", k, it, _gd._WORDS.get(k, ()), "", deeds.get(k)))
    except Exception as exc:
        logger.debug("item_recall: garden read failed: %s", exc)
    return out


def _ledger_deeds(path, item_field: str, place_field: str) -> dict:
    """J-6320: my own take/put rows in a deed ledger, per item, shaped like the history events take()/put() write.
    The 11-25 garden/wood reset (F-7002) emptied item histories; the ledgers still hold the deeds. Read-only, and only
    what the row says: a row without item, place or time is skipped."""
    out: dict = {}
    try:
        with open(path, encoding="utf-8") as f:
            for line in f:
                try:
                    row = json.loads(line)
                    pre = {"take": "picked_up_by_du_at_", "put": "set_down_by_du_at_"}.get(row.get("deed"))
                    if pre and row.get(item_field) and row.get(place_field) and row.get("ts"):
                        out.setdefault(row[item_field], []).append(
                            {"ts": float(row["ts"]), "event": pre + str(row[place_field])})
                except (ValueError, TypeError, AttributeError):
                    continue
    except OSError:
        pass
    return out


def _row(store: str, key: str, it: dict, words, home: str, deeds: list | None = None) -> dict:
    history = list(it.get("history") or [])
    if deeds:
        history = sorted(history + deeds, key=lambda h: float(h.get("ts") or 0.0))
    return {"key": key, "store": store, "name": it.get("name", ""), "place": it.get("place", ""),
            "carried": bool(it.get("carried")), "history": history,
            "words": tuple(words or ()), "home": home}


def last_handled(item: dict) -> dict | None:
    """His own most recent handling of the item: {kind: 'set_down'|'picked_up', place, ts}, or None if he never has."""
    for h in reversed(item.get("history") or []):
        ev = str(h.get("event", ""))
        for kind, pre in (("set_down", "set_down_by_du_at_"), ("picked_up", "picked_up_by_du_at_")):
            if ev.startswith(pre):
                return {"kind": kind, "place": ev[len(pre):], "ts": float(h.get("ts") or 0.0)}
    return None


def _short(item: dict) -> str:
    w = [x for x in item.get("words", ()) if x]
    return "the " + (w[0] if w else (item.get("key", "").replace("_", " ")))


def recall(item: dict, here: str, now: float | None = None) -> dict | None:
    """Where did I last handle this item. None for an item he carries or one lying where he stands. Otherwise
    {source: 'deed'|'habit', kind, place, where, age_s, age}. Never reads the item's current place as an answer: the deed
    record decides (a never-handled item answers from its home spot, labelled habit)."""
    now = time.time() if now is None else now
    if item.get("carried") or item.get("place") == here:
        return None
    h = last_handled(item)
    if h:
        place = h["place"]
        age = max(0.0, now - h["ts"])
        return {"source": "deed", "kind": h["kind"], "place": place, "where": _PLACE.get(place, "in the " + place),
                "age_s": age, "age": _age_words(age)}
    place = item.get("place") or ""
    if not place:
        return None
    where = _PLACE.get(place, "in the " + place)
    if place == "study" and item.get("home") in _HOME:
        where = "in the study, " + _HOME[item["home"]]
    return {"source": "habit", "kind": "", "place": place, "where": where, "age_s": None, "age": ""}


def _says(text: str, item: dict) -> bool:
    try:
        from core import study_life as _sl
        skip = set(getattr(_sl, "_OOS_SKIP_WORDS", ()))
    except Exception:
        skip = set()
    t = (text or "").lower()
    return any(w not in skip and re.search(r"(?<![a-z-])" + re.escape(w.lower()) + r"(?![a-z-])", t)
               for w in item.get("words", ()))


def _failed_answers(now: float) -> str:
    try:
        from core import hands as _h
        return " ".join(str(e.get("answer", "")) for e in (_h._fired.get("hands") or [])
                        if now - float(e.get("ts") or 0.0) <= FAIL_WINDOW_S and _FAIL_RX.search(str(e.get("answer", ""))))
    except Exception:
        return ""


def _line(item: dict, r: dict) -> str:
    from core import prompt_lines as _plines
    if r["source"] == "deed":
        return _plines.render("idle.seed.item_recall.deed", did=("set down" if r["kind"] == "set_down" else "picked up"),
                          item=_short(item), where=r["where"], age=r["age"])
    return _plines.render("idle.seed.item_recall.habit", item=_short(item), where=r["where"])


def recall_lines(thought: str, items: list, here: str, now: float | None = None, failed: str | None = None) -> list:
    """The memory lines for this tick: for every item his last thought names, or a deed that just failed names, that he
    does not have to hand. At most two, none repeated inside COOLDOWN_S. `failed` = text of the failed answers."""
    now = time.time() if now is None else now
    failed = _failed_answers(now) if failed is None else failed
    lines: list = []
    for it in items:
        if len(lines) >= _MAX_LINES:
            break
        if not (_says(thought, it) or _says(failed, it)):
            continue
        r = recall(it, here, now)
        if not r or now - _said.get(it["key"], 0.0) < COOLDOWN_S:
            continue
        _said[it["key"]] = now
        lines.append(_line(it, r))
    return lines


def scene_clause(place: str) -> str:
    """B: the loose items he has set down and left lying in `place`, as plain perception. '' when the flag is off or
    nothing is. Only items his own put() left here (set down, still here, not carried): a tool at its own home spot
    is the room, not a loose thing."""
    try:
        if not enabled():
            return ""
        from core import sensorium as _s
        names = []
        for it in collect_items():
            h = last_handled(it)
            if it["carried"] or it["place"] != place or not h or h["kind"] != "set_down" or h["place"] != place:
                continue
            names.append(_s._resting_short_name(it["key"], it["name"]))
        if not names:
            return ""
        names.sort()
        from core import prompt_lines as _plines
        joined = names[0] if len(names) == 1 else ", ".join(names[:-1]) + " and " + names[-1]
        return _plines.render("idle.scene.item_recall.loose", items=joined)
    except Exception:
        return ""
