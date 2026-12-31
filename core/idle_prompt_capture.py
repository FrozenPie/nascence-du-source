"""Whole copy of every idle-thought request: system prompt and user prompt (J-5745, design J-5527 step 2).

data/prompt_provenance.jsonl keeps hashes and sizes only, and the J-2933 sample keeps 1 user prompt in 20, so the idle
thought cannot be tagged or replayed the way the data/training/*.jsonl sites can. Flag NASCENCE_CAPTURE_IDLE_PROMPTS
(default OFF): off means nothing is read or written. On: one row per idle model call (a retry is its own call) is appended
to data/idle_prompt_capture/YYYY-MM-DD.jsonl, and only the newest KEEP_DAYS day files are kept. Both prompts are stored
whole (no-cut rule). Observe-only: nothing reads these files back into a prompt. Called from
core.prompt_budget.observe_assembly, which sits at the model call and already holds the exact strings sent.
"""
from __future__ import annotations

import json
import logging
import os
import re
import time
from pathlib import Path

logger = logging.getLogger("nascence.idle_prompt_capture")

ENV_FLAG = "NASCENCE_CAPTURE_IDLE_PROMPTS"
SOURCE = "inner_monologue.idle_thought"
KEEP_DAYS = 30          # the design needs two weeks of rows; roughly 10 MB a day
_DIR = Path(__file__).resolve().parent.parent / "data" / "idle_prompt_capture"
_DAY_FILE = re.compile(r"^\d{4}-\d{2}-\d{2}\.jsonl$")


def capture_enabled() -> bool:
    return os.environ.get(ENV_FLAG, "0").strip().lower() in ("1", "true", "on", "yes")


def capture(system_prompt: str, user_prompt: str, *, source: str, cycle_id: str = "", parts=None,
            mid_thread=None, wandering=None) -> bool:
    """Append one whole request if the flag is on. Returns True if a row was written. Never raises."""
    try:
        if source != SOURCE or not capture_enabled() or not user_prompt:
            return False
        from core import profile
        folder = profile.guard_path(_DIR)
        now = time.time()
        path = folder / (time.strftime("%Y-%m-%d", time.localtime(now)) + ".jsonl")
        new_day = not path.exists()
        folder.mkdir(parents=True, exist_ok=True)
        row = {"ts": round(now, 1), "cycle": cycle_id, "source": source,
               "mid_thread": None if mid_thread is None else bool(mid_thread),
               "wandering": None if wandering is None else bool(wandering),
               "part_chars": [len(p) for p in (parts or []) if isinstance(p, str)],
               "system_prompt": system_prompt or "", "user_prompt": user_prompt}
        with open(path, "a", encoding="utf-8") as f:
            f.write(json.dumps(row) + "\n")
        if new_day:
            days = sorted(p for p in folder.iterdir() if _DAY_FILE.match(p.name))
            for old in days[:-KEEP_DAYS]:
                old.unlink()
        return True
    except Exception as exc:                    # observe-only: never reaches cognition
        logger.debug("[idle_prompt_capture] failed (non-fatal): %s", exc)
        return False
