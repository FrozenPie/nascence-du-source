"""Judges whose verdict nothing reads (J-judges deep dive, 2026-12-09, founder: "If nothing reads them ... we turn them
off"). While a judge's `judge_off_*` flow switch is on, no model is called: the whole input the judge would have seen
is appended to data/judge_pending/pending.jsonl so Claude or an auditor can judge it later
(scripts/unread_judge_queue.py). Switch off = the judge runs as before. Nothing here reaches Du."""
from __future__ import annotations

import hashlib
import json
import logging
import time
from pathlib import Path

logger = logging.getLogger("nascence.unread_judges")

PENDING = Path(__file__).resolve().parent.parent / "data" / "judge_pending" / "pending.jsonl"   # tests temp-path this


def off(judge: str) -> bool:
    """True when `judge_off_<judge>` is on. False on any error (the judge then runs as before)."""
    try:
        from core import flow_switch
        return bool(flow_switch.on("judge_off_" + judge))
    except Exception:
        return False


def save(judge: str, systems: dict, user: str, meta: dict | None = None) -> bool:
    """One pending item, text whole. `systems` maps each question key to its system prompt. Never raises."""
    try:
        from core import profile
        path = profile.guard_path(PENDING)
        item = hashlib.sha1(json.dumps([judge, systems, user], ensure_ascii=False).encode("utf-8")).hexdigest()[:16]
        row = {"ts": round(time.time(), 1), "item": item, "judge": judge, "systems": systems, "user": user,
               "meta": meta or {}}
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path, "a", encoding="utf-8") as f:
            f.write(json.dumps(row, ensure_ascii=False, default=str) + "\n")
        return True
    except Exception as exc:
        logger.warning("[unread_judges] %s input not saved: %s: %s", judge, type(exc).__name__, exc)
        return False
