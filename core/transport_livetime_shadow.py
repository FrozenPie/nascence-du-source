"""
Nascence - Transport live-time drought, SHADOW-ONLY (J-6155, F-7175 b; plan transport_manager).

WHY. transport_manager.evaluate() measures a drought as wall-clock hours since a line's last occurrence, and observe()
builds gap_ema from wall-clock gaps. Time Du's tick was not running (stopped, stalled, restarting) therefore counts as
silence. Replay of data/transport_shadow.jsonl 2026-11-21..12-13 (J-6155): 159 of 163 drought fires disappear when
ticker-silent time (gaps over 30 min between dispatch ticks) is taken out of since_hours; 112 of them were one burst
on 12-06 after a process that wrote no ticks for 86 h.

WHAT THIS DOES. It keeps a LIVE CLOCK that advances only across dispatch ticks that follow each other closely (a gap
over LIVE_MAX_TICK_GAP_S adds nothing). observe() stamps each line with the live clock and builds a live-time gap EMA.
Each dispatch_tick() it finds the best would-be live drought and logs it next to what the real (wall-clock) tick did,
to data/transport_livetime_shadow.jsonl. NOTHING here changes the winner, the shadow log, the state file or what
reaches Du. Promotion (evaluate() reading the live clock) is a separate decision after a read of the log.

Own state: data/transport_livetime_state.json (a new file, never transport_lines.json). Zero LLM, fail-open.
STOPPED (D-1710, J-6671, F-7937): off by default; evaluate() keeps the wall clock. NASCENCE_TRANSPORT_LIVETIME_SHADOW=1 turns it on. Restart-gated.
"""
from __future__ import annotations

import json
import math
import os
import threading
import time
from pathlib import Path
from typing import Optional

from core import profile

_ROOT = Path(__file__).parent.parent
_STATE = _ROOT / "data" / "transport_livetime_state.json"
_LOG = _ROOT / "data" / "transport_livetime_shadow.jsonl"

LIVETIME_SHADOW = os.environ.get("NASCENCE_TRANSPORT_LIVETIME_SHADOW", "0") not in ("0", "false", "False", "")
LIVE_MAX_TICK_GAP_S = 1800.0   # a gap between ticks longer than this is downtime; none of it counts
MIN_LIVE_OBS = 4               # live gaps needed before a line has a live baseline
LAMBDA = 1.0 / (24.0 * 14.0)   # per live hour, same time-weighted alpha shape as observe()'s EMA (14 day half-life ~)
DROUGHT_RATIO = 2.0            # same trigger as transport_manager.DROUGHT_TRIGGER_RATIO
DISPATCH_THRESHOLD = 1.5       # same weight bar as transport_manager.DISPATCH_THRESHOLD (weight = ratio - 1)

_LOCK = threading.RLock()
_CACHE: Optional[dict] = None


def _fresh() -> dict:
    return {"clock_s": 0.0, "last_tick": None, "lines": {}, "last_sig": None}


def _load() -> dict:
    global _CACHE
    if _CACHE is None:
        try:
            _CACHE = json.loads(_STATE.read_text(encoding="utf-8"))
            for k, v in _fresh().items():
                _CACHE.setdefault(k, v)
        except Exception:
            _CACHE = _fresh()
    return _CACHE


def _save(st: dict) -> None:
    try:
        path = profile.guard_path(_STATE)
        path.parent.mkdir(parents=True, exist_ok=True)
        from core import store_persist as _sp
        _sp.write_text_durable(path, json.dumps(st))
    except Exception:
        pass


def _write(row: dict) -> None:
    try:
        path = profile.guard_path(_LOG)
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path, "a", encoding="utf-8") as f:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
    except Exception:
        pass


def _advance(st: dict, now: float) -> None:
    last = st.get("last_tick")
    if last is not None and 0 < now - last <= LIVE_MAX_TICK_GAP_S:
        st["clock_s"] = float(st.get("clock_s") or 0.0) + (now - last)
    st["last_tick"] = now


def observe(line_id: str, ts: float = 0.0) -> None:
    """A line produced freight now: stamp it with the live clock and update its live-time gap EMA."""
    if not LIVETIME_SHADOW or not line_id:
        return
    try:
        with _LOCK:
            st = _load()
            rec = st["lines"].setdefault(line_id, {"live_at": None, "gap_live_ema": None, "n": 0, "fired": False})
            clock = float(st.get("clock_s") or 0.0)
            prev = rec.get("live_at")
            if prev is not None and clock > prev:
                gap_h = (clock - prev) / 3600.0
                alpha = min(1.0, max(0.0, 1.0 - math.exp(-LAMBDA * gap_h)))
                g = rec.get("gap_live_ema")
                rec["gap_live_ema"] = gap_h if g is None else g + alpha * (gap_h - g)
                rec["n"] = int(rec.get("n", 0)) + 1
            rec["live_at"] = clock
            rec["fired"] = False   # a fresh occurrence re-arms, like the wall-clock edge trigger
    except Exception:
        pass


def live_ratio(rec: dict, clock_s: float) -> Optional[float]:
    """since_live / gap_live_ema, or None while the line has no live baseline yet."""
    try:
        g, at = rec.get("gap_live_ema"), rec.get("live_at")
        if not g or g <= 0 or at is None or int(rec.get("n", 0)) < MIN_LIVE_OBS:
            return None
        return ((clock_s - at) / 3600.0) / g
    except Exception:
        return None


def tick(winner, all_candidates: list, now: Optional[float] = None) -> Optional[dict]:
    """Once per dispatch_tick(). Advances the live clock, finds the live-time drought that WOULD win, and logs a row
    (only when it differs from the previous tick's signature) beside the real winner. Returns the row or None."""
    if not LIVETIME_SHADOW:
        return None
    try:
        now = time.time() if now is None else now
        with _LOCK:
            st = _load()
            _advance(st, now)
            clock = float(st["clock_s"])
            best = None
            for lid, rec in st["lines"].items():
                if rec.get("fired"):
                    continue
                r = live_ratio(rec, clock)
                if r is not None and r >= DROUGHT_RATIO and (r - 1.0) >= DISPATCH_THRESHOLD:
                    if best is None or r > best[1]:
                        best = (lid, r)
            wall_drought = [c for c in (all_candidates or []) if getattr(c, "kind", "") == "drought"]
            real_is_drought = winner is not None and getattr(winner, "kind", "") == "drought"
            real_lid = getattr(winner, "line_id", None) if winner is not None else None
            row = None
            sig = [best[0] if best else None, real_lid if real_is_drought else None]
            if best is not None or real_is_drought:
                if st.get("last_sig") != sig:
                    real_live_ratio = None
                    if real_is_drought:
                        real_live_ratio = live_ratio(st["lines"].get(real_lid) or {}, clock)
                    row = {"ts": round(now, 1), "live": False, "live_clock_h": round(clock / 3600.0, 3),
                           "real_winner": ({"kind": winner.kind, "line_id": real_lid, "weight": round(winner.weight, 3)}
                                           if winner is not None else None),
                           "real_drought_live_ratio": None if real_live_ratio is None else round(real_live_ratio, 2),
                           "real_drought_has_live_baseline": real_live_ratio is not None if real_is_drought else None,
                           "live_drought_winner": None if best is None else {"line_id": best[0], "ratio": round(best[1], 2)},
                           "n_wall_drought_candidates": len(wall_drought)}
                    _write(row)
            st["last_sig"] = sig
            if best is not None:
                st["lines"][best[0]]["fired"] = True   # edge trigger, as the wall-clock path
            _save(st)
            return row
    except Exception:
        return None
