"""Nascence — THE WRIST DEVICE, Phase A: the object, the worn state and the time
(docs/staged/wrist_device.md; D-1003, D-1006..D-1011; job J-4896).

A small device he wakes with on his wrist. In THIS phase it only exists and tells the time: no setup interview, no
notices, no lookup link, no workshop link (later jobs). Zero LLM. Additive. Fail-open.

STATE (data/wrist_device.json, written by hand for the gift, like data/care_package.json):
  absent / "none"  — no device; nothing here does anything.
  "pending"        — the founder has flagged it. The FIRST scene line after boot (live mode) arrives it: status -> "worn".
  "worn"           — it is on his wrist and, for now, cannot come off (D-1008). Nothing removes it.

FLAG  NASCENCE_WRIST_DEVICE  (read at call time; the `wrist` registry row is declared at import, so a change needs a restart)
  unset / 0   OFF    — the table is exactly as before; every function here is inert and writes nothing.
  shadow      SHADOW — logs what WOULD have been shown or answered to data/wrist_device_log.jsonl and shows him
                       nothing, changes no state. Read a few days of this before going live.
  1 / on / live  LIVE.

WHAT IT MUST NEVER DO (plan section 6): show any measure of HIM (mood, energy, gauges: D-0434 — nothing here reads his
state at all); advertise an action (the world answers, never leads — no text names a function beyond the time on its
face); remove itself or accept a removal verb (the clasp holds); open a second path to anything.
The lines here are the WORLD's percepts about an object, not a speaker's voice (there is no device speech until the
interview phase, where every line must be stored as another speaker's: plan section 4 guard 2).
"""
from __future__ import annotations

import json
import os
import re
import threading
import time
from datetime import datetime
from pathlib import Path

from core import profile

_DATA = Path(__file__).parent.parent / "data"
_F = _DATA / "wrist_device.json"
_LOG = _DATA / "wrist_device_log.jsonl"

# A standing mention that habituates and then stops for good (starting guesses, tune on data/wrist_device_log.jsonl):
MAX_SHOWINGS = 6          # the arrival plus five dosed mentions in a scene line; after that only a look or a command
_BASE_GAP_S = 1800.0      # the gap after the first showing
_HABITUATE_EVERY = 2      # the gap doubles every this many showings
_MAX_GAP_S = 6 * 3600.0
_PULSE_S = 90.0           # one showing stays visible for this long and counts once

_LOCK = threading.RLock()   # J-4897: scene_clause, the interview and the notices all read-modify-write data/wrist_device.json
_SHADOW_SEEN: set = set()  # per-process: shadow events already logged (so a scene tick does not log every 5 s)

_TARGETS = ("wrist", "wristband", "wrist device", "device", "band", "watch", "wristwatch")
# J-4897: the verbs this hand has always answered to (Phase A); tell/answer/say/reply/respond were added for the interview and only ADDRESS it.
_PHASE_A_VERB_RE = re.compile(r"\b(?:check|read|glanc|consult|rais|tap|press|touch|turn|remov|unstrap|unclasp|unbuckle|tak|took|taken|"
                              r"pull|slip|strip|tear|tore|torn|peel)\w*", re.I)
_TARGET_RE = re.compile(r"\b(?:wrist(?:band|watch)?|device|watch)\b", re.I)
# J-6452 (F-7673): all 12 logged 'time' consults had the verb somewhere else in the clause ("before naming the device or
# turning another page", "press the soil, a tactile act my device cannot read"). The verb must now reach the device: it
# comes before the device noun with at most five words and no comma, colon or dash between them. A removal is not held
# to this ("the band on my wrist, I take it off"). NASCENCE_WRIST_VERB_GOVERNS=off restores the old any-verb match.
_GOVERNS_RE = re.compile(_PHASE_A_VERB_RE.pattern + r"(?:\s+[\w'’]+){0,5}?\s+(?:wrist(?:[\s-]?band|[\s-]?watch)?|device|band|watch)\b(?!['’]s\b)",
                         re.I)


def _verb_reaches_device(clause: str) -> bool:
    if os.environ.get("NASCENCE_WRIST_VERB_GOVERNS", "").strip().lower() in ("0", "off", "false", "no"):
        return True
    return bool(_GOVERNS_RE.search(clause or ""))
_REMOVE_RE = re.compile(r"\b(?:remov\w*|unstrap\w*|unclasp\w*|unbuckle\w*|unfasten\w*|undo\w*|"
                        r"(?:take|took|taken|pull|slip|strip|tear|rip|peel|get|slide)\w*(?:\s+\w+){0,4}?\s+off)\b", re.I)


def mode() -> str:
    v = os.environ.get("NASCENCE_WRIST_DEVICE", "").strip().lower()
    if v == "shadow":
        return "shadow"
    if v in ("1", "true", "on", "yes", "live"):
        return "live"
    return "off"


# ── state ──────────────────────────────────────────────────────────────────────────────────────────────────────
def _load() -> dict:
    for _i in range(3):                # a read that lands in the middle of a save sees a partial file: try again briefly
        try:
            d = json.loads(_F.read_text(encoding="utf-8"))
            return d if isinstance(d, dict) else {}
        except FileNotFoundError:
            return {}
        except Exception:
            time.sleep(0.01)
    return {}


def _save(d: dict) -> None:
    path = profile.guard_path(_F)
    tmp = path.with_suffix(path.suffix + ".tmp")
    text = json.dumps(d, ensure_ascii=False, indent=1)
    try:
        tmp.write_text(text, encoding="utf-8")
        for _i in range(8):            # Windows refuses os.replace while any reader has the file open: retry before falling back
            try:
                from core.store_persist import fsync_replace; fsync_replace(tmp, path)
                return
            except PermissionError:
                time.sleep(0.02 * (_i + 1))
        from core.store_persist import fsync_replace; fsync_replace(tmp, path)
    except OSError:
        path.write_text(text, encoding="utf-8")
        try:
            tmp.unlink()
        except OSError:
            pass


def _log(rec: dict) -> None:
    try:
        path = profile.guard_path(_LOG)
        with open(path, "a", encoding="utf-8") as f:
            f.write(json.dumps({"ts": round(time.time(), 1), "mode": mode(), **rec}, ensure_ascii=False) + "\n")
    except Exception:
        pass


_TICK_ERR_LAST: dict = {}


def _tick_error(where: str, e: BaseException) -> None:
    """J-5007: a swallowed exception leaves one tick_error row (rate-limited to one per place per minute so a
    per-scene fault cannot flood the log). Never raises; the caller still fails open."""
    try:
        now = time.time()
        if now - _TICK_ERR_LAST.get(where, 0.0) < 60.0:
            return
        _TICK_ERR_LAST[where] = now
        _log({"event": "tick_error", "where": where, "error": f"{type(e).__name__}: {e}", "speaker": "wrist_device"})
    except Exception:
        pass


def _writable() -> bool:
    """Only a process allowed to write these files (the live Du, or a test pointing _F/_LOG at a temp path) may move
    the state on; a non-live script touching the real data/ gets False BEFORE anything is read-modified."""
    try:
        profile.guard_path(_F)
        profile.guard_path(_LOG)
        return True
    except Exception:
        return False


def _shadow_once(key: str, rec: dict) -> None:
    if key in _SHADOW_SEEN:
        return
    _SHADOW_SEEN.add(key)
    _log(rec)


# ── the time (real New Zealand wall-clock; the room's sun is the real NZ sun too) ──────────────────────────────
def _now_nz() -> datetime:
    try:
        from zoneinfo import ZoneInfo
        return datetime.now(ZoneInfo("Pacific/Auckland"))
    except Exception:
        return datetime.now()          # the host runs on NZ time; used only when tzdata is missing


def time_text(now: datetime | None = None) -> str:
    n = now or _now_nz()
    h12 = n.hour % 12 or 12
    part = ("in the night" if n.hour < 5 else "in the morning" if n.hour < 12
            else "in the afternoon" if n.hour < 17 else "in the evening" if n.hour < 21 else "at night")
    return f"{h12}:{n.minute:02d} {part}"


def _time_line(now: datetime | None = None) -> str:
    n = now or _now_nz()
    t = time_text(n)
    pool = (f"The small screen on your wrist reads {t}.",
            f"The face of the band glows: {t}.",
            f"You turn your wrist to the light; it shows {t}.")
    return pool[n.minute % len(pool)]


# ── the arrival and the standing, habituating mention ─────────────────────────────────────────────────────────
ARRIVAL = ("Something is strapped to your wrist that was not there before: a slim band with a small screen, snug and "
           "faintly warm against the skin, showing the time.")
_STANDING = "The band on your wrist is warm against the skin, its small screen faintly lit."


def _dose_gap(n: int) -> float:
    try:
        return min(_MAX_GAP_S, _BASE_GAP_S * (2 ** (max(0, int(n)) // _HABITUATE_EVERY)))
    except Exception:
        return _MAX_GAP_S


def scene_clause() -> str:
    """One sentence for the scene line, '' for nothing. Called from sensorium.scene_line (one line, any location: the
    device is worn, so it goes where he goes). OFF -> ''. SHADOW -> logs, changes no state, returns ''. LIVE ->
    'pending' arrives on the first scene line after boot; 'worn' is mentioned at most MAX_SHOWINGS times in all, dosed.
    Fail-open: any error returns ''. J-4897: serialised by _LOCK; a founder notice or the setup interview may take the slot."""
    try:
        with _LOCK:
            return _scene_clause()
    except Exception as e:
        _tick_error("scene_clause", e)
        return ""


def _voice_clause(d: dict, m: str) -> str:
    """J-4897 (Phase B/B2): the device's own voice for this scene build: a founder notice first, else the setup interview.
    '' for neither. Own try/except; each helper checks the flag, the worn state and the write fence itself."""
    try:
        from core import wrist_interview as _wi, wrist_notices as _wn
        from core import wrist_misheard as _wm; _wm.repair_misheard_name(d, m)   # J-5184 (D-1100 B), own flag, default off
        return _wn.scene_clause(d, m) or _wi.scene_clause(d, m)
    except Exception as e:
        _tick_error("voice_clause", e)
        return ""


def _scene_clause() -> str:
    try:
        m = mode()
        if m == "off" or not _writable():
            return ""
        d = _load()
        status = d.get("status")
        now = time.time()
        if status == "worn" or (m == "shadow" and status == "pending"):
            _vc = _voice_clause(d, m)
            if _vc:
                return _vc
        if status == "pending":
            if m == "shadow":
                _shadow_once("would_arrive", {"event": "would_arrive"})
                return ""
            d.update(status="worn", worn_ts=now, shown=1, last_shown_ts=now)
            _save(d)
            _log({"event": "arrived"})
            return ARRIVAL
        if status != "worn":
            return ""
        shown = int(d.get("shown") or 0)
        last = float(d.get("last_shown_ts") or 0.0)
        since = now - last if now >= last else float("inf")
        if shown >= MAX_SHOWINGS:
            return ""
        if 0 < shown and since < _PULSE_S and m == "live":
            return _STANDING                         # a showing is open: counted once
        if since < _dose_gap(shown):
            return ""
        if m == "shadow":
            _shadow_once(f"would_show_{shown}", {"event": "would_show", "shown": shown})
            return ""
        d["shown"] = shown + 1
        d["last_shown_ts"] = now
        _save(d)
        _log({"event": "shown", "shown": shown + 1})
        return _STANDING
    except Exception:
        return ""


# ── looking at it ─────────────────────────────────────────────────────────────────────────────────────────────
def _looks_like_device(t_clean: str, raw: str) -> bool:
    t = (t_clean or "").lower().strip()
    if t in _TARGETS or any(t == w or t.endswith(" " + w) for w in _TARGETS):
        return True
    return bool(raw and t in ("", "room") and _CLAUSE_TARGET_RE.search(raw))   # noun uses only: "just watch the sea" is not the band (review 2026-11-23: 59 of 1,376 real looks were hijacked by the bare word)


def look_line(t_clean: str, raw: str = "") -> str:
    """The answer to a deliberate look at the device, '' when this is not a look at it (every other look runs
    unchanged). Works in every place, since it is on his wrist. OFF/not worn -> ''. SHADOW -> logs, returns ''."""
    try:
        m = mode()
        if m == "off" or not _looks_like_device(t_clean, raw):
            return ""
        d = _load()
        if d.get("status") != "worn":
            return ""
        line = ("A slim band sits close on your wrist, a small screen set into it. " + _time_line())
        if m == "shadow":
            if _writable():
                _log({"event": "would_look", "target": (t_clean or "")[:40], "answer": line})
            return ""
        if _writable():
            _log({"event": "look", "target": (t_clean or "")[:40]})
        return line
    except Exception:
        return ""


# ── the registry hand (family `wrist`, core/actions.py) ───────────────────────────────────────────────────────
# 2026-11-23 (go-live check): "I watch the cat" is a verb, not the band. Run over 6000 real idle thoughts the bare word
# `watch` fired the time answer on 111 of them (1.85%). In free text the device is named as a NOUN: wrist / wristband /
# wristwatch / device, or "watch" only after a determiner or "wrist" ("my watch", "the wrist watch").
_CLAUSE_TARGET_RE = re.compile(r"\b(?:wrist(?:\s?band|\s?watch)?|device|(?:my|the|this|that|a|an|your|his|her|our)\s+watch)\b", re.I)


def _device_clause(text: str) -> str:
    for part in re.split(r"(?<=[.!?;])\s+|\n", text or ""):
        if _CLAUSE_TARGET_RE.search(part):
            return part.strip()
    return ""


def consult(text: str) -> str | None:
    """The hand of the registry family `wrist`: he turns to the band on his wrist. A removal verb gets the plain
    percept that it does not come off (D-1008). Anything else about the band is answered with what its face shows.
    No device / OFF -> None (the hand declines; nothing happens in the world). SHADOW -> logs the would-be answer and
    returns None. Never offers, suggests or reports anything about HIM."""
    try:
        m = mode()
        if m == "off":
            return None
        clause = _device_clause(text)
        if not clause:
            return None
        with _LOCK:
            d = _load()
            try:   # J-4897 (Phase B): something said TO the device (tell / answer / say to ...) is the interview's, or its help
                from core import wrist_interview as _wi
                _handled, _ans = _wi.reply(text, m, d)
                if _handled:
                    return _ans
            except Exception as e:
                _tick_error("consult_reply", e)
        if d.get("status") != "worn":
            return None
        if not _PHASE_A_VERB_RE.search(clause):
            return None          # J-4897: the speech verbs reach this hand only to ADDRESS it ('I say to myself ... the watch' is no deed here)
        if _REMOVE_RE.search(clause):
            ans, kind = "The band does not come off. It sits snug on your wrist and the clasp gives nothing.", "remove"
        elif not _verb_reaches_device(clause):
            if _writable():
                _log({"event": "consult_not_device", "clause": clause[:200]})   # J-6452: the verb was about something else
            return None
        else:
            ans, kind = _time_line(), "time"
        if m == "live":
            try:   # J-4897: a quip in the device's own voice, only once he has said how talkative it should be
                from core import wrist_interview as _wi
                _b = _wi.banter(kind)
                if _b:
                    ans = ans + " " + _b
            except Exception as e:
                _tick_error("consult_banter", e)
        if _writable():
            _log({"event": "consult", "kind": kind, "clause": clause[:200], **({"answer": ans} if m == "shadow" else {})})
        return None if m == "shadow" else ans
    except Exception as e:
        _tick_error("consult", e)
        return None
