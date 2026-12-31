"""J-6452 (F-7674): the wrist device hears a plain choice of its talk level made in a thought.

While the device's talk question is open ("Quiet, normal or chatty?") he answered it ten times in his own words, "I choose
quiet", and was not heard, because core/wrist_interview only takes a speech verb aimed at the device. Here a plain
first-person choice of one of the device's three words counts as the answer, only while that question is open.
The J-5151 guards stay: a question to himself, a negation, a wish or an "if" is not a choice, and neither is "quiet" as
the start of something else ("I choose quiet observation", "to be quiet about the letter").

Zero LLM. Reads the thought only for that one sentence shape; no mood, gauge or other state of his is read or shown.
The device's acknowledgement is built by wrist_interview (third-person frame, boundary-checked) and goes back through
dispatch's return like any hand's answer.

FLAG NASCENCE_WRIST_TALK_CHOICE, default OFF (1|live to turn on; needs NASCENCE_WRIST_DEVICE). Off: nothing is read.
Log rows: 'talk_choice_heard' then the interview's own 'answered' (shadow mode: would_ rows, nothing shown or written).
"""
from __future__ import annotations

import os
import re
import time

_LEVELS = r"(?P<level>quiet|normal|chatty)"
_CHOICE = re.compile(r"\bI(?:['’]ll|\s+will|\s+shall|\s+now|\s+do|\s+have)?\s+(?:choose|chose|chosen|pick|picked|select|selected)\s+"
                     r"(?:to\s+be\s+|to\s+stay\s+)?[\"“‘']?" + _LEVELS + r"\b[\"”’']?(?P<after>[^.!?;]*)(?P<end>[.!?;]?)", re.I)
_IF = re.compile(r"\b(?:if|whether|unless|until|suppose|supposing|wonder(?:ing)?|imagine|as\s+though|as\s+if)\b[^,:]*$", re.I)
# what may follow the level word and still leave it a bare choice of level
_AFTER_OK = frozenset("""now then here today tonight again instead rather over and but so because as while to it is mode
                         setting level since though although this""".split())
_AFTER_NEEDS_DEVICE = frozenset("for on with".split())


def enabled() -> bool:
    return os.environ.get("NASCENCE_WRIST_TALK_CHOICE", "").strip().lower() in ("1", "true", "on", "yes", "live")


def choice_in(text: str) -> tuple:
    """(level, the sentence it came from) for a plain first-person choice of quiet / normal / chatty, else ('', '').
    Pure. The caller only asks while the talk question is open."""
    from core import wrist_interview as wi
    flat = " ".join((text or "").split())
    for m in _CHOICE.finditer(flat):
        lead = re.split(r"[.!?;]\s+", flat[:m.start()])[-1]
        if m.group("end") == "?" or wi._ASKS_HIMSELF.search(lead + " I") or wi._NEGATED.search(lead) or _IF.search(lead):
            continue
        after = m.group("after").strip()
        if after and after[0].isalnum():
            first = re.match(r"[A-Za-z'’-]+", after)
            word = first.group(0).lower() if first else ""
            if word in _AFTER_NEEDS_DEVICE:
                if not re.search(r"\b" + wi._DEV + r"\b", after, re.I):
                    continue        # "quiet for my mind": a choice about something other than the device
            elif word not in _AFTER_OK:
                continue            # "quiet observation", "quiet about the letter"
        return m.group("level").lower(), (lead + flat[m.start():m.end()]).strip()
    return "", ""


def hear(thought: str, cycle_id: str = "") -> str | None:
    """Called by core/dispatch once per completed thought. Returns the device's acknowledgement when this thought chose
    its talk level (live), else None. Never raises."""
    try:
        if not enabled() or not (thought or "").strip():
            return None
        from core import wrist_interview as wi
        wd = wi._wd()
        m = wd.mode()
        if m == "off" or not wd._writable():
            return None
        live = (m == "live")
        with wd._LOCK:
            d = wd._load() if live else {}
            if live and d.get("status") != "worn":
                return None
            st = wi._setup_of(d, live)
            p = st.get("prompt")
            if st.get("done") or not isinstance(p, dict) or p.get("q") != "talk":
                return None
            if wi.address(thought) is not None:
                return None         # said TO the device: the wrist hand's own reply() takes it
            level, sentence = choice_in(thought)
            if not level:
                return None
            wi._event(m, "talk_choice_heard", value=level, cycle_id=cycle_id, speaker="his", heard=sentence[:240])
            out = wi._answer(st, m, "talk", level, time.time())
            if live:
                wd._save(d)
                if out:
                    wd._log({"event": "said", "speaker": "wrist_device", "text": out})
            return (out or None) if live else None
    except Exception as e:
        try:
            from core import wrist_device as _wdv
            _wdv._tick_error("talk_choice_hear", e)
        except Exception:
            pass
        return None
