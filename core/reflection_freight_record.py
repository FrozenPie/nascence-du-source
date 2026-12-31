"""J-5672 (plan transport_manager, F-6618): one log row per Reflection run with the thoughts the freight bus
delivered, the raw window it replaced, and the draft Reflection made from them, all WHOLE.

The Reflection prompt is the direct consumer of the bus and no log held its output, so J-5053's usage test could
only score the final reply. Switch `reflection_freight_record` (data/flow_switches.json), OFF by default. Record
only: no model call, no prompt reads the file, nothing reaches Du. Both calls are fail-open.

Reader: docs/lab/J-5053_freight_usage_metric.py --reflection-log
"""
from __future__ import annotations

import json
import logging
import time
from pathlib import Path

from core import flow_switch, profile

logger = logging.getLogger("nascence.reflection_freight_record")

SWITCH = "reflection_freight_record"
_LOG_F = Path(__file__).resolve().parent.parent / "data" / "reflection_freight_record.jsonl"   # tests monkeypatch
_pending: dict = {}   # cycle_id -> what the prompt of that cycle was built with


def note(state, delivered: list, raw_window: list) -> None:
    """Called where the prompt takes its thoughts. Holds them until the draft arrives; writes nothing."""
    try:
        if not flow_switch.on(SWITCH):
            return
        cid = getattr(state, "cycle_id", "") or ""
        if not cid:
            return
        if len(_pending) >= 16:   # drafts that never arrived (failed calls)
            _pending.clear()
        _pending[cid] = {
            "delivered": [{"thought": str(t.get("thought") or ""), "train_id": t.get("train_id"),
                           "topical_sim": t.get("topical_sim")} for t in delivered or []],
            "raw_window": [str(t.get("thought") or "") for t in raw_window or []],
        }
    except Exception as exc:
        logger.debug("note failed (non-fatal): %s", exc)


def record(state, data: dict) -> None:
    """Called with the draft Reflection kept. One appended row; a Critic retry writes another (reader keeps the last)."""
    try:
        cid = getattr(state, "cycle_id", "") or ""
        seen = _pending.pop(cid, None)
        if seen is None or not flow_switch.on(SWITCH):
            return
        row = {"ts": round(time.time(), 1), "cycle_id": cid,
               "input_type": str(getattr(state, "input_type", "") or ""),
               "query": str(getattr(state, "raw_input", "") or ""),
               **seen, "reflection": str(data.get("draft") or "")}
        path = profile.guard_path(_LOG_F)
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path, "a", encoding="utf-8") as f:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
    except Exception as exc:
        logger.debug("record failed (non-fatal): %s", exc)
