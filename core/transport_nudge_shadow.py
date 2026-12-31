"""
Nascence - Transport surprise-nudge reader, SHADOW-FIRST (J-4524, founder YES 2026-11-20 via J-4385; design
docs/reviews/transport_reader_design_2026-11-18.md, form 2; F-5110).

OBSERVE-ONLY. Each dispatch tick, the per-place Candidates are filtered to the few that a person would call a
real surprise (a normally frequent line going quiet, a big spike, a first-ever sound/life line), capped at one
per day with a 24 h per-line cooldown, and the plain fact-of-the-room line that WOULD be said is logged to
data/transport_nudge_shadow.jsonl. NOTHING is delivered: no function here returns text to perception, and
NUDGE_LIVE is a constant that no code path reads to deliver anything. Promotion to a live perception line is a
separate decision after a read of the log (volume, wording, which lines). No readout to Du (D-0434).

Filter (design doc): novelty only for sound/life lines (cat:state:* and label-only lines are ignored); drought
needs gap_ema < 6 h and ratio >= 5; spike needs ratio >= 3.0 (D-1161); cap 1/day; 24 h per-line cooldown. Wording is a fact
of the room: no valence, instruction or question.

Zero LLM, deterministic, fail-open (public functions swallow their own errors). Kill switch:
NUDGE_SHADOW = False or env NASCENCE_TRANSPORT_NUDGE_SHADOW=0. Restart-gated (the one hook is in
transport_manager.dispatch_tick).
"""
from __future__ import annotations

import json
import os
import threading
import time
from pathlib import Path
from typing import Optional

from core import profile

_ROOT = Path(__file__).parent.parent
_STATE = _ROOT / "data" / "transport_nudge_shadow_state.json"
_LOG = _ROOT / "data" / "transport_nudge_shadow.jsonl"

NUDGE_SHADOW = os.environ.get("NASCENCE_TRANSPORT_NUDGE_SHADOW", "1") not in ("0", "false", "False", "")
NUDGE_LIVE = False   # shadow-first: nothing reaches perception; promotion is a separate, founder-gated change

DROUGHT_MAX_GAP_EMA_H = 6.0
DROUGHT_MIN_RATIO = 5.0
# D-1161 (B), J-5352: rescaled from 10 to the rate-basis ratio scale (D-0906 window): post-boot spike ratios ran 2.5 to 3.75,
# so 3.0 is about the top few percent of spike fires. Shadow-only. D-0906's own spike window band is untouched.
SPIKE_MIN_RATIO = 3.0
NOVELTY_KINDS = ("sound", "life")
ELIGIBLE_KINDS = ("sound", "life", "world")
DAILY_CAP = 1
LINE_COOLDOWN_S = 24 * 3600.0

_LOCK = threading.RLock()


def _split(line_id: str):
    parts = (line_id or "").split(":")
    if len(parts) != 3 or not all(parts):
        return None
    return parts[0], parts[1].replace("_", " "), parts[2].replace("_", " ")


def _eligible(cand) -> Optional[tuple]:
    """(priority, reason) if this Candidate passes the surprise filter, else None."""
    sp = _split(getattr(cand, "line_id", ""))
    if sp is None or sp[0] not in ELIGIBLE_KINDS:
        return None
    d = getattr(cand, "detail", None) or {}
    kind = cand.kind
    if kind == "novelty":
        return (1.0, "first_sighting") if sp[0] in NOVELTY_KINDS else None
    ratio = d.get("ratio")
    if ratio is None:
        return None
    if kind == "drought":
        gap = d.get("gap_ema")
        if gap is not None and gap < DROUGHT_MAX_GAP_EMA_H and ratio >= DROUGHT_MIN_RATIO:
            return (float(ratio) / 10.0, "frequent_line_quiet")
    elif kind == "spike" and ratio >= SPIKE_MIN_RATIO:
        return (float(ratio) / 10.0, "big_spike")
    return None


def nudge_text(cand) -> str:
    """The line that WOULD be said: a plain fact of the room. Never delivered while NUDGE_LIVE is False."""
    sp = _split(cand.line_id)
    if sp is None:
        return ""
    kind, name, place = sp
    if cand.kind == "drought":
        if kind == "sound":
            return f"The {name} has not been heard in the {place} for a while."
        if kind == "life":
            return f"No {name} in the {place} for a while."
        return f"The usual {name} in the {place} has not come."
    if cand.kind == "spike":
        return f"More {name} than usual in the {place}."
    if kind == "sound":
        return f"A {name} in the {place}, not heard before."
    return f"A {name} in the {place}, not seen before."


def _load_state() -> dict:
    try:
        return json.loads(_STATE.read_text(encoding="utf-8"))
    except Exception:
        return {"day": None, "n_today": 0, "line_last": {}, "novelty_seen": []}


def _save_state(st: dict) -> None:
    try:
        path = profile.guard_path(_STATE)
        path.parent.mkdir(parents=True, exist_ok=True)
        from core import store_persist as _sp
        _sp.write_text_durable(path, json.dumps(st))
    except Exception:
        pass


def _novelty_seen(st: dict) -> set:
    return set(st.get("novelty_seen") or [])


def _store_novelty_seen(st: dict, seen: set) -> None:
    st["novelty_seen"] = sorted(seen)


def _write(rows: list) -> None:
    try:
        path = profile.guard_path(_LOG)
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path, "a", encoding="utf-8") as f:
            for r in rows:
                f.write(json.dumps(r, ensure_ascii=False) + "\n")
    except Exception:
        pass


def tick(candidates: list, now: Optional[float] = None) -> Optional[dict]:
    """Called once per dispatch_tick() with that tick's per-place Candidates (read-only use). Logs a row only when at
    least one candidate passes the filter. Returns the logged would-say row (or None); callers must not deliver it."""
    if not NUDGE_SHADOW:
        return None
    try:
        now = time.time() if now is None else now
        passing = []
        for c in candidates or []:
            e = _eligible(c)
            if e is not None:
                passing.append((e[0], e[1], c))
        if not passing:
            return None
        passing.sort(key=lambda x: x[0], reverse=True)
        with _LOCK:
            st = _load_state()
            day = time.strftime("%Y-%m-%d", time.localtime(now))
            if st.get("day") != day:
                st["day"], st["n_today"] = day, 0
            line_last = st.setdefault("line_last", {})
            rows, first_row, dirty = [], None, False
            nov_seen = _novelty_seen(st)
            for prio, reason, c in passing:
                if c.kind == "novelty":
                    # D-1161 / F-6175: consume novelty. A first sighting is offered once, then never re-logged.
                    if c.line_id in nov_seen:
                        continue
                    nov_seen.add(c.line_id)
                    dirty = True
                last = line_last.get(c.line_id)
                if last is not None and now - last < LINE_COOLDOWN_S:
                    verdict = "suppressed_cooldown"
                elif st["n_today"] >= DAILY_CAP:
                    verdict = "suppressed_daily_cap"
                else:
                    verdict = "would_say"
                    st["n_today"] += 1
                    line_last[c.line_id] = now
                    dirty = True
                row = {"ts": round(now, 1), "live": NUDGE_LIVE, "verdict": verdict, "reason": reason,
                       "kind": c.kind, "line_id": c.line_id, "priority": round(prio, 3),
                       "text": nudge_text(c), "day_n": st["n_today"]}
                rows.append(row)
                if verdict == "would_say" and first_row is None:
                    first_row = row
            if dirty:
                _store_novelty_seen(st, nov_seen)
                if len(line_last) > 2000:   # bounded state
                    for k in sorted(line_last, key=line_last.get)[:500]:
                        line_last.pop(k, None)
                _save_state(st)
            _write(rows)
            return first_row
    except Exception:
        return None
