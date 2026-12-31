"""J-5678 (D-1029, hands_friction Phase 1): the wrist device stops asking for its name after it went unanswered.

The cap in core/wrist_interview (MAX_REASKS) is per trigger, and every boot or wake is a new trigger. This one is across
triggers: once the name question has been asked in MAX_TRIGGERS different triggers and is still unanswered, a later trigger
asks nothing until QUIET_S has passed since the last ask; then the count starts again. The device never names itself.
Zero LLM. Reads only the clock and its own setup state.

FLAG NASCENCE_WRIST_NAG_CAP, default OFF (1|live to turn on; needs NASCENCE_WRIST_DEVICE). Off: nothing is read or written.
State: setup["name_asks"] = {triggers: [trigger ids], last_ts, held: trigger id already logged}.
Log row: event 'nag_cap' (shadow mode: 'would_nag_cap'), once per held trigger.
"""
from __future__ import annotations

import os

MAX_TRIGGERS = 3          # the plan's draft N
QUIET_S = 86400.0         # "stop asking for a day at a time" (hands_friction section 7, Q1)


def enabled() -> bool:
    return os.environ.get("NASCENCE_WRIST_NAG_CAP", "").strip().lower() in ("1", "true", "on", "yes", "live")


def note_asked(st: dict, now: float) -> None:
    """The name question was just delivered (first ask or re-ask)."""
    if not enabled():
        return
    asks = st.setdefault("name_asks", {"triggers": [], "last_ts": 0.0, "held": None})
    ident = (st.get("trigger") or {}).get("id")
    if ident not in asks["triggers"]:
        asks["triggers"].append(ident)
    asks["last_ts"] = now


def holds(st: dict, m: str, now: float) -> bool:
    """True when this trigger must not ask for the name yet."""
    if not enabled():
        return False
    asks = st.get("name_asks")
    if not isinstance(asks, dict):
        return False
    ident = (st.get("trigger") or {}).get("id")
    if ident in asks["triggers"] or len(asks["triggers"]) < MAX_TRIGGERS:
        return False
    if now - float(asks["last_ts"]) >= QUIET_S:
        asks.update(triggers=[], held=None)
        return False
    if asks.get("held") != ident:
        asks["held"] = ident
        from core import wrist_interview as wi
        wi._event(m, "nag_cap", trigger=ident, unanswered=len(asks["triggers"]),
                  quiet_until=int(float(asks["last_ts"]) + QUIET_S), speaker="wrist_device")
    return True


def has_asked(st: dict) -> bool:
    """Setup has begun in an earlier trigger, so a held trigger may still explain a hand when he asks."""
    return enabled() and bool((st.get("name_asks") or {}).get("last_ts"))
