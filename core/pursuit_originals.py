"""
core/pursuit_originals.py - Du's originals at the pursuit advance panel (P-0100), kept whole. J-5393 / F-6310.

The panel (core/pursuits.judge_pending) confirms or refutes whether one of his thoughts advanced a pursuit. A
confirm overwrites the pursuit's `standing`; a refute, a drop (judge unavailable too often), a queue overflow or
the eviction of a dormant pursuit removes the nominated thought. data/pursuits_judged.jsonl keeps only
200-character cuts of the thought and the prior standing and is trimmed to 3000 rows. The founder accepted this
judge as a live exception (docs/reviews/factory_flow/JUDGE_EXCEPTIONS.md) on condition that his originals survive.

This module is that record: data/pursuits_originals.jsonl, append-only, one row per panel outcome, holding the
WHOLE thought, the WHOLE previous standing and the new standing if there is one. Nothing here is ever sliced,
trimmed or rotated. No model reads this file and nothing reads it back into the panel: it is record-keeping
only, so there is no switch. Every failure (a disk error, a non-live process refused by the write fence) is
logged at debug and changes nothing for the caller.

Join key: `thought_sha` (the same id pursuits_judged.jsonl and the pending item carry) plus `pursuit_id`.
"""
from __future__ import annotations

import json
import logging
import time
from pathlib import Path

logger = logging.getLogger("nascence.pursuit_originals")

FILE_NAME = "pursuits_originals.jsonl"

# The outcomes a row may carry. confirm / refute = the panel ruled; drop = the judge was unavailable past the
# retry limit; discard_unjudged = the nomination left the queue without ever reaching the judge (queue overflow);
# evicted_unjudged = its dormant pursuit was evicted from the register while the nomination still waited.
VERDICTS = ("confirm", "refute", "drop", "discard_unjudged", "evicted_unjudged")


def path_for(data_dir) -> Path:
    return Path(data_dir) / FILE_NAME


def build_row(p: dict, item: dict, verdict: str, *, sha: str = "", how=None, why=None, ts: "float | None" = None) -> dict:
    """The record for one outcome (pure: no I/O). Call it BEFORE the pursuit is changed, so `previous_standing`
    is the standing a confirm is about to replace. All texts are stored whole."""
    p = p if isinstance(p, dict) else {}
    item = item if isinstance(item, dict) else {}
    thought = item.get("thought")
    thought = thought if isinstance(thought, str) else ("" if thought is None else str(thought))
    prev = p.get("standing")
    prev = prev if isinstance(prev, str) else ("" if prev is None else str(prev))
    nominated = item.get("prior_standing")
    nominated = nominated if isinstance(nominated, str) else ("" if nominated is None else str(nominated))
    return {"ts": float(ts if ts is not None else time.time()),
            "pursuit_id": p.get("id"),
            "question": p.get("question") or "",
            "thought_sha": str(sha or item.get("thought_sha") or ""),
            "thought_ts": item.get("ts"),
            "verdict": str(verdict),
            "thought": thought,                                   # his thought, whole
            "previous_standing": prev,                            # the pursuit's standing at this outcome, whole
            "standing_at_nomination": nominated,                  # what the judge was shown as the prior position
            "new_standing": (thought if verdict == "confirm" else None),
            "how": how, "why": (why if isinstance(why, str) else None),
            "cycle_id": str(item.get("cycle_id") or ""),          # the conversation cycle, not this thought (F-3700)
            "train_id": str(item.get("train_id") or ""),
            "tries": item.get("tries", 0)}


def keep(data_dir, p: dict, item: dict, verdict: str, *, sha: str = "", how=None, why=None,
         ts: "float | None" = None) -> bool:
    """Append one whole-text row to <data_dir>/pursuits_originals.jsonl. True if written. Never raises."""
    try:
        from core import profile
        path = profile.guard_path(path_for(data_dir))     # a non-live process (a test, a lab) is refused, not redirected
        row = build_row(p, item, verdict, sha=sha, how=how, why=why, ts=ts)
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path, "a", encoding="utf-8") as f:
            f.write(json.dumps(row, ensure_ascii=False, default=str) + "\n")
        return True
    except Exception as exc:                               # includes profile.NonLiveWriteError
        logger.debug("[pursuit-originals] not written (non-fatal): %r", exc)
        return False


def rows(data_dir, thought_sha: str = "", pursuit_id: str = "") -> list:
    """READER for tools and tests (no model path): rows oldest first, optionally filtered. [] on any error."""
    out = []
    try:
        with open(path_for(data_dir), "r", encoding="utf-8") as f:
            for ln in f:
                try:
                    r = json.loads(ln)
                except Exception:
                    continue
                if thought_sha and r.get("thought_sha") != thought_sha:
                    continue
                if pursuit_id and r.get("pursuit_id") != pursuit_id:
                    continue
                out.append(r)
    except Exception:
        return []
    return out
