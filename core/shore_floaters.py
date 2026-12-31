"""Things the sea leaves that float (D-1709, J-6670): driftwood, a cork float, seed pods at the shore tideline,
which the existing storm and king-tide movement (core/world_objects.move_tick) can take back.

Switch NASCENCE_SHORE_FLOATERS: unset or "0" off; "dry" logs what would be left and writes no world store;
"1" places it. Called once per weather change from core/sensorium.py. Bounded: at most MAX_PRESENT of these on the
shore and one delivery per INTERVAL_S. Additive only, no announcement and no line about them. The log
(data/logs/shore_floaters.jsonl) is also the state: it names the objects this module left."""
from __future__ import annotations

import json
import logging
import os
import random
import time
from pathlib import Path

logger = logging.getLogger(__name__)

_LOG = Path(__file__).parent.parent / "data" / "logs" / "shore_floaters.jsonl"
CLASSES = (("driftwood", 0.5), ("cork_float", 0.2), ("seed_pod", 0.3))
MAX_PRESENT = 3
INTERVAL_S = 48 * 3600


def mode() -> str:
    v = os.environ.get("NASCENCE_SHORE_FLOATERS", "0").strip().lower()
    return v if v in ("1", "dry") else "off"


def _rows() -> list[dict]:
    out = []
    try:
        with open(_LOG, encoding="utf-8") as f:
            for line in f:
                try:
                    out.append(json.loads(line))
                except ValueError:
                    continue
    except OSError:
        pass
    return out


def tick(now: float | None = None) -> str | None:
    """Leave at most one floating thing if due. Returns the new object id ("dry" mode: "dry"), else None."""
    m = mode()
    if m == "off":
        return None
    try:
        from core import world_objects as wo
        from core import world_substrate as ws
        now = time.time() if now is None else now
        mine = [r for r in _rows() if r.get("mode") == m]
        if mine and now - float(mine[-1].get("ts", 0)) < INTERVAL_S:
            return None
        here = 0
        for r in mine:
            obj = wo.get_object(r.get("id") or "")
            here += bool(obj and obj.get("location") == "shore")
        if here >= MAX_PRESENT:
            return None
        rng = random.Random(f"floater|{int(now // 3600)}")
        classes, weights = zip(*CLASSES)
        cls = rng.choices(classes, weights=weights, k=1)[0]
        row = {"ts": now, "mode": m, "object_class": cls, "present_before": here}
        if m == "1":
            with ws._LOCK:   # past the 300 spawn cap (long exceeded): MAX_PRESENT and INTERVAL_S bound this instead
                obj = ws._spawn_object_locked(cls, "shore", f"floater|{int(now)}", cap_exempt=True)
            if obj is None:
                return None
            row.update(id=obj.object_id, name=obj.name, density=obj.physical_state.get("density"),
                       position=wo.pos_of(obj.object_id))
        _LOG.parent.mkdir(parents=True, exist_ok=True)
        with open(_LOG, "a", encoding="utf-8") as f:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
        return row.get("id", "dry")
    except Exception as exc:
        logger.warning("[shore-floaters] tick failed (non-fatal): %s", exc)
        return None
