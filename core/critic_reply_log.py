"""J-5892 (F-6880): one row per Critic reply, so the reject rate and the corrections can be read.
data/llm_calls.jsonl carries no reply text, so approved / confidence / corrections were unreadable at any row count.
Log only: never raises, changes nothing the Critic returns. Row: ts, cycle_id, approved, confidence, corrections (whole)."""
from __future__ import annotations
import json
import logging
import time
from pathlib import Path

logger = logging.getLogger(__name__)
ENABLED = True
_LOG = Path(__file__).parent.parent / "data" / "critic_replies.jsonl"


def record(state, output) -> None:
    try:
        if not ENABLED:
            return
        from core import profile
        row = {"ts": round(time.time(), 1), "cycle_id": str(getattr(state, "cycle_id", "") or "")[:8],
               "approved": bool(output.approved), "confidence": output.confidence,
               "corrections": list(output.corrections or [])}
        path = profile.guard_path(_LOG)
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path, "a", encoding="utf-8") as f:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
    except Exception as exc:
        logger.debug("[critic_reply_log] skipped: %r", exc)
