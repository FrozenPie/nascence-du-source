"""J-6312 (from J-6291, docs/reviews/measures_that_cannot_say_no_J-6291_2026-12-18.md section 1): SHADOW second
competence axis, fed only by deeds with a right or wrong answer.

The live axis (`confidence`) is the episodic buffer's rating of its own scene and is positive about 98 times in 100.
This one is DERIVED, on each read, from ledgers the deeds already write; it stores nothing and changes nothing:
  drill        data/math_drill_log.jsonl, data/music_drill_log.jsonl   `correct`, checked against a computed answer
  world_check  data/practical_log.jsonl                               an attempted practical task, `ok` or not
  correction   data/accuracy_observations.jsonl, source tier4_user    a person said right or wrong
A domain with none of these is "not_measured", never 0.5. Left out on purpose: lesson grades and tier3_model verdicts
(a model's judgement, not an answer key -- factory flow M6: a judge's grade is not an accuracy observation) and the
recall wager's constant (core/recall_wager.py REAL_OUTCOME is False).

Read only by core/self_claims.py's shadow log. Nothing here reaches Du (D-0434).
"""
from __future__ import annotations

import json
from pathlib import Path

MIN_N = 10          # fewer deeds than this: "too_few", no share is offered
RECENT = 20
_DATA = Path(__file__).parent.parent / "data"


def _rows(path: Path):
    try:
        with open(path, encoding="utf-8", errors="replace") as fh:
            for line in fh:
                try:
                    r = json.loads(line.strip().strip("\x00"))
                except ValueError:
                    continue
                if isinstance(r, dict):
                    yield r
    except OSError:
        return


def _deeds(data: Path):
    """(domain, source, ts, right) for every deed with a right or wrong answer."""
    for domain, name in (("mathematics", "math_drill_log.jsonl"), ("music", "music_drill_log.jsonl")):
        for r in _rows(data / name):
            if isinstance(r.get("correct"), bool):
                yield domain, "drill", r.get("ts") or 0, r["correct"]
    for r in _rows(data / "practical_log.jsonl"):
        if r.get("attempted") is True and isinstance(r.get("ok"), bool):
            yield "fieldcraft", "world_check", r.get("ts") or 0, r["ok"]
    from core.competence import is_legacy_tier4, tier4_cutoff_ts
    cutoff = tier4_cutoff_ts()
    for r in _rows(data / "accuracy_observations.jsonl"):
        if (r.get("source") == "tier4_user" and r.get("domain") and isinstance(r.get("measured"), (int, float))
                and not is_legacy_tier4(r, cutoff)):
            yield r["domain"], "correction", r.get("ts") or 0, r["measured"] >= 0.5


def read(data_dir: Path | None = None, domains=()) -> dict:
    """{domain: {status, n, right, share, recent_share, by_source}} for every domain named in `domains` or met in a
    deed. status: measured | too_few | not_measured. share and recent_share are None unless measured."""
    seen: dict = {d: [] for d in domains}
    for domain, source, ts, right in _deeds(Path(data_dir) if data_dir else _DATA):
        seen.setdefault(domain, []).append((ts, source, right))
    out: dict = {}
    for domain, deeds in seen.items():
        deeds.sort(key=lambda d: d[0])
        n, right = len(deeds), sum(d[2] for d in deeds)
        status = "not_measured" if not n else ("measured" if n >= MIN_N else "too_few")
        by: dict = {}
        for _, source, ok in deeds:
            s = by.setdefault(source, [0, 0])
            s[0] += int(ok)
            s[1] += 1
        recent = deeds[-RECENT:]
        out[domain] = {"status": status, "n": n, "right": right,
                       "share": round(right / n, 3) if status == "measured" else None,
                       "recent_share": round(sum(d[2] for d in recent) / len(recent), 3) if status == "measured" else None,
                       "by_source": by}
    return out
