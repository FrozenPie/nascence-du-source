"""Shadow capture of the idle thought's system-prompt TEXT (J-5041, follow-on of J-4899 / F-5774, I-0203).

data/prompt_provenance.jsonl keeps only hashes of the system prompt. To diff which blocks change tick to tick we need the
text. Flag NASCENCE_CAPTURE_IDLE_SYSTEM_TEXT (default OFF): off means nothing runs. On: for each NON-thread tick
(mid_train False) one row {ts, cycle, wandering, chars, system_prompt} is appended to data/idle_system_text_capture.jsonl,
rolling, newest CAP_ROWS (40) kept. The text is stored whole (no-cut rule). Observe-only, never read by a prompt, and it
does not change the system prompt. Lives here, not in _think (D-0878 freeze rule). Own try/except, own local imports.
"""
from __future__ import annotations

import json
import logging
import os
import time
from pathlib import Path

logger = logging.getLogger("nascence.idle_thought.capture_system_text")

CAP_ROWS = 40
_PATH = Path(__file__).resolve().parent.parent.parent / "data" / "idle_system_text_capture.jsonl"


def capture_enabled() -> bool:
    return os.environ.get("NASCENCE_CAPTURE_IDLE_SYSTEM_TEXT", "0").strip().lower() in ("1", "true", "on", "yes")


def after_thought_capture_system_text(system_prompt: str, *, mid_thread: bool, wandering: bool, cycle_id: str = "",
                                      path: Path | None = None) -> bool:
    """Append this tick's system text if the flag is on and the tick is not mid-thread. Returns True if a row was written."""
    try:
        if mid_thread or not capture_enabled() or not system_prompt:
            return False
        if path is None:
            from core import profile
            path = profile.guard_path(_PATH)
        rows = []
        try:
            with open(path, "r", encoding="utf-8") as f:
                rows = [ln for ln in f.read().splitlines() if ln.strip()]
        except FileNotFoundError:
            pass
        rec = {"ts": round(time.time(), 1), "cycle": str(cycle_id or ""), "wandering": bool(wandering),
               "chars": len(system_prompt), "system_prompt": system_prompt}
        rows.append(json.dumps(rec, ensure_ascii=False))
        rows = rows[-CAP_ROWS:]
        path.parent.mkdir(parents=True, exist_ok=True)
        tmp = path.with_suffix(".jsonl.tmp")
        with open(tmp, "w", encoding="utf-8") as f:
            f.write("\n".join(rows) + "\n")
        os.replace(tmp, path)
        return True
    except Exception as exc:
        logger.debug("[monologue] system-text capture failed (non-fatal): %s", exc)
        return False
