"""J-6743 (D-1725): the J-6663 read-count importance replay with AGE controlled.

Read-only on live data (lab_env.isolate copy of the store, co-recall ledger only read), no model calls. No stored
importance changes. Run from the tree under test:
    python scripts/_lab_J-6743_read_count_age_replay.py --ledger C:/Nascence/data/co_recall_ledger.jsonl --db C:/Nascence/data/memory/nascence.db
Prints and writes docs/lab/J-6743_read_count_age_replay.json.

Age controls: (A) age bands: equal-count bands by creation time, the prune-side tenth taken inside each band;
(B) reads per day exposed (days alive, capped at the ledger span), rescaled by the median exposure;
(C) placebo: read counts shuffled inside each age band, so only age carries information.
"""
import argparse
import importlib.util
import json
import math
import random
import sqlite3
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from core import memory_edges as me   # noqa: E402
from core.memory import store         # noqa: E402

_spec = importlib.util.spec_from_file_location("j6663", ROOT / "scripts" / "_lab_J-6663_read_count_replay.py")
j6663 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(j6663)

SCALE, CAP = 0.05, 0.25   # the logged signal


def bonus(imp, reads):
    return [min(0.98, i + min(CAP, SCALE * math.log1p(r))) for i, r in zip(imp, reads)]


def bottom_change(imp, new, groups):
    """Share of the prune-side tenth that changes, the tenth being taken inside each group."""
    kept = total = 0.0
    for g in groups:
        k = len(g) // 10
        a = j6663.membership([imp[i] for i in g], k)
        b = j6663.membership([new[i] for i in g], k)
        kept += sum(x * y for x, y in zip(a, b))
        total += k
    return round(1 - kept / total, 4)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--db", required=True)
    ap.add_argument("--ledger", required=True)
    ap.add_argument("--shuffles", type=int, default=5)
    a = ap.parse_args()
    sys.path.append(str(Path.home() / ".claude" / "skills" / "job-queue"))
    import lab_env
    store.DB_PATH = Path(a.db)
    me._CO_LEDGER = Path(a.ledger)
    with lab_env.isolate(db="copy", allow_contention=True):
        assert Path(store.DB_PATH).resolve() != Path(a.db).resolve()
        conn = sqlite3.connect(f"file:{Path(store.DB_PATH).as_posix()}?mode=ro", uri=True)
        rows = conn.execute(
            "SELECT fragment_id, importance, timestamp FROM memory_fragments WHERE layer='episodic'").fetchall()
        conn.close()
    first = last = None
    with open(a.ledger, encoding="utf-8") as f:
        for line in f:
            try:
                ts = json.loads(line).get("ts") or 0
            except Exception:
                continue
            if ts:
                first = ts if first is None else min(first, ts)
                last = ts if last is None else max(last, ts)
    rows.sort(key=lambda r: r[2])          # oldest first
    ids = [r[0] for r in rows]
    imp = [float(r[1] if r[1] is not None else 0.5) for r in rows]
    age = [max(0.0, (last - r[2]) / 86400) for r in rows]
    n, span = len(rows), (last - first) / 86400
    expo = [max(1.0, min(x, span)) for x in age]
    med_expo = sorted(expo)[n // 2]
    floor = store.EMO_EPISODIC_MIN_IMPORTANCE
    result = {"episodic_fragments": n, "ledger_days": round(span, 1), "median_exposure_days": round(med_expo, 1),
              "median_age_days": round(sorted(age)[n // 2], 1), "windows": {}}

    for label, days in (("whole_ledger", None), ("last_14_days_of_ledger", 14)):
        counts = me.downstream_read_counts(since_ts=0 if days is None else last - days * 86400)
        reads = [counts.get(i, 0) for i in ids]
        ex = expo if days is None else [max(1.0, min(x, float(days))) for x in age]
        med = sorted(ex)[n // 2]
        rate = [r / e * med for r, e in zip(reads, ex)]
        add_raw, add_rate = bonus(imp, reads), bonus(imp, rate)
        whole = [range(n)]
        out = {"read_fragments": sum(1 for r in reads if r),
               "read_share_all": round(sum(1 for r in reads if r) / n, 4),
               "global_raw_count": bottom_change(imp, add_raw, whole),
               "global_reads_per_day": bottom_change(imp, add_rate, whole)}
        # what the global prune-side tenth is made of, by age
        k = n // 10
        mem = j6663.membership(imp, k)
        low = [i for i in range(n) if mem[i] > 0]
        out["bottom_tenth_median_age_days"] = round(sorted(age[i] for i in low)[len(low) // 2], 1)
        out["bottom_tenth_read_share"] = round(sum(mem[i] for i in low if reads[i]) / k, 4)
        for nb in (10, 40):
            bands = [list(range(n * b // nb, n * (b + 1) // nb)) for b in range(nb)]
            share = {}
            for g in bands:
                s = sum(1 for i in g if reads[i]) / len(g)
                for i in g:
                    share[i] = s
            placebo = []
            rng = random.Random(6743)
            for _ in range(a.shuffles):
                sh = list(reads)
                for g in bands:
                    part = [sh[i] for i in g]
                    rng.shuffle(part)
                    for i, v in zip(g, part):
                        sh[i] = v
                placebo.append(bottom_change(imp, bonus(imp, sh), bands))
            d = {"within_band_raw_count": bottom_change(imp, add_raw, bands),
                 "within_band_reads_per_day": bottom_change(imp, add_rate, bands),
                 "within_band_placebo_mean": round(sum(placebo) / len(placebo), 4),
                 "within_band_placebo_range": [min(placebo), max(placebo)],
                 "global_bottom_tenth_age_expected_read_share": round(sum(mem[i] * share[i] for i in low) / k, 4)}
            if nb == 10:
                d["bands"] = []
                for g in bands:
                    kk = len(g) // 10
                    m = j6663.membership([imp[i] for i in g], kk)
                    d["bands"].append({
                        "median_age_days": round(sorted(age[i] for i in g)[len(g) // 2], 1),
                        "read_share": round(share[g[0]], 4),
                        "bottom_tenth_read_share": round(sum(x for x, i in zip(m, g) if reads[i]) / kk, 4),
                        "bottom_tenth_changed": bottom_change(imp, add_raw, [g]),
                        "spearman_reads_vs_importance": round(
                            j6663.spearman([reads[i] for i in g], [imp[i] for i in g]), 4)})
            out[f"bands_{nb}"] = d
        # the live consumer of importance that the bonus would move: the emotional-prior floor
        out["at_or_above_emo_floor"] = {"floor": floor, "now": sum(1 for v in imp if v >= floor),
                                        "with_bonus": sum(1 for v in add_raw if v >= floor)}
        result["windows"][label] = out

    path = ROOT / "docs" / "lab" / "J-6743_read_count_age_replay.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(result, indent=1), encoding="utf-8")
    print(json.dumps(result, indent=1))


if __name__ == "__main__":
    main()
