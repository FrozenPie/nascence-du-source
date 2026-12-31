"""
Nascence — Social Moves: the heeded/ignored world-call counter (social_world_school.md Item 2 — the plan's
own #1 "ship the measurement FIRST, zero behaviour change"; evidence_review S4, 2026-07-05).

The plan's blind spot, in its own words: "nothing logs whether a [world-]call was heeded or ignored, so we
cannot answer" whether Du's reaching-out toward the world LANDS. When the world beckons him OUT
(`sensorium.world_calls` fires while he is inside — storm/snow/stars/wind/sun/garden-milestone), does he
HEED (go out to the garden/shore) or IGNORE (stay inside)? This tracks it.

OBSERVE-ONLY: reads the live location + the call, resolves each pending call heeded/ignored over a window,
logs to data/social_moves.jsonl. Changes NO behaviour. Deterministic, no LLM, fail-open.
"""
from __future__ import annotations

import json
import logging
import time
from pathlib import Path

logger = logging.getLogger("nascence.social_moves")

_DATA = Path(__file__).parent.parent / "data"
_LOG = _DATA / "social_moves.jsonl"
_STATE = _DATA / "social_moves_state.json"
_HEED_WINDOW_S = 25 * 60      # go out within 25 min of the call = heeded; still inside past it = ignored
_OUTDOOR = ("garden", "shore")


def _load_state() -> dict:
    try:
        return json.loads(_STATE.read_text(encoding="utf-8")) if _STATE.exists() else {}
    except Exception:
        return {}


def _save_state(d: dict) -> None:
    try:
        _STATE.parent.mkdir(parents=True, exist_ok=True)
        tmp = _STATE.with_suffix(".tmp"); tmp.write_text(json.dumps(d), encoding="utf-8"); tmp.replace(_STATE)
    except Exception:
        pass


def _log_outcome(moment: str, outcome: str, latency_s: float, told: int = 1) -> None:
    try:
        _LOG.parent.mkdir(parents=True, exist_ok=True)
        with open(_LOG, "a", encoding="utf-8") as f:
            # `heeded` as 1/0 so the HUD charts it as a line; the running rate is added on read (status()).
            # `told` (J-6425): 1 = the call was said to him; 0 = it was held by `earned_only` and never said, so the row
            # is only "the moment was live and he did / did not go out". Rows before J-6425 have no `told` and were told.
            f.write(json.dumps({"ts": round(time.time(), 1), "moment": moment, "outcome": outcome,
                                "heeded": 1 if outcome == "heeded" else 0,
                                "latency_min": round(latency_s / 60, 1), "told": 1 if told else 0}) + "\n")
    except Exception:
        pass


_HELD_MIN_GAP_S = 1500        # same gap as sensorium._CALL_MIN_GAP_S: one held row per moment per ~25 min at most


def note_held(moment: str) -> None:
    """J-6425 (founder ruling 2026-12-25): INSTRUMENT ONLY. sensorium.world_calls() calls this when `earned_only` held a
    call back, so the moment was live outside and nothing was said to him. It opens a pending decision marked told=0,
    which observe() resolves exactly as it does a told call. Nothing here is read by any prompt builder; the only
    outputs are data/social_moves_state.json and, on resolve, one row in data/social_moves.jsonl. Never raises."""
    try:
        if not moment:
            return
        try:                                              # write fence: a non-live profile records nothing
            from core import profile as _profile
            _profile.guard_path(_STATE)
        except ImportError:
            pass
        st = _load_state()
        now = time.time()
        if st.get("pending"):
            return
        if st.get("held_moment") == moment and now - st.get("held_ts", 0) < _HELD_MIN_GAP_S:
            return
        st["pending"] = {"moment": moment, "ts": now, "told": 0}
        st["held_moment"], st["held_ts"] = moment, now
        _save_state(st)
    except Exception as exc:
        logger.debug("[social-moves] note_held failed (non-fatal): %s", exc)


def observe(call_active: bool, moment: str, location: str) -> None:
    """Called each idle tick. Resolve a pending world-call (heeded if he went outdoors within the window,
    ignored if the window passed with him still inside), then start a new pending call if one just fired.
    Fail-open — never raises into the tick."""
    try:
        st = _load_state()
        now = time.time()
        pend = st.get("pending")
        outdoor = location in _OUTDOOR
        if pend:
            if outdoor:                                   # he went out — HEEDED
                _log_outcome(pend.get("moment", ""), "heeded", now - pend.get("ts", now), pend.get("told", 1))
                st["pending"] = None
            elif now - pend.get("ts", now) >= _HEED_WINDOW_S:   # window passed, still inside — IGNORED
                _log_outcome(pend.get("moment", ""), "ignored", now - pend.get("ts", now), pend.get("told", 1))
                st["pending"] = None
        # a fresh call (only fires while inside) opens a new pending decision
        if call_active and not st.get("pending") and not outdoor:
            st["pending"] = {"moment": moment or "?", "ts": now}
        _save_state(st)
    except Exception as exc:
        logger.debug("[social-moves] observe tick failed (non-fatal): %s", exc)


def status() -> dict:
    """For the pulse: heeded/ignored totals + rate (the answer to 'does his reaching-out land?')."""
    try:
        rows = [json.loads(l) for l in open(_LOG, encoding="utf-8") if l.strip()]
        h = sum(1 for r in rows if r.get("outcome") == "heeded")
        ig = sum(1 for r in rows if r.get("outcome") == "ignored")
        out = {"calls": len(rows), "heeded": h, "ignored": ig,
               "heeded_rate": round(h / max(1, h + ig), 3)}
        # J-6425: the same counts split by whether the call was said to him (rows with no `told` were told).
        for name, want in (("told", 1), ("held", 0)):
            part = [r for r in rows if (1 if r.get("told", 1) else 0) == want]
            ph = sum(1 for r in part if r.get("outcome") == "heeded")
            out[name] = {"calls": len(part), "heeded": ph, "ignored": len(part) - ph,
                         "heeded_rate": round(ph / max(1, len(part)), 3),
                         "last_ts": max((r.get("ts", 0) for r in part), default=0)}
        return out
    except Exception:
        return {"calls": 0}
