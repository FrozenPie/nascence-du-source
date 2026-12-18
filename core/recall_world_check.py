"""
Nascence -- the WORLD check on a recall (part B of docs/staged/memory_correctness_check.md, J-5846). No model.

A reply that says where a thing is now ("the soap is in the study", "I left the pebble in the garden") is a claim the
world can settle: the next time something is observed at that place (Du has gone there and looked), the thing is
either there or it is not. SHADOW: claims and verdicts go to data/logs/recall_world_check.jsonl and nowhere else. No
wager is fed, nothing reaches a prompt or a percept (D-0434). The world stores are read, never written.

Deliberately narrow: present-state statements only, a tracked object named by all the content words of its name, one
place in the sentence. A sentence with a negation, a question, a wish, a condition or a future is skipped.

Honest limits: the world is read when the check runs, not at the instant he looked, so a thing moved in between is
scored on where it is now. Looking at one thing at a place counts as having gone there.
"""
from __future__ import annotations

import json
import logging
import re
import time
from pathlib import Path

from core import profile

logger = logging.getLogger("nascence.recall_world_check")

RECALL_WORLD_CHECK = True          # shadow log only; there is no feed path in this module
SOURCE_TAG = "world_store"
SETTLE_MIN_INTERVAL_S = 120.0
_DATA = Path(__file__).parent.parent / "data"
_LOG = _DATA / "logs" / "recall_world_check.jsonl"
_WORLD = _DATA / "world_substrate.json"
_last_settle = 0.0

_PLACE_RE = re.compile(r"\b(?:in|on|at|by)\s+(?:the|my)\s+(study|garden|shore|beach|woods?)\b", re.I)
_PLACES = {"study": "study", "garden": "garden", "shore": "shore", "beach": "shore", "wood": "wood", "woods": "wood"}
_STATE_RE = re.compile(r"\b(?:is|are|lies|lie|sits|sit|rests|rest|stands|stand)\b|\bI(?:'ve| have)? (?:left|put|kept|set|placed)\b", re.I)
_SKIP_RE = re.compile(r"\?|n't\b|\b(?:not|no|never|if|would|could|might|may|will|shall|should|want|wish|perhaps|maybe|"
                      r"going to|like|as though|was|were)\b", re.I)
_STOP = {"a", "an", "the", "of", "for", "with", "and", "in", "on", "to", "its", "my"}


def _words(text: str) -> set:
    return {w[:-1] if len(w) > 3 and w.endswith("s") else w
            for w in re.findall(r"[a-z]+", text.lower()) if w not in _STOP}


def _world(path: Path) -> list[dict]:
    try:
        return list(json.loads(path.read_text(encoding="utf-8")).values())
    except Exception:
        return []


def claims_in(output: str, objects: list[dict]) -> list[dict]:
    """[{"thing", "place", "sentence"}] for the reply. The longest matching object name wins within a sentence."""
    names = {str(o.get("name") or ""): _words(str(o.get("name") or "")) for o in objects}
    found = []
    for sent in re.split(r"(?<=[.!?])\s+|\n+", output or ""):
        places = {_PLACES[p.lower()] for p in _PLACE_RE.findall(sent)}
        if len(places) != 1 or _SKIP_RE.search(sent) or not _STATE_RE.search(sent):
            continue
        have = _words(sent)
        hits = [n for n, w in names.items() if w and w <= have]
        for n in hits:
            if not any(names[n] < names[m] for m in hits):
                found.append({"thing": n, "place": next(iter(places)), "sentence": sent.strip()})
    return found


def verdict(claim: dict, objects: list[dict]) -> tuple[float, float] | None:
    """(outcome, looked_ts) once something was observed at the claimed place after the claim, else None."""
    looks = [float(r.get("timestamp") or 0) for o in objects if o.get("location") == claim["place"]
             for r in (o.get("observations") or [])]
    looks = [t for t in looks if t > float(claim["ts"])]
    if not looks:
        return None
    there = any(o.get("name") == claim["thing"] and o.get("location") == claim["place"] for o in objects)
    return (1.0 if there else 0.0), min(looks)


def on_cycle(cycle_id: str, output: str, *, wager: bool = False, now: float | None = None,
             log_path: Path | None = None, world_path: Path | None = None, force: bool = False) -> list[dict]:
    """One call per responded cycle: note new place claims, settle older ones (throttled). Returns rows written."""
    global _last_settle
    if not RECALL_WORLD_CHECK:
        return []
    try:
        now = time.time() if now is None else now
        log = profile.guard_path(Path(log_path) if log_path is not None else _LOG)
        world = Path(world_path) if world_path is not None else _WORLD
        due = force or now - _last_settle >= SETTLE_MIN_INTERVAL_S
        may_claim = bool(output and _PLACE_RE.search(output))
        if not (due or may_claim):
            return []
        objects = _world(world)
        if not objects:
            return []
        written = [{"kind": "claim", "ts": round(now, 3), "cycle_id": cycle_id, "wager": bool(wager), **c}
                   for c in (claims_in(output, objects) if may_claim else [])]
        if due:
            _last_settle = now
            from core.shadow_log import tail_rows
            rows = tail_rows(log, 600) if log.exists() else []
            done = {(r.get("cycle_id"), r.get("thing"), r.get("place")) for r in rows if r.get("kind") == "verdict"}
            for r in rows:
                key = (r.get("cycle_id"), r.get("thing"), r.get("place"))
                if r.get("kind") != "claim" or key in done:
                    continue
                v = verdict(r, objects)
                if v is None:
                    continue
                done.add(key)
                written.append({"kind": "verdict", "ts": round(now, 3), "cycle_id": r.get("cycle_id"),
                                "thing": r.get("thing"), "place": r.get("place"), "wager": r.get("wager"),
                                "claim_ts": r.get("ts"), "looked_ts": v[1], "measured": v[0],
                                "outcome_source": SOURCE_TAG, "fed": False})
        if written:
            from core import shadow_log
            for row in written:
                shadow_log.append(log, row)
        return written
    except profile.NonLiveWriteError as exc:
        logger.debug("[recall_world] refused (non-fatal): %s", exc)
        return []
    except Exception as exc:
        logger.debug("[recall_world] failed (non-fatal): %s", exc)
        return []
