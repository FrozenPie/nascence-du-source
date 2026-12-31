"""
Nascence - Journal Observation Shadow (J-3680, follow-up to J-2987 / F-4296).

Different-family grader for field-journal entries logged in data/journal_observation_log.jsonl
(row: ts, target, scene, impulse, entry, impulse_in_prompt). The entry was written by the writing model;
it is NEVER graded by that model. Grading goes through left_lane.grade_gist_faithfulness (the local
judge hub, gemma family at :11439, not Ramses) against [scene[:700]], with
memory_levels.verify_invention_claims as the deterministic backstop for the judge's 'invented' list.

OBSERVE-ONLY, fail-open, manual trigger (scripts/grade_journal_observations.py). No system acts on the
output later. Logs to data/journal_observation_shadow.jsonl; status() reads it back. Rows already graded
(keyed by the observation row's ts) are skipped, so reruns are idempotent.
"""
from __future__ import annotations

import logging
import time
from pathlib import Path

from core import shadow_log as _sl

logger = logging.getLogger("nascence.journal_observation_shadow")

_DATA = Path(__file__).parent.parent / "data"
_SRC = _DATA / "journal_observation_log.jsonl"
_LOG = _DATA / "journal_observation_shadow.jsonl"   # tests must temp-path both; never truncate the live files

SCENE_CHARS = 700


async def grade_row(row: dict, log_path: Path | None = None) -> dict | None:
    """Grade one observation row; returns the logged shadow row or None. Fail-open."""
    try:
        from core import left_lane
        from core import memory_levels as _ml

        entry = (row.get("entry") or "").strip()
        scene = (row.get("scene") or "")[:SCENE_CHARS]
        if not entry or not scene:
            return None
        grade = await left_lane.grade_gist_faithfulness(entry, [scene])
        ok = isinstance(grade, dict)
        invented = grade.get("invented", []) if ok else []
        claims = _ml.verify_invention_claims(invented, [scene]) if invented else []
        out = {
            "ts": round(time.time(), 1), "obs_ts": row.get("ts"), "target": row.get("target"),
            "impulse_in_prompt": row.get("impulse_in_prompt"),
            "judge_available": ok,
            "faithful": grade.get("faithful") if ok else None,
            "feedback": str(grade.get("feedback", ""))[:200] if ok else None,
            "invented_raw": invented,
            "invented_genuine": [t for t, v in claims if v == "GENUINE"],
            "invented_false_flags": [t for t, v in claims if v in ("IN_SOURCE", "CROSS_LINK")],
        }
        _sl.append(log_path or _LOG, out)
        return out
    except Exception as exc:
        logger.debug("[journal-observation-shadow] grade_row failed (non-fatal): %s", exc)
        return None


async def grade_pending(limit: int = 50, src_path: Path | None = None, log_path: Path | None = None) -> dict:
    """Grade up to `limit` observation rows not yet graded. Manual trigger only."""
    try:
        src = _sl.read_rows(src_path or _SRC)
        done = {r.get("obs_ts") for r in _sl.read_rows(log_path or _LOG)}
        todo = [r for r in src if r.get("ts") not in done][:limit]
        n = sum([1 for r in todo if await grade_row(r, log_path) is not None])
        return {"pending_before": len([r for r in src if r.get("ts") not in done]), "graded_now": n}
    except Exception as exc:
        logger.debug("[journal-observation-shadow] grade_pending failed (non-fatal): %s", exc)
        return {"pending_before": 0, "graded_now": 0}


def status(log_path: Path | None = None) -> dict:
    try:
        rows = _sl.read_rows(log_path or _LOG)
        if not rows:
            return {"graded": 0}
        ok = [r for r in rows if r.get("judge_available")]
        fs = [r["faithful"] for r in ok if isinstance(r.get("faithful"), (int, float))]
        return {
            "graded": len(rows), "judge_available_n": len(ok),
            "mean_faithful": round(sum(fs) / len(fs), 3) if fs else None,
            "genuine_inventions_total": sum(len(r.get("invented_genuine") or []) for r in rows),
            "rows_with_genuine": sum(1 for r in rows if r.get("invented_genuine")),
            "low_faithful_n": sum(1 for f in fs if f < 0.6),
        }
    except Exception:
        return {"graded": 0}
