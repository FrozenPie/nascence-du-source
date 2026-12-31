"""J-6268 (D-1563, travis 2026-12-18; F-7341): the Follow Line follows judge (key "follows", prompt _JUDGE_B_SYS in
core/follow_line.py) may be seated on gemma-26B at :11442 instead of the shared judge seat (falcon3 :11440).

One key only: the other follow_line keys (cuts, supported) and every other judge_panel caller keep JUDGE_1/JUDGE_2
(D-1453, D-1039). The seat is a single voter (judge_panel.rule_detail(judge_url=...)), so the one gemma answer fills both seats.

Flag NASCENCE_FOLLOWS_JUDGE_GEMMA=1 switches it on; default off = byte-for-byte the old behaviour. It also only applies while
the :11442 hub is the gemma engine (core.dreamer_engine.is_gemma()); otherwise it falls back to the shared seat.
Defeater (D-1563): revisit if gemma on :11442 is replaced or unavailable on the judge seat, or if a live read shows its
real-yes share on follows under half.
"""
from __future__ import annotations

import os

FLAG = "NASCENCE_FOLLOWS_JUDGE_GEMMA"


def judge_url() -> "str | None":
    """The hub URL that is the single voter for the follows key, or None to keep the shared judge seats. Never raises."""
    try:
        if os.environ.get(FLAG, "").strip().lower() not in ("1", "true", "yes", "on"):
            return None
        from core import dreamer_engine as _dreamer
        if not _dreamer.is_gemma():
            return None
        return f"http://127.0.0.1:{_dreamer.PORT}"
    except Exception:
        return None
