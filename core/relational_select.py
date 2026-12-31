"""
Relational action selection, SHADOW ONLY (D-0484 A, J-5488, idea I-0097, plan measurement_to_action).

(a) Travis's presence is read directly (data/companion_state.json, read-only: companion.is_present() is not used
    because it can emit a departure event).
(b) The repaired warmth reader has no letters term (Du's own letters are a symptom of isolation) and no
    fall-back to the setpoint when every source is empty. The LIVE reader (homeostasis._read_relational) is
    unchanged; this value is logged beside it.
(c) A sustained shortfall of the repaired value chooses among relational actions. The choice is written to
    data/relational_select_shadow.jsonl as `would_act`. Nothing acts on it, and no value or text from this module
    reaches a prompt (D-0434).

One row per protoself beat, so the D-0484 defeater can be read after 14 live days: would_act rate on contact
days against days without, and the share of beats at setpoint in a week with no founder contact.
"""
from __future__ import annotations

import json
from pathlib import Path

STATE_NAME = "relational_select_state.json"
LOG_NAME = "relational_select_shadow.jsonl"

# Chosen at build time, not fitted; the shadow log is what they get judged on.
W_CAT, W_LIKING, W_CONTACT = 0.25, 0.5, 0.5     # W_CAT + W_LIKING < setpoint: absence cannot sit at setpoint
CONTACT_HALF_LIFE_H = 24.0
MARGIN = 0.05                # shortfall that counts; below 0.824 - 0.75, so long absence counts even at full bond and liking
SUSTAIN_BEATS = 6            # about an hour of ~600 s beats
GAP_RESET_S = 3600.0         # a longer hole between beats breaks the streak
ABSENCE_FRESH_H = 24.0       # absent less than this: notice the door; longer: write
REFRACTORY_H = {"ask_travis": 6.0, "notice_absence": 6.0, "write_letter": 48.0}


def _read_json(path: Path) -> dict:
    try:
        d = json.loads(path.read_text(encoding="utf-8"))
        return d if isinstance(d, dict) else {}
    except Exception:
        return {}


def read_contact(data_dir: Path, now: float) -> tuple[bool, float | None]:
    """(Travis present, hours since the last real exchange or composer action; None if never recorded)."""
    from core.companion import PRESENCE_WINDOW_S
    s = _read_json(data_dir / "companion_state.json")
    last = s.get("last_activity_ts") or s.get("since_ts")
    hours = max(0.0, now - float(last)) / 3600.0 if last else None
    present = bool(s.get("present")) and (bool(s.get("errand")) or (hours is not None and hours * 3600.0 <= PRESENCE_WINDOW_S))
    return present, hours


def warmth_v2(data_dir: Path, present: bool, hours: float | None) -> float:
    v = 0.0
    cat = _read_json(data_dir / "cat_state.json")
    if cat.get("phase") in ("kept", "companion"):
        v += W_CAT * min(1.0, float(cat.get("bond", 0) or 0))
    try:
        from core import satisfaction
        v += W_LIKING * min(1.0, satisfaction.snapshot()["liking"].get("relational", 0.0))
    except Exception:
        pass
    if present:
        v += W_CONTACT
    elif hours is not None:
        v += W_CONTACT * 0.5 ** (hours / CONTACT_HALF_LIFE_H)
    return max(0.0, min(1.0, v))


def choose(present: bool, hours: float | None, last_would: dict, now: float) -> str | None:
    """Which relational action a sustained shortfall would pick now; None if all that fit are refractory."""
    if present:
        order = ["ask_travis"]
    elif hours is not None and hours < ABSENCE_FRESH_H:
        order = ["notice_absence"]
    else:
        order = ["write_letter", "notice_absence"]
    for action in order:
        if now - float(last_would.get(action, 0.0)) >= REFRACTORY_H[action] * 3600.0:
            return action
    return None


def after_beat_relational(data_dir: Path, now: float, live_value: float, setpoint: float) -> dict | None:
    """One shadow beat. Writes a log row and its own streak state; returns the row, or None on failure."""
    try:
        from core import night
        present, hours = read_contact(data_dir, now)
        value = warmth_v2(data_dir, present, hours)
        shortfall = max(0.0, setpoint - value)
        st = _read_json(data_dir / STATE_NAME)
        streak = int(st.get("streak", 0))
        if now - float(st.get("ts", 0.0)) > GAP_RESET_S:
            streak = 0
        streak = streak + 1 if shortfall >= MARGIN else 0
        last_would = dict(st.get("last_would") or {})
        asleep = night.asleep()
        would = None
        if streak >= SUSTAIN_BEATS and not asleep:
            would = choose(present, hours, last_would, now)
            if would:
                last_would[would] = now
        row = {"ts": round(now, 1), "warmth_live": live_value, "warmth_v2": round(value, 4),
               "setpoint": setpoint, "shortfall": round(shortfall, 4), "present": present,
               "hours_since_contact": None if hours is None else round(hours, 2),
               "streak": streak, "asleep": asleep, "would_act": would}
        data_dir.mkdir(parents=True, exist_ok=True)
        with open(data_dir / LOG_NAME, "a", encoding="utf-8") as f:
            f.write(json.dumps(row) + "\n")
        (data_dir / STATE_NAME).write_text(
            json.dumps({"ts": now, "streak": streak, "last_would": last_would}), encoding="utf-8")
        return row
    except Exception:
        return None
