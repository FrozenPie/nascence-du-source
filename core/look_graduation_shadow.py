"""Repeated-look graduation trigger (trigger 2), SHADOW ONLY. J-4739 / D-0995 / plan item_and_population_factories.

What it does: every SCAN_EVERY_S at most, reads world_substrate.json (Layer 3 `observations` only, never
`causal_state`), and appends to data/look_graduation_shadow.jsonl each object whose look count has crossed
LOOK_THRESHOLD, once at first crossing and again each time it has grown by REPEAT_STEP since the last row.
Each scan also writes one `scan` row with how many objects crossed and how many were excluded and why.

What it never does: deliver anything to Du (D-0434, no readout). No prompt, no seed part, no store write, no
keepsake. The only output is the jsonl and a small state file.

Excluded (tended or fixed, or already graduated): ids starting garden_plant_/garden_item_/study_item_, classes
plant/garden_item/study_item, and any object_id already present in data/keepsakes.json (kept or given).
garden_stone_* objects are not excluded by prefix on purpose: they are garden finds (class stone), not tended things.
The defeater counts the CANDIDATE list, not what the filter removed (J-6054: the removed share rises when the filter
works, because the most-looked-at objects are tended ones).

THRESHOLD: 30 looks. Measured 2026-11-21 over 711 objects: 24 have >=10, 15 have >=30, 8 have >=50. At 30 the intended
catches driftwood_17 (64) and shore_stone_682963 (61) cross, plus a handful of shore finds; at 10 the list is half
garden. Tune LOOK_THRESHOLD with a plan note, not silently.

READER (named, per D-0995): the founder or a Claude session reading it with `python -m core.look_graduation_shadow
report` (prints candidates and exclusion totals), at /du-pulse or
/plan-shadow-read time. DEFEATER (D-0995): no named reader after 14 live days, or more than half of candidates tended/fixed.

FLAG: NASCENCE_LOOK_GRADUATION_SHADOW, default ON for logging, "0" is the kill switch. There is no delivery path; adding
one would be a new decision. Restart-gated: only runs once Du's process loads the hook.
"""
from __future__ import annotations

import json
import logging
import os
import time
from pathlib import Path

logger = logging.getLogger("nascence.look_graduation_shadow")

_DATA = Path(__file__).parent.parent / "data"
_SUBSTRATE_F = _DATA / "world_substrate.json"
_KEEPSAKES_F = _DATA / "keepsakes.json"
_LOG_F = _DATA / "look_graduation_shadow.jsonl"
_STATE_F = _DATA / "look_graduation_shadow_state.json"

LOOK_THRESHOLD = 30
REPEAT_STEP = 25
SCAN_EVERY_S = 3600.0
_EXCLUDED_PREFIXES = ("garden_plant_", "garden_item_", "study_item_")
_EXCLUDED_CLASSES = {"plant", "garden_item", "study_item"}


def enabled() -> bool:
    return os.environ.get("NASCENCE_LOOK_GRADUATION_SHADOW", "1").strip().lower() not in ("0", "false", "off", "no")


def _read_json(p: Path, default):
    try:
        return json.loads(p.read_text(encoding="utf-8")) if p.exists() else default
    except Exception as exc:
        logger.debug("[look_grad] read %s failed (non-fatal): %s", p.name, exc)
        return default


def classify(object_id: str, object_class: str, kept_ids: set) -> str | None:
    """Return the exclusion reason, or None if the object is eligible."""
    if object_id.startswith(_EXCLUDED_PREFIXES) or object_class in _EXCLUDED_CLASSES:
        return "tended_or_fixed"
    if object_id in kept_ids:
        return "kept_or_given"
    return None


def scan(now: float | None = None, force: bool = False) -> dict:
    """One scan. Returns the summary row ({} if rate-limited or off). Never raises."""
    try:
        if not enabled():
            return {}
        from core import profile
        now = time.time() if now is None else now
        state = _read_json(_STATE_F, {})
        if not force and now - float(state.get("last_scan", 0)) < SCAN_EVERY_S:
            return {}
        log_path = profile.guard_path(_LOG_F)          # raises on a non-live process before any I/O (D-0179)
        state_path = profile.guard_path(_STATE_F)
        objs = _read_json(_SUBSTRATE_F, {})
        kept = {k.get("object_id") for k in _read_json(_KEEPSAKES_F, []) if isinstance(k, dict) and k.get("object_id")}
        logged = state.get("logged", {})
        rows, excl = [], {"tended_or_fixed": 0, "kept_or_given": 0}
        crossed = 0
        for oid, o in objs.items():
            n = len(o.get("observations") or [])         # Layer 3 only; causal_state never touched
            if n < LOOK_THRESHOLD:
                continue
            why = classify(oid, o.get("object_class", ""), kept)
            if why:
                excl[why] += 1
                continue
            crossed += 1
            last = int(logged.get(oid, 0))
            if last and n < last + REPEAT_STEP:
                continue
            logged[oid] = n
            rows.append({"ts": now, "kind": "candidate", "object_id": oid, "name": o.get("name", ""),
                         "object_class": o.get("object_class", ""), "location": o.get("location", ""),
                         "looks": n, "first_crossing": not last, "threshold": LOOK_THRESHOLD})
        summary = {"ts": now, "kind": "scan", "threshold": LOOK_THRESHOLD, "objects": len(objs),
                   "eligible_over_threshold": crossed, "new_rows": len(rows), "excluded": excl}
        log_path.parent.mkdir(parents=True, exist_ok=True)
        with log_path.open("a", encoding="utf-8") as f:
            for r in rows + [summary]:
                f.write(json.dumps(r, ensure_ascii=False) + "\n")
        tmp = state_path.with_suffix(".tmp")
        tmp.write_text(json.dumps({"last_scan": now, "logged": logged}), encoding="utf-8")
        from core.store_persist import fsync_replace; fsync_replace(tmp, state_path)
        return summary
    except Exception as exc:
        logger.debug("[look_grad] scan failed (non-fatal): %s", exc)
        return {}


def report(path: Path | None = None) -> str:
    """Reader entry point: latest look per candidate, exclusion totals, and the candidate list the defeater judges."""
    rows = []
    p = path or _LOG_F
    if p.exists():
        for ln in p.read_text(encoding="utf-8").splitlines():
            try:
                rows.append(json.loads(ln))
            except Exception:
                pass
    cands = {}
    for r in rows:
        if r.get("kind") == "candidate":
            cands[r["object_id"]] = r
    scans = [r for r in rows if r.get("kind") == "scan"]
    out = [f"look_graduation_shadow: {len(cands)} candidates, {len(scans)} scans, threshold {LOOK_THRESHOLD}"]
    for r in sorted(cands.values(), key=lambda r: -r["looks"]):
        out.append(f"  {r['looks']:4d}  {r['object_id']}  ({r['object_class']}, {r['location']})")
    if scans:
        out.append(f"  last scan excluded before the candidate list: {scans[-1]['excluded']} (the filter working)")
    tended = sum(classify(r["object_id"], r.get("object_class", ""), set()) == "tended_or_fixed" for r in cands.values())
    gone = sum(r.get("location") == "gone" for r in cands.values())
    out.append(f"  of {len(cands)} candidates: {tended} tended/fixed by the filter's rule, {gone} gone. Defeater (D-0995): more "
               "than half of CANDIDATES tended/fixed, judged by reading the list above, or no reader after 14 live days")
    return "\n".join(out)


if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1 and sys.argv[1] == "report":
        print(report())
