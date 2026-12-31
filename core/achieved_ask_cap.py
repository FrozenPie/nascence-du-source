"""J-6269 / D-1565 (a, travis 2026-12-18): cap the achievement judge's asks per stand.

The D-0815 gate passes by repetition: a stand with no fulfilling deed is asked again for every new deed that shares words
with it (median 28 asks per stand; 816 queued items for 39 stands, queued faster than the night judge drains), and each ask
has a small chance of a false 'fulfilled'. The ruling: about CAP_DEEDS distinct deeds per stand, then stop asking until a
NEW deed origin shows up for that stand or WINDOW_S (168 hours) have passed since the stand's window opened.

`may_ask(stand_id, deed_key, origin, now)` is the one question the gate asks before it queues or fires a judge call. It
only gates NEW asks: a stand+deed already queued or judged is handled by the caller before this is reached. A deed that was
held back is NOT recorded as asked, so it can be asked later when the window reopens. Never raises; on any failure it
answers True (the old behaviour: ask), because the cap is a cost control and must not block a genuine stand.

Flag NASCENCE_ACHIEVED_ASK_CAP (default OFF): off = may_ask is always True and nothing is read or written.
State: <commitment_night>/ask_cap.json {stand_id: {"start": ts, "deeds": [keys], "origins": [origins]}}. Held-back counts are
logged on the same row ("held", last_held_ts) for the defeater (cap blocking a genuine stand)."""
from __future__ import annotations

import json
import logging
import os
import threading
import time
from pathlib import Path

logger = logging.getLogger("nascence.achieved_ask_cap")

CAP_DEEDS = 5
WINDOW_S = 168 * 3600.0
STATE_PATH = None           # None = <commitment_night>/ask_cap.json; a test sets a temp path
_lock = threading.Lock()


def enabled() -> bool:
    return os.environ.get("NASCENCE_ACHIEVED_ASK_CAP", "").strip().lower() in ("1", "true", "on", "live")


def _path() -> Path:
    if STATE_PATH is not None:
        return Path(STATE_PATH)
    from core import achieved_night
    return achieved_night.folder() / "ask_cap.json"


def _load(p: Path) -> dict:
    try:
        return json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}
    except Exception as exc:
        logger.warning("[achieved_ask_cap] state unreadable, starting empty (%s: %s)", type(exc).__name__, exc)
        return {}


def _save(p: Path, state: dict) -> None:
    from core import profile
    p = Path(profile.guard_path(p))
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_suffix(".tmp")
    tmp.write_text(json.dumps(state), encoding="utf-8")
    os.replace(tmp, p)


def release(stand_id: str, deed_key: str) -> None:
    """Forget an ask that was queued but never put to the judge (D-1726), freeing its slot. Never raises."""
    if not enabled():
        return
    try:
        with _lock:
            p = _path()
            state = _load(p)
            rec = state.get(stand_id)
            if rec and deed_key in rec.get("deeds", []):
                rec["deeds"].remove(deed_key)
                _save(p, state)
    except Exception as exc:
        if type(exc).__name__ == "NonLiveWriteError":
            raise
        logger.warning("[achieved_ask_cap] release failed (%s: %s)", type(exc).__name__, exc)


def may_ask(stand_id: str, deed_key: str, origin, now: float | None = None) -> bool:
    """True = ask the judge about this stand+deed (and it is recorded as asked). False = capped, hold the stand."""
    if not enabled():
        return True
    try:
        now = time.time() if now is None else now
        origin = str(origin or "")
        with _lock:
            p = _path()
            state = _load(p)
            rec = state.get(stand_id)
            if rec is None or now - float(rec.get("start", now)) >= WINDOW_S:
                rec = {"start": now, "deeds": [], "origins": [], "held": 0}
            if deed_key in rec["deeds"]:
                allowed = True
            elif len(rec["deeds"]) < CAP_DEEDS or (origin and origin not in rec["origins"]):
                allowed = True
                rec["deeds"].append(deed_key)
                if origin and origin not in rec["origins"]:
                    rec["origins"].append(origin)
            else:
                allowed = False
                rec["held"] = int(rec.get("held", 0)) + 1
                rec["last_held_ts"] = now
            state[stand_id] = rec
            _save(p, state)
            return allowed
    except Exception as exc:
        if type(exc).__name__ == "NonLiveWriteError":
            raise
        logger.warning("[achieved_ask_cap] failed, asking as before (%s: %s)", type(exc).__name__, exc)
        return True
