"""Stand view (J-5700, plan stand_kinds_and_accumulation P2 slice 1): one read helper over the active stands.

`tier(stand)` and `select(stands, thought, k)` are derived at read time and never stored on a stand. Two consumers use
it, each behind its own factory-flow switch (OFF by default, so today's value or pick is returned unchanged):

    stand_view_integrity  homeostasis._read_commitment: a graded value instead of the one that clips at 3 held stands.
    stand_view_anchor     concerns and the peers witness: a recent held stand, rotated, instead of the oldest.

With the switch off or on, a row with the old and the new answer goes to data/logs/stand_view_shadow.jsonl whenever
they change. Nothing reads that file inside Du, no model is called, and no ledger or active-set row is written.
The scan prompt (consumer 1) is not built: D-1318 is open.

An unlabelled or `unclear` load-bearing stand counts as `held`: it is not known to be an insight, and today's code
treats it as held. `standing` also needs a judged deed link; the judge has not passed (J-4449 / J-4514), so the rung
is empty and consumers fall back to `held`.
"""
from __future__ import annotations

import json
import logging
import math
import time
from pathlib import Path

logger = logging.getLogger(__name__)

SHADOW_LOG = Path(__file__).resolve().parent.parent / "data" / "logs" / "stand_view_shadow.jsonl"   # tests patch this

# Ladder thresholds, from the 61 practice/value rows of the second-look log on 2026-12-08: none had been reaffirmed
# (so N is the smallest non-zero), refused drops p75 = 2, age median 5 days / p75 9 days. Ages are of a young cohort.
MIN_REAFFIRMS = 1          # N
MIN_DROP_DENIED = 2        # M
MIN_AGE_DAYS = 7.0         # D
ROTATE_AMONG = 3           # the anchor pick rotates among this many of the best stands

_last_pick: dict = {}      # consumer -> stand id picked last
_last_row: dict = {}       # consumer -> key of the last row written


def _on(name: str) -> bool:
    try:
        from core import flow_switch
        return bool(flow_switch.on(name))
    except Exception as exc:
        logger.debug("[stand_view] switch %s unreadable (off): %s", name, exc)
        return False


def _kind(stand: dict) -> str | None:
    if stand.get("kind"):
        return stand["kind"]
    try:
        from core.commitment_ledger import _stand_kind
        return _stand_kind(str(stand.get("id", "")))
    except Exception:
        return None


def _tenured(stand: dict, now: float) -> bool:
    return (int(stand.get("reaffirmed", 0) or 0) >= MIN_REAFFIRMS
            and int(stand.get("drop_denied", 0) or 0) >= MIN_DROP_DENIED
            and (now - float(stand.get("held_since") or now)) >= MIN_AGE_DAYS * 86400)


def tier(stand: dict, deed_linked: bool = False, now: float | None = None) -> str:
    """candidate | held | standing. `deed_linked` stays False until the deed-link judge passes."""
    kind = _kind(stand)
    if not stand.get("load_bearing") or kind == "insight":
        return "candidate"
    if kind in ("practice", "value") and deed_linked and _tenured(stand, now or time.time()):
        return "standing"
    return "held"


def select(stands: list, thought: str | None = None, k: int | None = None) -> list:
    """The `standing` stands (most recently reaffirmed first), else the `held` ones (newest first), at most k.
    `thought` is kept for the scan consumer, which is not built (D-1318); it does not affect the result."""
    rows = [c for c in stands or [] if isinstance(c, dict) and str(c.get("statement") or "").strip()]
    tiers = [(tier(c), c) for c in rows]
    best = [c for t, c in tiers if t == "standing"]
    if best:
        best.sort(key=lambda c: float(c.get("last_reaffirmed") or c.get("held_since") or 0), reverse=True)
    else:
        best = sorted((c for t, c in tiers if t == "held"),
                      key=lambda c: float(c.get("held_since") or 0), reverse=True)
    return best if k is None else best[:k]


def _row(consumer: str, key, row: dict) -> None:
    """Append one shadow row when this consumer's answer changed. Write-fenced, never raises."""
    if _last_row.get(consumer) == key:
        return
    try:
        from core import profile
        p = profile.guard_path(SHADOW_LOG)
        p.parent.mkdir(parents=True, exist_ok=True)
        with open(p, "a", encoding="utf-8") as f:
            f.write(json.dumps({"ts": round(time.time(), 1), "consumer": consumer,
                                "thresholds": {"N": MIN_REAFFIRMS, "M": MIN_DROP_DENIED, "D_days": MIN_AGE_DAYS},
                                **row}, ensure_ascii=False) + "\n")
        _last_row[consumer] = key
    except Exception as exc:
        logger.debug("[stand_view] shadow row not written: %s", exc)


def graded_readings(stands: list, now: float | None = None) -> dict:
    """J-6346: three readings that can still move with over a hundred stands held. Recorded beside the live value in
    the shadow row only; nothing returns or reads them. Each is over the load-bearing stands."""
    held = [c for c in stands if c.get("load_bearing")]
    if not held:
        return {"share_reaffirmed": None, "reaffirms_per_held": None, "share_older_7d": None}
    now = now or time.time()
    n = len(held)
    return {"share_reaffirmed": round(sum(1 for c in held if int(c.get("reaffirmed", 0) or 0) >= 1) / n, 2),
            "reaffirms_per_held": round(sum(int(c.get("reaffirmed", 0) or 0) for c in held) / n, 2),
            "share_older_7d": round(sum(1 for c in held if now - float(c.get("held_since") or now) > 7 * 86400) / n, 2)}


def integrity(stands: list, old: float) -> float:
    """The commitment_integrity reading. Returns `old` unless the switch is on."""
    try:
        held = sum(1 for c in stands if c.get("load_bearing"))
        reaff = sum(int(c.get("reaffirmed", 0)) for c in stands)
        new = max(0.0, min(1.0, 0.2 + 0.7 * (1.0 - math.exp(-held / 4.0)) + 0.1 * min(reaff, 8) / 8.0))
        live = _on("stand_view_integrity")
        try:
            graded = graded_readings(stands)
        except Exception as exc:                      # a bad row must not cost the live switch its value
            logger.debug("[stand_view] graded readings failed: %s", exc)
            graded = {}
        _row("integrity", (held, reaff, live, *graded.values()),
             {"old": round(old, 4), "new": round(new, 4), "load_bearing": held, "reaffirmed_total": reaff,
              "tier_held_or_better": len(select(stands)), "graded": graded, "live": live})
        return new if live else old
    except Exception as exc:
        logger.debug("[stand_view] integrity failed (old value kept): %s", exc)
        return old


def anchor_pick(consumer: str, stands: list, old: dict | None) -> dict | None:
    """The stand a consumer anchors on. Returns `old` unless the switch is on and there is a stand to give."""
    try:
        top = select(stands, k=ROTATE_AMONG)
        new = next((c for c in top if c.get("id") != _last_pick.get(consumer)), top[0] if top else None)
        if new:
            _last_pick[consumer] = new.get("id")
        live = _on("stand_view_anchor")
        old_id = (old or {}).get("id")
        _row(consumer, (old_id, tuple(c.get("id") for c in top), live),
             {"old_id": old_id, "new_id": (new or {}).get("id"), "top_ids": [c.get("id") for c in top],
              "new_tier": tier(new) if new else None, "live": live})
        return new if (live and new) else old
    except Exception as exc:
        logger.debug("[stand_view] anchor pick failed (old pick kept): %s", exc)
        return old
