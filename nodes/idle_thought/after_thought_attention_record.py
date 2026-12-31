"""What I was attending to, kept beside the idle thought it produced (J-6606). RECORD ONLY.

Before this, nothing in nodes/inner_monologue_node.py read my attention: the AttentionVector (core/schema.py, how much
each layer gets) is computed by Orchestrator._compute_attention_vector on human cycles only and wiped by the next
`new_cycle`, and the AttentionSchema (`state.attention`: focus, driver, bandwidth, fixation) is wiped the same way. So
a thought could not be laid beside the attention it came out of.

Two entry points, both fail-open, neither computes anything:
  `note_vector(av, cycle_id)`   one call at the tail of `_compute_attention_vector`: keeps a copy of the vector that
                                was just computed, in memory, with its cycle id and time. Reads, never changes it.
  `after_thought_attention_record(state, thought_id)`
                                one call line in `_think` after the thought is stored. Writes one row to
                                data/attention_record.jsonl: the thought's fragment id, the cycle id, the vector
                                (from `state.attention_vector` if the last cycle left one, else the kept copy, with
                                its own cycle id and age, else null), and the attention schema and recent focus as
                                they stand on the state.

Nothing reads the file, no model call, no prompt line, nothing is shown to me.
Switch: ON by default. Off switch `attention_record_off` (core.flow_switch.on: data/flow_switches.json, then env
NASCENCE_FLOW_ATTENTION_RECORD_OFF=1). Off: no row, the kept copy is still held in memory (it costs nothing).
"""
from __future__ import annotations

import json
import logging
import time
from pathlib import Path

logger = logging.getLogger("nascence.idle_thought.attention_record")

OFF_SWITCH = "attention_record_off"
_LOG_F = Path(__file__).resolve().parent.parent.parent / "data" / "attention_record.jsonl"   # tests monkeypatch this
_last: dict = {}     # the last vector the orchestrator computed: {"vector": {...}, "cycle_id": str, "ts": float}


def _as_dict(obj):
    if obj is None:
        return None
    try:
        from dataclasses import asdict, is_dataclass
        if is_dataclass(obj) and not isinstance(obj, type):
            return asdict(obj)
    except Exception:
        pass
    try:
        return {k: v for k, v in vars(obj).items() if not k.startswith("_")}
    except Exception:
        return None


def note_vector(av, cycle_id: str = "") -> None:
    """Keep a copy of the vector that was just computed. Never changes `av`, never raises."""
    try:
        d = _as_dict(av)
        if d:
            _last.clear()
            _last.update({"vector": d, "cycle_id": str(cycle_id or ""), "ts": time.time()})
    except Exception as exc:
        logger.debug("[attention_record] note_vector skipped: %s", exc)


def after_thought_attention_record(state, thought_id=None, now: float | None = None) -> bool:
    """Write one row beside the thought. True when a row was written."""
    try:
        from core import flow_switch
        if flow_switch.on(OFF_SWITCH):
            return False
        now = time.time() if now is None else now
        cycle_id = str(getattr(state, "cycle_id", "") or "")
        vec = _as_dict(getattr(state, "attention_vector", None))
        if vec:
            source, vec_cycle, vec_age = "state", cycle_id, None
            if _last.get("cycle_id") == cycle_id and _last.get("ts"):
                vec_age = round(max(0.0, now - _last["ts"]), 1)
        elif _last.get("vector"):
            vec, source, vec_cycle = dict(_last["vector"]), "kept", _last.get("cycle_id", "")
            vec_age = round(max(0.0, now - _last["ts"]), 1)
        else:
            vec, source, vec_cycle, vec_age = None, "none", "", None
        row = {"ts": round(now, 1), "thought_id": thought_id, "cycle_id": cycle_id,
               "input_type": getattr(state, "input_type", None),
               "vector": vec, "vector_from": source, "vector_cycle_id": vec_cycle, "vector_age_s": vec_age,
               "schema": _as_dict(getattr(state, "attention", None)),
               "recent_focus": list(getattr(state, "recent_focus", None) or [])}
        from core import profile
        path = profile.guard_path(_LOG_F)
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path, "a", encoding="utf-8") as f:
            f.write(json.dumps(row, ensure_ascii=False, default=str) + "\n")
        return True
    except Exception as exc:
        logger.debug("[attention_record] skipped: %s", exc)
    return False
