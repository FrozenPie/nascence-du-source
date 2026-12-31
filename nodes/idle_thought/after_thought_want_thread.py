"""J-6795: keep on a want the id of the thread that willed it. Record only: nothing here reaches a prompt or goal choice.

A want is staged by the dispatcher BEFORE this thought's fragment is stored and BEFORE core.pursuits.observe runs, so no
id exists at the moment of staging. The idle thought keeps the words it willed with (`self._want_willed`, set just before
dispatch), and after observe this stamps the rows that carry exactly those words with the stored fragment id and, when
observe counted this thought into a pursuit, that pursuit's id. The willed words are used because the thought may be
rewritten later in the same tick (deliberation, a reading); the ids name the same tick either way.
"""
from __future__ import annotations


def after_thought_want_thread(node, fragment_id, pursuit_ev) -> int:
    """Rows stamped. Fail-open: never raises (a non-live write refusal is swallowed by the ledger's own fence)."""
    try:
        willed = getattr(node, "_want_willed", "")
        node._want_willed = ""
        if not willed:
            return 0
        ev = pursuit_ev if isinstance(pursuit_ev, dict) else {}
        from core import intentions
        return intentions.stamp_thread(willed, str(fragment_id or ""), str(ev.get("id") or ""), str(ev.get("event") or ""))
    except Exception:
        return 0
