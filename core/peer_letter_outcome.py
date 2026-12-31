"""Peers: did the letter go out? (D-1528, Travis 2026-12-13: keep one notes section per part, "as long as we get to
see that it does and it does not silently fail"). Every delivery attempt leaves one row in
data/peer_letter_outcomes.jsonl; a letter that did not go also logs a WARNING starting "NO LETTER".
Read-only for Du: nothing he reads comes from this file."""
from __future__ import annotations

import contextvars
import json
import logging
import time
from pathlib import Path

logger = logging.getLogger("nascence")

NAME = "peer_letter_outcomes.jsonl"
NOT_DUE = "not due"
_WHY: contextvars.ContextVar = contextvars.ContextVar("peer_letter_why", default=None)


def why(reason: str) -> None:
    """The step that stops a letter says why, just before it returns."""
    _WHY.set(reason)


def reset() -> None:
    _WHY.set(None)


def reason() -> str:
    return _WHY.get() or "no reason recorded (look for a [peers] line just above in the log)"


def record(path: Path, persona: str, sent: bool, why_not: str = "") -> None:
    if not sent:
        logger.warning("[peers] NO LETTER from %s: %s", persona, why_not)
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        row = {"ts": round(time.time(), 3), "persona": persona, "sent": sent}
        if not sent:
            row["why"] = why_not
        with open(path, "a", encoding="utf-8") as f:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
    except Exception as exc:
        logger.warning("[peers] could not record the letter outcome for %s: %s", persona, exc)


def lines(path: Path, now: float | None = None) -> tuple[list[str], list[str]]:
    """(one line per correspondent ever tried, flag lines for those whose LATEST attempt did not send)."""
    if not path.exists():
        return ["no letter attempt recorded yet"], []
    now = time.time() if now is None else now
    last: dict = {}
    sent_ts: dict = {}
    misses: dict = {}
    for raw in path.read_text(encoding="utf-8").splitlines():
        try:
            r = json.loads(raw)
            k = r["persona"]
        except Exception:
            continue
        last[k] = r
        if r.get("sent"):
            sent_ts[k], misses[k] = r.get("ts", 0), 0
        else:
            misses[k] = misses.get(k, 0) + 1
    out, flags = [], []
    for k in sorted(last):
        got = f"last sent {(now - sent_ts[k]) / 3600:.0f}h ago" if k in sent_ts else "never sent since recording began"
        if last[k].get("sent"):
            out.append(f"{k}: {got}")
        else:
            line = f"{k}: NOT SENT {misses[k]} time(s) running ({got}): {last[k].get('why', '?')}"
            out.append(line)
            flags.append("peer letter " + line)
    return out, flags
