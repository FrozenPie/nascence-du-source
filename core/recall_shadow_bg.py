"""Off-hot-path helpers pulled out of core/orchestrator.py (F-5457 / F-5458, 2026-11-21).

1. `run_recall_shadows`: the six observe-only recall shadows (M2, Lens 1/2/3, key shadow, chapter descent)
   used to be awaited one after another inside `_retrieve_memory`, ~2.3 s per turn of pure logging on the
   user-facing path. They feed nothing into cognition, so the orchestrator now snapshots their inputs and runs
   them as ONE tracked background task. They still run one after another inside that task (they were kept
   sequential on purpose so they never race each other's log files, J-0280), and a module lock keeps two
   cycles' shadow tasks from overlapping, so the old "never concurrent" property holds.

2. `recent_jsonl_records`: newest-first reader for an append-only, time-ordered jsonl, so a "last N hours"
   lookback does not parse the whole file every cycle (`_load_recurring_patterns` took ~91 ms on a 9.9 MB log).
"""
from __future__ import annotations

import asyncio
import json
import logging
from pathlib import Path
from typing import Any, Iterator

logger = logging.getLogger("nascence.recall_shadow_bg")

_SHADOW_LOCK: asyncio.Lock | None = None


def _lock() -> asyncio.Lock:
    global _SHADOW_LOCK
    if _SHADOW_LOCK is None:
        _SHADOW_LOCK = asyncio.Lock()
    return _SHADOW_LOCK


async def run_recall_shadows(query_text: str, cur_ids: list, frags_snapshot: tuple, keys: Any,
                             bias_vec: Any, beta: float, cycle_id: str, input_type: str) -> None:
    """Run the six recall shadows in order, each fail-open, off the hot path. Inputs are snapshots taken by
    the caller; nothing here touches CognitiveState."""
    async with _lock():
        try:
            from core import associative_recall as _ar
        except Exception as exc:
            _ar = None
            logger.debug("[memory] shadows: associative_recall import failed (non-fatal): %s", exc)
        if _ar is not None:
            for _name in ("shadow_compare", "shadow_compare_lens1", "shadow_compare_lens2", "shadow_compare_lens3"):
                try:
                    await asyncio.to_thread(getattr(_ar, _name), query_text, cur_ids)
                except Exception as exc:
                    logger.debug("[memory] %s skipped (non-fatal): %s", _name, exc)
        try:
            from core.memory import key_shadow as _ks
            await asyncio.to_thread(
                _ks.shadow_compare_keys, query_text, keys, keys.time_bias, bias_vec, beta,
                list(cur_ids), cycle_id, input_type)
        except Exception as exc:
            logger.debug("[memory] key shadow skipped (non-fatal): %s", exc)
        try:
            from core import chapter_descent_shadow as _cds
            await asyncio.to_thread(_cds.shadow_descent, frags_snapshot, query_text, cycle_id, input_type)
        except Exception as exc:
            logger.debug("[memory] chapter descent shadow skipped (non-fatal): %s", exc)


def recent_jsonl_records(path: Path, cutoff: float, chunk_size: int = 65536) -> Iterator[dict]:
    """Yield records newest-first until one has ts < cutoff. Assumes the file is time-ordered (appended); a
    record with no ts reads as 0 and stops the scan, same as 'older than cutoff'. Bad lines are skipped."""
    with open(path, "rb") as f:
        f.seek(0, 2)
        pos = f.tell()
        buf = b""
        while pos > 0:
            step = min(chunk_size, pos)
            pos -= step
            f.seek(pos)
            buf = f.read(step) + buf
            lines = buf.split(b"\n")
            buf = lines[0]            # possibly a partial line; completed by the next (earlier) chunk
            for raw in reversed(lines[1:]):
                if not raw.strip():
                    continue
                try:
                    rec = json.loads(raw)
                except (ValueError, UnicodeDecodeError):
                    continue
                if not isinstance(rec, dict):
                    continue
                if rec.get("ts", 0) < cutoff:
                    return
                yield rec
        if buf.strip():               # the very first line of the file
            try:
                rec = json.loads(buf)
            except (ValueError, UnicodeDecodeError):
                return
            if isinstance(rec, dict) and rec.get("ts", 0) >= cutoff:
                yield rec
