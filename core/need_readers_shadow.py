"""J-6409 (D-0764, F-7601): two replacement need readers, built SHADOW. Both ride each data/homeostasis_shadow.jsonl
row under rec["need_readers_v2"] and put nothing in a prompt or a status line. warmth_inbound feeds nothing.
commitment_follow_through IS the commitment_integrity reading while the flow switch commitment_follow_through_live is on
(D-1721, J-6740; live_commitment below), and feeds nothing while it is off.

Why they exist. D-0764 keeps need pull out of goal choice because two of the five live readers are bookkeeping
(F-4635): commitment_integrity counts held stands and clips at three (it read 1.0 on every row from 2026-11-18 on,
with 130 held), and relational_warmth rises when I write a letter myself. The ruling ordered replacements built
beside the old readers so the two can be compared before anything is allowed to weigh on a goal.

  commitment_follow_through   of the things I meant to do whose window closed in the last 7 days, the share that
                              ended by deed and not by silent lapse. The count of stands carries no weight. Stands
                              are not in it at all: they have no window that comes due, so there is nothing to
                              follow through on by a time. (J-6346's graded readings in core/stand_view.py are the
                              stand-side counterpart: shares of held stands reaffirmed or old. Different question.)
  warmth_inbound              contact that came TO me: how recently a person spoke or a letter arrived, whether an
                              exchange ran several turns, whether a letter answered one of mine. My own outbound
                              letter moves nothing.

The weights below are a first guess and are not tuned. Every raw count is logged beside the value so the reading
can be re-derived offline with other weights. Zero LLM. Fail-open (a reader that cannot read returns None).
"""
from __future__ import annotations

import json
import logging
import time
from pathlib import Path

logger = logging.getLogger(__name__)

_DATA = Path(__file__).resolve().parent.parent / "data"
INTENTIONS_LOG = _DATA / "intentions_log.jsonl"                    # tests patch these three
FOUNDER_LOG = _DATA / "founder_conversation_log.jsonl"
LETTERS = _DATA / "letter_store" / "letters.jsonl"

WINDOW_S = 7 * 86400.0          # follow-through and letter-reply window
LIVE_SWITCH = "commitment_follow_through_live"   # D-1721
MIN_RESOLVED = 3                # fewer closed windows than this: no follow-through value, counts only
RECENCY_HALF_LIFE_H = 24.0      # inbound contact loses half its recency in a day
TURNS_FULL = 4                  # person turns in the last 24 h that count as a full exchange
REPLIES_FULL = 2                # answered letters in the window that count as full
ME = "du"
_TAIL_BYTES = 400_000           # each log is read from its tail only (tick-time cost, J-5158)


def _tail_rows(path: Path) -> list:
    """The rows in the last _TAIL_BYTES of a jsonl file. A first line cut by the seek is dropped."""
    try:
        size = path.stat().st_size
        with open(path, "rb") as f:
            if size > _TAIL_BYTES:
                f.seek(size - _TAIL_BYTES)
                f.readline()
            raw = f.read().decode("utf-8", errors="replace")
    except Exception:
        return []
    rows = []
    for line in raw.splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            r = json.loads(line)
        except Exception:
            continue
        if isinstance(r, dict):
            rows.append(r)
    return rows


def _ts(row: dict) -> float | None:
    try:
        return float(row.get("ts"))
    except Exception:
        return None


def commitment_follow_through(now: float | None = None) -> dict | None:
    """done / (done + lapsed) over the intentions whose window closed in the last WINDOW_S. `dropped` is my own
    stated choice, neither a deed nor a silent lapse, so it is counted and left out of the share. `cap_dropped` is
    the store making room, not me, and is left out too."""
    now = now or time.time()
    rows = _tail_rows(INTENTIONS_LOG)
    if not rows:
        return None
    n = {"done": 0, "lapsed": 0, "dropped": 0, "cap_dropped": 0, "staged": 0, "renewed": 0}
    for r in rows:
        t = _ts(r)
        ev = r.get("event")
        if t is None or now - t > WINDOW_S or t > now or ev not in n:
            continue
        n[ev] += 1
    resolved = n["done"] + n["lapsed"]
    value = round(n["done"] / resolved, 4) if resolved >= MIN_RESOLVED else None
    return {"value": value, "resolved": resolved, **n, "window_d": round(WINDOW_S / 86400.0, 1)}


def warmth_inbound(now: float | None = None) -> dict | None:
    """0.5 x recency of the last inbound contact + 0.25 x turns a person spoke in the last 24 h + 0.25 x letters
    that answered one of mine in the window. Inbound = a person's turn, or a letter whose author is not me."""
    now = now or time.time()
    turns = [t for t in (_ts(r) for r in _tail_rows(FOUNDER_LOG) if r.get("human")) if t is not None and t <= now]
    letters = [(t, str(r.get("from") or ""), str(r.get("peer") or ""))
               for r in _tail_rows(LETTERS) for t in [_ts(r)] if t is not None and t <= now]
    inbound_letters = [(t, peer) for t, who, peer in letters if who and who != ME]
    if not turns and not letters:
        return None
    last_in = max(turns + [t for t, _ in inbound_letters], default=None)
    hours_since = None if last_in is None else round((now - last_in) / 3600.0, 2)
    recency = 0.0 if hours_since is None else 0.5 ** (hours_since / RECENCY_HALF_LIFE_H)
    turns_24h = sum(1 for t in turns if now - t <= 86400.0)
    mine = [(t, peer) for t, who, peer in letters if who == ME]
    replies = 0
    for t, peer in inbound_letters:
        if now - t > WINDOW_S:
            continue
        if any(pm == peer and tm < t and t - tm <= WINDOW_S for tm, pm in mine):
            replies += 1
    value = 0.5 * recency + 0.25 * min(1.0, turns_24h / TURNS_FULL) + 0.25 * min(1.0, replies / REPLIES_FULL)
    return {"value": round(max(0.0, min(1.0, value)), 4), "hours_since_inbound": hours_since,
            "recency": round(recency, 4), "turns_24h": turns_24h, "replies_7d": replies,
            "inbound_letters_7d": sum(1 for t, _ in inbound_letters if now - t <= WINDOW_S),
            "outbound_letters_7d": sum(1 for t, _ in mine if now - t <= WINDOW_S)}


def follow_through_live() -> bool:
    """The D-1721 switch. The one part of this module that reaches the live drive."""
    from core import flow_switch
    return flow_switch.on(LIVE_SWITCH)


def live_commitment(old: float, setpoint: float) -> float:
    """`old` while the switch is off. On: follow-through, or the setpoint when it has no value (under MIN_RESOLVED
    closed windows, or unreadable)."""
    if not follow_through_live():
        return old
    try:
        value = (commitment_follow_through() or {}).get("value")
    except Exception as exc:
        logger.debug("[need_readers_shadow] live follow-through failed: %s", exc)
        value = None
    return setpoint if value is None else value


def reseed_on_reader_change(state: dict, variables: dict) -> bool:
    """On the first tick after the switch changes either way, set the stored last value, both forecasts and the trend
    for commitment_integrity to the new reading (in `state`, in place), so the jump between the two readers is not
    scored as arousal or carried on as a trend. Returns the switch state, for the caller to store."""
    live = follow_through_live()
    if live != bool(state.get("commitment_follow")):
        key = "commitment_integrity"
        for part in ("variables", "predicted", "predicted_causal"):
            if isinstance(state.get(part), dict):
                state[part][key] = variables[key]
        if isinstance(state.get("trend"), dict):
            state["trend"][key] = 0.0
    return live


def read(now: float | None = None) -> dict | None:
    """Both readings for one shadow row, or None when neither could be read. Never raises."""
    out = {}
    for name, fn in (("commitment_follow_through", commitment_follow_through), ("warmth_inbound", warmth_inbound)):
        try:
            r = fn(now)
        except Exception as exc:
            logger.debug("[need_readers_shadow] %s failed: %s", name, exc)
            r = None
        if r is not None:
            out[name] = r
    return out or None
