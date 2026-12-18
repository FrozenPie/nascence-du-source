"""J-5357 (D-1169, du-pulse spec 3/4): essay self-grade series from data/essay_lesson_log.jsonl.

Read-only, no model calls, text for a human reader only (Du never sees it, D-0434).
Series = rows with graded true and a numeric `measured` (last 20). `predicted` of None (unrated) is
dropped from the pairing; a `predicted` of 0.0 is a default zero, not a prediction, and is also dropped.
Pearson r needs >= 8 usable pairs and non-constant series (11 of 13 real predictions are 0.8, so r is
usually undefined and says so). No flag is raised below n=8; n is always printed.
"""
from __future__ import annotations

import json
from pathlib import Path

_LAST = 20
_MIN_R = 8


def _num(v):
    return float(v) if isinstance(v, (int, float)) and not isinstance(v, bool) else None


def _pearson(xs, ys):
    n = len(xs)
    if n < _MIN_R:
        return None
    mx, my = sum(xs) / n, sum(ys) / n
    sx = sum((x - mx) ** 2 for x in xs)
    sy = sum((y - my) ** 2 for y in ys)
    if sx <= 1e-12 or sy <= 1e-12:
        return None
    return sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / (sx * sy) ** 0.5


def _trend(ms):
    if len(ms) < 6:
        return "too few"
    h = len(ms) // 2
    d = sum(ms[h:]) / len(ms[h:]) - sum(ms[:h]) / len(ms[:h])
    return "up" if d > 0.03 else "down" if d < -0.03 else "flat"


def essay_series(path: Path) -> dict:
    out = {"n": 0, "n_pred": 0, "n_logged": 0, "mean_measured": None, "mean_predicted": None,
           "gap": None, "mae": None, "r": None, "trend": "too few"}
    if not path.exists():
        return out
    rows = []
    for ln in path.read_text(encoding="utf-8", errors="replace").splitlines():
        try:
            r = json.loads(ln)
        except Exception:
            continue  # NUL or torn line
        if isinstance(r, dict):
            rows.append(r)
    out["n_logged"] = len(rows)
    g = [r for r in rows if r.get("graded") and _num(r.get("measured")) is not None][-_LAST:]
    out["n"] = len(g)
    if not g:
        return out
    ms = [float(r["measured"]) for r in g]
    out["mean_measured"] = sum(ms) / len(ms)
    out["trend"] = _trend(ms)
    pairs = [(float(r["predicted"]), float(r["measured"])) for r in g
             if _num(r.get("predicted")) is not None and float(r["predicted"]) != 0.0]
    out["n_pred"] = len(pairs)
    if pairs:
        ps = [p for p, _ in pairs]
        out["mean_predicted"] = sum(ps) / len(ps)
        out["gap"] = sum(p - m for p, m in pairs) / len(pairs)
        out["mae"] = sum(abs(p - m) for p, m in pairs) / len(pairs)
        out["r"] = _pearson(ps, [m for _, m in pairs])
    return out


def pulse_line(s: dict) -> str:
    if not s.get("n"):
        return f"essay self-grade: no graded essay yet ({s.get('n_logged', 0)} logged)"
    f = lambda v: "n/a" if v is None else f"{v:.2f}"
    r = "r=n/a (needs >=8 varied)" if s["r"] is None else f"r={s['r']:.2f}"
    thin = " THIN SERIES, read as a hint only" if s["n"] < _MIN_R * 2 else ""
    return (f"essay self-grade (last {_LAST}, graded n={s['n']}, predicted n={s['n_pred']}): "
            f"measured {f(s['mean_measured'])} - predicted {f(s['mean_predicted'])} - "
            f"gap {f(s['gap'])} (abs {f(s['mae'])}) - {r} - measured trend {s['trend']}{thin}")
