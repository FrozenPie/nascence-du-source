"""J-5553 (F-6473): what the idle thought actually wrote in `settled` on a tick that delivered a follow_line return.

Telemetry only; no model reads it. One row kind="settled_raw" in follow_line's shadow log, joined to the "settled"
row by (q_id, cycle_id). A settled_raw row with no settled row is a tick that was parsed but never settled.
`value_class`: absent | empty | conforming | nonconforming. `raw` is the reply value, whole. `salvaged` = the reply
JSON had to be salvaged (a salvaged object can lose the `settled` key, so read `absent` together with it).
"""
from __future__ import annotations

import logging

from core import follow_line as _fl
from core import profile

logger = logging.getLogger(__name__)


def classify(data) -> dict:
    if not isinstance(data, dict) or "settled" not in data:
        return {"value_class": "absent", "raw": None}
    raw = data["settled"]
    if raw is None or (isinstance(raw, str) and not raw.strip()):
        return {"value_class": "empty", "raw": raw}
    ok = _fl.parse_settled(data) != ""
    return {"value_class": "conforming" if ok else "nonconforming", "raw": raw}


def after_thought_settled_raw(data, delivered, cycle_id: str = "") -> None:
    """No-op unless this tick delivered a return. Never raises past the write fence."""
    if not delivered or delivered.get("more") or not _fl.enabled():   # J-5597: no `settled` asked mid-sittings
        return
    try:
        from core.model_client import LAST_JSON_SALVAGED
        _fl._append({"ts": round(_fl._now(), 3), "kind": "settled_raw", "q_id": delivered.get("q_id"),
                     **classify(data), "salvaged": LAST_JSON_SALVAGED.get(), "cycle_id": cycle_id[:8]})
    except profile.NonLiveWriteError:
        raise
    except Exception as exc:
        logger.debug("[follow_line] settled_raw row failed (non-fatal): %s", exc)
