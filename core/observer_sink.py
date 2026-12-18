"""Where a judge's verdict goes instead of into Du's chain (BUILD_PLAN M0 / M6, founder principle: a judge never feeds Du).

`observe(pid, verdict, payload=None, site="")` appends one JSON line to `data/observer/judge_verdicts.jsonl`:
{ts, pid, site, verdict, payload}. Text is stored whole. The folder is created on first use, so nothing exists on disk
until a switched-on caller writes. Nothing in Du's prompts reads this file; it is for the observer (founder, reviews).

Never raises: a failed write is logged at debug level and returns False. Callers decide whether to call (their own
`flow_switch.on("obs_x")` check); this module has no switch of its own. `_SINK_F` is a module-level path so tests
monkeypatch it.
"""
from __future__ import annotations

import json
import logging
import threading
import time
from pathlib import Path

logger = logging.getLogger("nascence.observer_sink")

_DATA = Path(__file__).resolve().parent.parent / "data"
_SINK_F = _DATA / "observer" / "judge_verdicts.jsonl"     # tests monkeypatch this
_lock = threading.Lock()


def observe(pid, verdict, payload=None, site: str = "") -> bool:
    """Append one verdict row for the observer. Returns True when the row was written. Never raises."""
    try:
        path = Path(_SINK_F)
        try:
            from core import profile
            path = profile.guard_path(path)        # the write fence: a non-live importer may not write live data/
        except ImportError:
            pass
        row = {"ts": round(time.time(), 1), "pid": str(pid or ""), "site": str(site or ""),
               "verdict": verdict, "payload": payload}
        line = json.dumps(row, ensure_ascii=False, default=str)
        with _lock:
            path.parent.mkdir(parents=True, exist_ok=True)
            with open(path, "a", encoding="utf-8", newline="\n") as f:
                f.write(line + "\n")
        return True
    except Exception as e:
        try:
            logger.debug("[observer_sink] observe failed (%s): %s", site, e)
        except Exception:
            pass
        return False
