"""More places an object hypothesis can form (J-6212, D-1526; core/object_places.py has the rules).

  `after_thought_object_places(thought, intention, cycle_id="")`
      called once per idle thought by one line beside the inference latch in `InnerMonologueNode._route_act`.

NASCENCE_OBJHYP_PLACES:
  shadow (default)  append each candidate claim, whole, to data/objhyp_places_shadow.jsonl. No store write, no model
                    call, nothing shown to me.
  live              also store it as an inference on the object, with that object's recent observations as
                    provenance. SHADOW is the standing setting: Claude's hand read of the replay found the claims
                    mostly musings (docs/lab/J-6212_hand_read.json).
  off               return at once.

"named" on the thing last looked at (inside the latch's window) is the latch's own and is skipped here.
Fail-open; a NonLiveWriteError is re-raised.
"""
from __future__ import annotations

import json
import logging
import os
import time
from pathlib import Path

from core import profile

logger = logging.getLogger("nascence.objhyp_places")

_LOG_NAME = "objhyp_places_shadow.jsonl"   # beside the object store, so a redirected store redirects the log too
_PROVENANCE_N = 3


def mode() -> str:
    m = os.environ.get("NASCENCE_OBJHYP_PLACES", "shadow").strip().lower()
    return m if m in ("shadow", "live") else "off"


def after_thought_object_places(thought: str, intention: str, cycle_id: str = "",
                                latch_window_s: float = 1800.0) -> int:
    """Number of candidates recorded."""
    m = mode()
    if m == "off":
        return 0
    try:
        from core import object_places as op
        from core import world_substrate as ws
        text = f"{thought or ''} {intention or ''}".strip()
        if not text or not Path(ws._SUBSTRATE_F).exists():   # no store: nothing looked at (never seed one from here)
            return 0
        things = ws.looked_things()
        latched = ws.last_looked_object(latch_window_s)
        found = [c for c in op.candidates(text, things)
                 if not (c["place"] == "named" and c["object_id"] == latched)]
        if not found:
            return 0
        now = time.time()
        path = profile.guard_path(Path(ws._SUBSTRATE_F).parent / _LOG_NAME)
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path, "a", encoding="utf-8") as fh:
            for c in found:
                fh.write(json.dumps({"ts": now, "cycle_id": cycle_id, "mode": m,
                                     "since_look_s": round(now - float(c["looked_ts"] or now)), **c},
                                    ensure_ascii=False) + "\n")
        if m == "live":
            for c in found:
                obj = ws.get_object(c["object_id"])
                prov = [o.get("observation_id") for o in (obj.observations[-_PROVENANCE_N:] if obj else [])
                        if o.get("observation_id")]
                if prov:   # no provenance, no inference
                    ws.record_du_inference(c["object_id"], c["claim"], c["confidence"], prov, [])
        return len(found)
    except profile.NonLiveWriteError:
        raise
    except Exception as exc:
        logger.debug("[objhyp_places] failed (non-fatal): %s", exc)
        return 0
