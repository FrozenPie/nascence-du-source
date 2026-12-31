"""J-6452 (F-7673): the wrist device stops asking how talkative it should be after the question went unanswered.

The per-trigger cap in core/wrist_interview (MAX_REASKS) starts again at every boot and wake: 188 talk prompts were
delivered from 11-27 to 12-25. This cap is across triggers, like core/wrist_nag_cap for the name: once the talk question
has been asked in MAX_TRIGGERS different triggers and is still unanswered, the next trigger does not ask. The setting
closes at the default (DEFAULT_TALK), setup is done and the device says nothing more about it. Unlike the name, a talk
level has a default, so the question is closed for good, not held for a day.

Zero LLM. Reads only its own setup state.
FLAG NASCENCE_WRIST_TALK_CAP, default OFF (1|live to turn on; needs NASCENCE_WRIST_DEVICE). Off: nothing is read or written.
State: setup["talk_asks"] = {triggers: [trigger ids], last_ts}; setup["talk_source"] = "cap_default" when it closed here.
Log row: event 'talk_cap_default' (shadow mode: 'would_talk_cap_default').
"""
from __future__ import annotations

import os

MAX_TRIGGERS = 3


def enabled() -> bool:
    return os.environ.get("NASCENCE_WRIST_TALK_CAP", "").strip().lower() in ("1", "true", "on", "yes", "live")


def note_asked(st: dict, now: float) -> None:
    """The talk question was just delivered (first ask or re-ask)."""
    if not enabled():
        return
    asks = st.setdefault("talk_asks", {"triggers": [], "last_ts": 0.0})
    ident = (st.get("trigger") or {}).get("id")
    if ident not in asks["triggers"]:
        asks["triggers"].append(ident)
    asks["last_ts"] = now


def closes(st: dict, m: str, now: float) -> bool:
    """True when this trigger must not ask the talk question: it has been closed at the default, here and now."""
    if not enabled():
        return False
    asks = st.get("talk_asks")
    if not isinstance(asks, dict):
        return False
    ident = (st.get("trigger") or {}).get("id")
    if ident in asks["triggers"] or len(asks["triggers"]) < MAX_TRIGGERS:
        return False
    from core import wrist_interview as wi
    st["answers"]["talk"] = wi.DEFAULT_TALK
    st["talk_source"] = "cap_default"
    st["prompt"] = None
    st["done"], st["done_ts"] = True, now
    wi._event(m, "talk_cap_default", trigger=ident, unanswered=len(asks["triggers"]), value=wi.DEFAULT_TALK,
              speaker="wrist_device")
    wi._event(m, "setup_done", answers=dict(st["answers"]), by="talk_cap")
    return True
