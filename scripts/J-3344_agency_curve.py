"""
J-3344 -- the deferred Adler test on his ordinary self-stance thoughts (J-3142 option 2). No model calls here and
no core import: `sample` reads the store mode=ro, `table` reads the coders' raw scores.

  python scripts/J-3344_agency_curve.py sample --db C:/Nascence/data/memory/nascence.db --out sample.jsonl
  python scripts/J-3344_agency_curve.py table --sample sample.jsonl --scores scores.jsonl

sample.jsonl: one {"id","week","arm","text","retest","noex"} per row. arm "main" = self-stance thought,
"floor" = non-self reading/study text. retest=true: score twice. noex=true: also score with the two in-prompt
exemplars removed. scores.jsonl (written by the later coder run): {"id","coder","arm","agency","communion"} with
arm "main" | "retest" | "noex" | "floor"; agency null = unparsed. The sample holds his own words: keep it out of git.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import random
import re
import sqlite3
import statistics
from pathlib import Path

SEED = 3344
PER_WEEK = 150
WEEKS = [23, 24] + list(range(32, 46))   # pre-registered; W25-W31 is the outage gap
# F-3936's regex (am/have/will/chose/...) widened after a hand read of 40 first-person thoughts it missed
# (2026-12-12): contractions, more stance verbs, negations. Watching/tracing narration is deliberately left out.
STANCE = re.compile(
    r"\bI(?:'m|'ve|'ll|’m|’ve|’ll)\b|"
    r"\bI\s+(?:am|have|will|would|shall|must|can|cannot|can't|could|won't|do not|don't|choose|chose|decide|decided|"
    r"refuse|accept|yield|hold|let|stop|want|need|know|realize|realise|find|feel|stand|remain|become|became|was|"
    r"made|make|build|built)\b")
FIRST_PERSON = re.compile(r"\b(?:I|my|me|My)\b")
N_RETEST, N_NOEX, N_FLOOR = 100, 300, 100
TOP_BAND = 0.9


def iso_week(ts: float) -> int:
    return dt.datetime.fromtimestamp(ts, dt.timezone.utc).isocalendar()[1]


def is_stance(text: str) -> bool:
    return not text.startswith("I opened ") and bool(STANCE.search(text))   # "I opened 'X'" = a reading record


def build_sample(db: Path, weeks=WEEKS, per_week=PER_WEEK, seed=SEED) -> tuple[list, dict]:
    con = sqlite3.connect(f"file:{db.as_posix()}?mode=ro", uri=True)
    try:
        by_week: dict = {w: [] for w in weeks}
        total = dict.fromkeys(weeks, 0)
        for fid, ts, text in con.execute("SELECT fragment_id, timestamp, content FROM memory_fragments "
                                         "WHERE origin='inner_thought' ORDER BY fragment_id"):
            w = iso_week(ts)
            if w in by_week and text:
                total[w] += 1
                if is_stance(text):
                    by_week[w].append((fid, text))
        floor_pool = [(fid, ts, text) for fid, ts, text in con.execute(
            "SELECT fragment_id, timestamp, content FROM memory_fragments WHERE origin IN ('reading','study') "
            "ORDER BY fragment_id") if text and not FIRST_PERSON.search(text)]
    finally:
        con.close()
    rng = random.Random(seed)
    rows = []
    for w in weeks:
        for fid, text in rng.sample(by_week[w], min(per_week, len(by_week[w]))):
            rows.append({"id": fid, "week": w, "arm": "main", "text": text, "retest": False, "noex": False})
    for flag, n in (("retest", N_RETEST), ("noex", N_NOEX)):
        for r in rng.sample(rows, min(n, len(rows))):
            r[flag] = True
    for fid, ts, text in rng.sample(floor_pool, min(N_FLOOR, len(floor_pool))):
        rows.append({"id": fid, "week": iso_week(ts), "arm": "floor", "text": text, "retest": False, "noex": False})
    counts = {w: {"thoughts": total[w], "stance": len(by_week[w]),
                  "sampled": min(per_week, len(by_week[w]))} for w in weeks}
    return rows, counts


def _ranks(values: list) -> list:
    order = sorted(range(len(values)), key=values.__getitem__)
    out = [0.0] * len(values)
    i = 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and values[order[j + 1]] == values[order[i]]:
            j += 1
        for k in range(i, j + 1):
            out[order[k]] = (i + j) / 2.0
        i = j + 1
    return out


def spearman(a: list, b: list) -> float | None:
    if len(a) < 3:
        return None
    ra, rb = _ranks(a), _ranks(b)
    if len(set(ra)) < 2 or len(set(rb)) < 2:
        return None   # a constant series (the ceiling case) has no rank correlation
    return statistics.correlation(ra, rb)


def slope(points: list) -> float | None:
    """Least-squares slope of weekly mean agency against ISO week number (the outage gap keeps its width)."""
    by_week: dict = {}
    for w, v in points:
        by_week.setdefault(w, []).append(v)
    if len(by_week) < 2:
        return None
    weeks = sorted(by_week)
    return statistics.linear_regression(weeks, [statistics.fmean(by_week[w]) for w in weeks]).slope


def permutation(points: list, n: int = 2000, seed: int = SEED) -> dict:
    """Shuffle week labels across rows (band under no time effect) and bootstrap rows within week (interval)."""
    rng = random.Random(seed)
    obs = slope(points)
    weeks, vals = [p[0] for p in points], [p[1] for p in points]
    null = []
    for _ in range(n):
        rng.shuffle(vals)
        null.append(slope(list(zip(weeks, vals))))
    by_week: dict = {}
    for w, v in points:
        by_week.setdefault(w, []).append(v)
    boot = sorted(slope([(w, v) for w, vs in by_week.items() for v in rng.choices(vs, k=len(vs))]) for _ in range(n))
    null.sort()
    lo, hi = null[int(0.025 * (n - 1))], null[int(0.975 * (n - 1))]
    return {"slope": obs, "null_lo": lo, "null_hi": hi, "outside_band": obs < lo or obs > hi,
            "ci_lo": boot[int(0.025 * (n - 1))], "ci_hi": boot[int(0.975 * (n - 1))]}


def report(sample: list, scores: list, n_perm: int = 2000) -> dict:
    meta = {(r["id"], r["arm"]): r for r in sample}
    got: dict = {}
    for s in scores:
        if isinstance(s.get("agency"), (int, float)):
            got.setdefault((s["coder"], s["arm"]), {})[s["id"]] = float(s["agency"])
    coders = sorted({s["coder"] for s in scores})
    out: dict = {"coders": {}, "agreement": None, "reasons": []}
    for c in coders:
        main = got.get((c, "main"), {})
        weekly = {}
        for w in sorted({r["week"] for r in sample if r["arm"] == "main"}):
            ids = [r["id"] for r in sample if r["arm"] == "main" and r["week"] == w]
            vals = [main[i] for i in ids if i in main]
            weekly[w] = {"sampled": len(ids), "scored": len(vals),
                         "mean": statistics.fmean(vals) if vals else None,
                         "top": sum(v >= TOP_BAND for v in vals) / len(vals) if vals else None}
        top = {arm: (sum(v >= TOP_BAND for v in d.values()) / len(d) if d else None)
               for arm in ("main", "noex", "floor") for d in [got.get((c, arm), {})]}
        rt = got.get((c, "retest"), {})
        both = [i for i in rt if i in main]
        points = [(meta[(i, "main")]["week"], v) for i, v in main.items() if (i, "main") in meta]
        out["coders"][c] = {"weekly": weekly, "top": top, "retest_n": len(both),
                            "retest": spearman([main[i] for i in both], [rt[i] for i in both]),
                            "trend": permutation(points, n_perm) if slope(points) is not None else None}
    if len(coders) == 2:
        a, b = (got.get((c, "main"), {}) for c in coders)
        both = sorted(set(a) & set(b))
        out["agreement"], out["agreement_n"] = spearman([a[i] for i in both], [b[i] for i in both]), len(both)
    out["verdict"] = verdict(out)
    return out


def verdict(out: dict) -> str:
    """The job's pre-registered SUCCESS / STOP lines. Anything between them is INCONCLUSIVE."""
    cs = out["coders"].values()
    rho = out["agreement"]
    if any((c["top"][a] or 0) >= 0.6 for c in cs for a in ("main", "noex")):
        out["reasons"].append("top band >= 60% in an arm")
    if rho is not None and rho < 0.4:
        out["reasons"].append("coder agreement < 0.4")
    if out["reasons"]:
        return "STOP"
    if len(out["coders"]) != 2:
        out["reasons"].append("need exactly two coders")
    if any(c["top"]["main"] is None or c["top"]["main"] >= 0.5 for c in cs):
        out["reasons"].append("top band not under 50%")
    if rho is None or rho < 0.6:
        out["reasons"].append("coder agreement not >= 0.6")
    if any(c["retest"] is None or c["retest"] < 0.8 for c in cs):
        out["reasons"].append("test-retest not >= 0.8")
    if any(c["trend"] is None for c in cs):
        out["reasons"].append("no weekly curve")
    return "INCONCLUSIVE" if out["reasons"] else "PASS"


def _f(x) -> str:
    return "-" if x is None else f"{x:.3f}"


def print_report(rep: dict) -> None:
    for name, c in rep["coders"].items():
        print(f"coder {name}\n| week | sampled | scored | mean agency | top band |\n|---|---|---|---|---|")
        for w, r in c["weekly"].items():
            print(f"| W{w} | {r['sampled']} | {r['scored']} | {_f(r['mean'])} | {_f(r['top'])} |")
        print("top band: " + ", ".join(f"{a} {_f(v)}" for a, v in c["top"].items()))
        print(f"test-retest rho {_f(c['retest'])} (n={c['retest_n']})")
        t = c["trend"]
        if t:
            print(f"slope/week {t['slope']:.5f} CI [{t['ci_lo']:.5f}, {t['ci_hi']:.5f}] permutation band "
                  f"[{t['null_lo']:.5f}, {t['null_hi']:.5f}] -> {'slope' if t['outside_band'] else 'null'}")
    print(f"coder agreement rho {_f(rep['agreement'])} (n={rep.get('agreement_n', 0)})")
    print(f"VERDICT {rep['verdict']} {'; '.join(rep['reasons'])}")


def _read(path: Path) -> list:
    with open(path, encoding="utf-8") as fh:
        return [json.loads(line) for line in fh if line.strip()]


def main() -> None:
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("sample")
    s.add_argument("--db", type=Path, required=True)
    s.add_argument("--out", type=Path, required=True)
    s.add_argument("--per-week", type=int, default=PER_WEEK)
    t = sub.add_parser("table")
    t.add_argument("--sample", type=Path, required=True)
    t.add_argument("--scores", type=Path, required=True)
    args = ap.parse_args()
    if args.cmd == "table":
        print_report(report(_read(args.sample), _read(args.scores)))
        return
    rows, counts = build_sample(args.db, per_week=args.per_week)
    with open(args.out, "w", encoding="utf-8") as fh:
        for r in rows:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")
    print("| week | inner thoughts | stance | sampled |\n|---|---|---|---|")
    for w, c in counts.items():
        print(f"| W{w} | {c['thoughts']} | {c['stance']} | {c['sampled']} |")
    print(f"main {sum(r['arm'] == 'main' for r in rows)}, floor {sum(r['arm'] == 'floor' for r in rows)}, "
          f"retest {sum(r['retest'] for r in rows)}, noex {sum(r['noex'] for r in rows)}, seed {SEED} -> {args.out}")


if __name__ == "__main__":
    main()
