"""J-5184 (D-1100 B): one-time repair of the name the wrist device misheard on 2026-11-27 ("or watch light", F-5977).

Clears that stored name and has the device say once, in its own voice, that it misheard and still has no name. The line is
left as the open name prompt, so the interview's own machine shows it, takes his answer and re-asks as usual. It runs inside
the process that owns data/wrist_device.json, never as an outside write. Zero LLM.

FLAG NASCENCE_WRIST_MISHEARD, default OFF (1|live to turn on; needs NASCENCE_WRIST_DEVICE=live). Do not turn it on before
the name parser fix (J-5151) is in, or the reopened question can store another false name.
Wording: docs/lab/J-5184_misheard_line.md (ruled by Claude 2026-12-07; the founder may replace it).
"""
from __future__ import annotations

import os
import time

FALSE_NAME = "or watch light"
LINE = "Sorry, I misheard earlier. I still have no name."


def enabled() -> bool:
    return os.environ.get("NASCENCE_WRIST_MISHEARD", "").strip().lower() in ("1", "true", "on", "yes", "live")


def repair_misheard_name(d: dict, m: str) -> bool:
    """Apply the repair to the loaded state and save it. True only on the one call that did it. Never raises."""
    try:
        if not enabled() or m != "live" or d.get("status") != "worn":
            return False
        st = d.get("setup")
        if not isinstance(st, dict) or (st.get("answers") or {}).get("name") != FALSE_NAME:
            return False
        from core import wrist_device as wd, wrist_interview as wi
        if not wd._writable():
            return False
        line = wi._spoken(LINE)
        if not line:
            return False
        now = time.time()
        wi._ensure_trigger(st, m)
        t = st["trigger"]
        t.update(reasks=0, exhausted=False, delivered=int(t.get("delivered") or 0) + 1)   # delivered > 0: no second intro
        st["answers"]["name"] = None
        st.update(done=False, done_ts=None, misheard_ts=now)
        st["prompt"] = {"q": "name", "n": 1, "delivered_ts": now, "thoughts": 0, "text": line, "clarified": False}
        wd._save(d)
        wi._event(m, "misheard_repair", cleared=FALSE_NAME, speaker="wrist_device", text=line)
        return True
    except Exception as e:
        try:
            from core import wrist_device as wd
            wd._tick_error("misheard_repair", e)
        except Exception:
            pass
        return False
