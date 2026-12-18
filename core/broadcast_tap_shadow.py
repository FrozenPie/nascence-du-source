"""B2s shadow: what a SECOND broadcast consumer would have received (J-4422, plan memory_review_adoption).
OBSERVE-ONLY. core/broadcast.py has one live consumer (the idle monologue, which removes the item). This adds two
read-only taps, one at reply-time context assembly (executive prompt) and one at the critic prompt. Each tap peeks
the fresh buffer (never consumes, never writes it) and appends one row to data/broadcast_tap_shadow.jsonl with
the items it WOULD have injected and when. Nothing is injected, nothing reads this log at runtime, and there is no
readout to Du (D-0434). Founder instruction 2026-11-19: shadow only; promotion is a separate ruling.

Flag: NASCENCE_BROADCAST_TAP_SHADOW (default ON, '0' disables). Read at import (restart-gated). Fail-open."""
from __future__ import annotations

import json
import logging
import os
import re
import time
from pathlib import Path

logger = logging.getLogger(__name__)
ENABLED = os.environ.get("NASCENCE_BROADCAST_TAP_SHADOW", "1") != "0"
_LOG = Path(__file__).resolve().parent.parent / "data" / "broadcast_tap_shadow.jsonl"
SITES = ("reply_context", "critic_prompt")
_WORD = re.compile(r"[a-z]{4,}")


def _overlap(a: str, b: str) -> float:
    """Pure. Share of a's 4+ letter words that also occur in b (a crude topical-fit signal, logged only)."""
    wa = set(_WORD.findall((a or "").lower()))
    if not wa:
        return 0.0
    return round(len(wa & set(_WORD.findall((b or "").lower()))) / len(wa), 3)


def build_row(site: str, items: list, stimulus: str, cycle_id: str = "", now: float | None = None) -> dict:
    """Pure. One shadow row: the fresh items this site would have injected, with age and topical overlap."""
    now = time.time() if now is None else now
    would = [{"kind": it.get("kind", "?"), "age_s": round(now - it.get("ts", now), 1),
              "overlap": _overlap(it.get("content", ""), stimulus), "content": (it.get("content") or "")[:160]}
             for it in items if isinstance(it, dict)]
    return {"ts": round(now, 1), "site": site, "cycle": str(cycle_id)[:36], "n_would": len(would), "would": would}


def tap(site: str, state) -> None:
    """Shadow tap, called with one line from a prompt builder. Never raises, never injects, never consumes."""
    if not ENABLED:
        return
    try:
        from core import broadcast, profile
        row = build_row(site, broadcast.peek(), getattr(state, "raw_input", "") or "",
                        getattr(state, "cycle_id", ""))
        path = profile.guard_path(_LOG)
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path, "a", encoding="utf-8") as f:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
    except Exception as exc:
        logger.debug("[broadcast_tap_shadow] skipped: %s", exc)


def summary(rows: list[dict]) -> dict:
    """Pure measure over rows: per site, taps, taps with something to offer, items offered, mean overlap."""
    out: dict = {}
    for site in SITES:
        rs = [r for r in rows if r.get("site") == site]
        ov = [w["overlap"] for r in rs for w in r.get("would", [])]
        out[site] = {"taps": len(rs), "taps_with_items": sum(1 for r in rs if r.get("n_would")),
                     "items": len(ov), "mean_overlap": round(sum(ov) / len(ov), 3) if ov else 0.0}
    return out
