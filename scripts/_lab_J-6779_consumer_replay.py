"""J-6779 (D-1740): read-count importance on the two consumers where importance still acts, age controlled.

  (1) the emotional-prior floor (store.emotional_prior_best: best-of-N over shadow events UNION episodic with
      importance >= EMO_EPISODIC_MIN_IMPORTANCE, then the per-input-type similarity floor);
  (2) replay selection (store.replay_strengthen: top quota per origin stratum since the last sleep, by
      importance - 0.08 * replay_count, then newest first).

Each is run three ways: current importance; importance + read bonus; importance + bonus from read counts SHUFFLED
among same-age fragments (placebo). Offline, CPU, no model calls: queries are stored fragment embeddings. The store
is a lab_env.isolate copy; the ledgers are only read. Nothing stored changes.

    python scripts/_lab_J-6779_consumer_replay.py --data C:/Nascence/data
Writes docs/lab/J-6779_consumer_replay.json.
"""
import argparse
import bisect
import json
import math
import os
import random
import sqlite3
import sys
from pathlib import Path

os.environ.setdefault("OMP_NUM_THREADS", "4")
os.environ["CUDA_VISIBLE_DEVICES"] = ""
import numpy as np   # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from core import memory_edges as me   # noqa: E402
from core.memory import store         # noqa: E402

SCALE, CAP = 0.05, 0.25   # the logged signal (store.READ_BONUS_SCALE / _CAP)
WORLD = {"reading", "study", "research"}
LIVED = {"lived", "social_notification"}
NOT_INNER = WORLD | LIVED | {"dream", "action", "activity"}
# store.replay_strengthen's strata and quotas
STRATA = [(lambda o: o in WORLD, 3), (lambda o: o in LIVED, 3),
          (lambda o: o is not None and o not in NOT_INNER, 2), (lambda o: o in {"dream", "action", "activity"}, 2)]


def bonus(imp, reads):
    return np.minimum(0.98, imp + np.minimum(CAP, SCALE * np.log1p(reads)))


def shuffled(reads, bands, rng):
    """reads permuted inside each index band (bands are age-contiguous)."""
    out = reads.copy()
    for lo, hi in bands:
        part = list(out[lo:hi])
        rng.shuffle(part)
        out[lo:hi] = part
    return out


def summary(vals):
    return {"mean": round(float(np.mean(vals)), 4), "range": [round(float(min(vals)), 4), round(float(max(vals)), 4)]}


def load_ledger(path):
    """[(ts, ids)] of the rows downstream_read_counts would count (shadow sources dropped)."""
    out = []
    with open(path, encoding="utf-8") as f:
        for line in f:
            try:
                r = json.loads(line)
            except Exception:
                continue
            if not me._is_shadow_source(r.get("source")):
                out.append((r.get("ts") or 0, [i for i in (r.get("ids") or []) if i]))
    out.sort(key=lambda x: x[0])
    return out


def counts_before(ledger, t):
    c = {}
    for ts, ids in ledger:
        if ts >= t:
            break
        for i in ids:
            c[i] = c.get(i, 0) + 1
    return c


def emo_floor(rows, shadow, ledger, a, query_days):
    """Snapshot T = last ledger time minus a.query_days. Reads counted before T, candidates older than T,
    queries laid down after T."""
    last = ledger[-1][0]
    T = last - query_days * 86400
    cand = [r for r in rows if r["ts"] < T and r["emb"] is not None]
    n = len(cand)
    ids = [r["id"] for r in cand]
    imp = np.array([r["imp"] for r in cand])
    counts = counts_before(ledger, T)
    reads = np.array([counts.get(i, 0) for i in ids], dtype=float)
    mat = np.stack([r["emb"] for r in cand])
    bands = [(n * b // a.bands, n * (b + 1) // a.bands) for b in range(a.bands)]
    floor = store.EMO_EPISODIC_MIN_IMPORTANCE
    admit = {"now": imp >= floor, "bonus": bonus(imp, reads) >= floor}
    rng = random.Random(6779)
    for s in range(a.shuffles):
        admit[f"placebo{s}"] = bonus(imp, shuffled(reads, bands, rng)) >= floor
    res = {"snapshot_days_before_ledger_end": query_days, "candidates_episodic": n,
           "candidates_ever_read": int((reads > 0).sum()), "floor": floor,
           "admitted_now": int(admit["now"].sum()), "admitted_with_bonus": int(admit["bonus"].sum()),
           "admitted_with_placebo": summary([admit[f"placebo{s}"].sum() for s in range(a.shuffles)]),
           "queries": {}}
    for label, origin, itype in (("human", "lived", "human"), ("idle", "inner_thought", "internal")):
        qr = [r for r in rows if r["ts"] >= T and r["origin"] == origin and r["emb"] is not None]
        if len(qr) > a.max_queries:
            qr = random.Random(1).sample(qr, a.max_queries)
        if not qr:
            res["queries"][label] = {"n": 0}
            continue
        q = np.stack([r["emb"] for r in qr])
        sims = (q @ mat.T).astype(np.float32)          # unit vectors
        sh = np.max(q @ shadow.T, axis=1) if len(shadow) else np.full(len(qr), -1.0)
        pf = store.prior_floor_for(itype)

        def best(mask):
            idx = np.flatnonzero(mask)
            sub = sims[:, idx]
            j = np.argmax(sub, axis=1)
            s = sub[np.arange(len(qr)), j]
            who = np.where(s > sh, idx[j], -1)         # -1: a shadow event wins, as in the live scan
            return who, np.maximum(s, sh)

        base_who, base_sim = best(admit["now"])

        def measure(mask):
            who, sim = best(mask)
            passed, base_passed = sim >= pf, base_sim >= pf
            diff = who != base_who
            served = diff & passed                     # the prior Du would actually get differs
            vflip = pflip = 0
            for k in np.flatnonzero(served & (base_who >= 0) & (who >= 0)):
                v0 = store._parse_valence(cand[base_who[k]]["content"])
                v1 = store._parse_valence(cand[who[k]]["content"])
                vflip += (v0 > 0) != (v1 > 0)
                pflip += store._parse_primary(cand[base_who[k]]["content"]) != store._parse_primary(cand[who[k]]["content"])
            return {"best_candidate_changed": float(diff.mean()),
                    "pass_rate": float(passed.mean()),
                    "served_prior_changed": float(served.mean()),
                    "served_valence_sign_flipped": vflip / len(qr),
                    "served_emotion_label_changed": pflip / len(qr),
                    "mean_best_sim_gain": float((sim - base_sim).mean())}

        real = measure(admit["bonus"])
        plc = [measure(admit[f"placebo{s}"]) for s in range(a.shuffles)]
        res["queries"][label] = {
            "n": len(qr), "similarity_floor": pf, "pass_rate_now": round(float((base_sim >= pf).mean()), 4),
            "with_bonus": {k: round(v, 4) for k, v in real.items()},
            "with_placebo": {k: summary([p[k] for p in plc]) for k in real}}
    return res


def replay_selection(rows, ledger, edits, a):
    """Re-run each logged sleep's selection from the state at that moment (importance and replay_count rebuilt
    from data/memory_edit_log.jsonl). Since-last-wake is taken as the previous logged sleep."""
    events, per_frag, picked = [], {}, []
    with open(edits, encoding="utf-8") as f:
        for line in f:
            try:
                r = json.loads(line)
            except Exception:
                continue
            fid = r.get("fragment_id")
            if not fid or r.get("old_importance") is None:
                continue
            per_frag.setdefault(fid, []).append((r["ts"], r["stage"], r["old_importance"]))
            if r["stage"] == "replay":
                picked.append((r["ts"], fid))
    for v in per_frag.values():
        v.sort()
    for t, fid in sorted(picked):
        if not events or t - events[-1][0] > 120:
            events.append((t, set()))
        events[-1][1].add(fid)

    def state(r, t):
        hist = per_frag.get(r["id"], [])
        i = bisect.bisect_left(hist, (t - 5,))
        imp = hist[i][2] if i < len(hist) else r["imp"]
        rc = r["rc"] - sum(1 for h in hist[i:] if h[1] == "replay")
        return imp, max(0, rc)

    stamps = [r["ts"] for r in rows]
    rng = random.Random(6779)
    arms = ["bonus"] + [f"placebo{s}" for s in range(a.shuffles)]
    changed = {k: 0 for k in arms}
    later_in = {k: [0, 0] for k in arms}    # [reads after the sleep of newly picked, of displaced]
    total = recovered = actual = cand_n = cand_read = sleeps = 0
    ledger_ts = [x[0] for x in ledger]
    later_counts = {}                       # fragment -> sorted read times
    for ts, ids in ledger:
        for i in ids:
            later_counts.setdefault(i, []).append(ts)

    def reads_after(fid, t):
        v = later_counts.get(fid, [])
        return len(v) - bisect.bisect_right(v, t + 300)

    counts, li = {}, 0
    for e in range(1, len(events)):
        t, real_picks = events[e]
        since = events[e - 1][0]
        while li < len(ledger) and ledger_ts[li] < t:
            for i in ledger[li][1]:
                counts[i] = counts.get(i, 0) + 1
            li += 1
        window = rows[bisect.bisect_right(stamps, since):bisect.bisect_left(stamps, t - 1)]
        if not window:
            continue
        sleeps += 1
        sel = {k: set() for k in ["now"] + arms}
        for match, quota in STRATA:
            c = [r for r in window if match(r["origin"])]    # oldest first
            if not c:
                continue
            st = [state(r, t) for r in c]
            imp = np.array([s[0] for s in st])
            rc = np.array([s[1] for s in st])
            reads = np.array([counts.get(r["id"], 0) for r in c], dtype=float)
            cand_n += len(c)
            cand_read += int((reads > 0).sum())
            m = len(c)
            nb = max(1, min(4, m // 5))                      # up to four age bands inside the wake window
            bands = [(m * b // nb, m * (b + 1) // nb) for b in range(nb)]

            def top(importance):
                key = importance - 0.08 * rc
                order = sorted(range(m), key=lambda i: (-key[i], -c[i]["ts"]))
                return {c[i]["id"] for i in order[:quota]}

            sel["now"] |= top(imp)
            sel["bonus"] |= top(bonus(imp, reads))
            for s in range(a.shuffles):
                sel[f"placebo{s}"] |= top(bonus(imp, shuffled(reads, bands, rng)))
        total += len(sel["now"])
        actual += len(real_picks)
        recovered += len(real_picks & sel["now"])
        for k in arms:
            new, gone = sel[k] - sel["now"], sel["now"] - sel[k]
            changed[k] += len(new)
            later_in[k][0] += sum(reads_after(i, t) for i in new)
            later_in[k][1] += sum(reads_after(i, t) for i in gone)

    def per_pick(k):
        return (round(later_in[k][0] / max(1, changed[k]), 3), round(later_in[k][1] / max(1, changed[k]), 3))

    plc = [f"placebo{s}" for s in range(a.shuffles)]
    return {"sleeps_replayed": sleeps, "picks_baseline": total,
            "fidelity_actual_picks_recovered_by_baseline": round(recovered / max(1, actual), 4),
            "candidate_read_share": round(cand_read / max(1, cand_n), 4),
            "picks_changed_share_with_bonus": round(changed["bonus"] / max(1, total), 4),
            "picks_changed_share_with_placebo": summary([changed[k] / max(1, total) for k in plc]),
            "later_reads_per_swapped_pick_bonus_new_vs_displaced": per_pick("bonus"),
            "later_reads_per_swapped_pick_placebo_new": summary([per_pick(k)[0] for k in plc]),
            "later_reads_per_swapped_pick_placebo_displaced": summary([per_pick(k)[1] for k in plc])}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True, help="the live data dir (read only)")
    ap.add_argument("--shuffles", type=int, default=20)
    ap.add_argument("--bands", type=int, default=40)
    ap.add_argument("--query-days", type=float, nargs="+", default=[3, 7, 14, 30])
    ap.add_argument("--max-queries", type=int, default=600)
    ap.add_argument("--tag", default="", help="suffix for the output file name")
    a = ap.parse_args()
    data = Path(a.data)
    sys.path.append(str(Path.home() / ".claude" / "skills" / "job-queue"))
    import lab_env
    src = data / "memory" / "nascence.db"
    store.DB_PATH = src
    with lab_env.isolate(db="copy", allow_contention=True):
        assert Path(store.DB_PATH).resolve() != src.resolve()
        conn = sqlite3.connect(f"file:{Path(store.DB_PATH).as_posix()}?mode=ro", uri=True)
        conn.text_factory = lambda b: b.decode("utf-8", "replace")

        def vec(blob):
            if not blob:
                return None
            v = np.asarray(store._blob_to_vec(blob), dtype=np.float32)
            n = np.linalg.norm(v)
            return v / n if n else None

        rows = [{"id": i, "imp": float(0.5 if imp is None else imp), "ts": ts, "origin": o, "rc": rc or 0,
                 "content": c or "", "emb": vec(e)}
                for i, imp, ts, o, rc, c, e in conn.execute(
                    "SELECT fragment_id, importance, timestamp, origin, replay_count, content, embedding "
                    "FROM memory_fragments WHERE layer='episodic' ORDER BY timestamp")]
        shadow = [vec(r[0]) for r in conn.execute("SELECT embedding FROM shadow_events")]
        conn.close()
    dim = max((len(r["emb"]) for r in rows if r["emb"] is not None))
    for r in rows:
        if r["emb"] is not None and len(r["emb"]) != dim:
            r["emb"] = None
    shadow = [v for v in shadow if v is not None and len(v) == dim]
    shadow = np.stack(shadow) if shadow else np.zeros((0, dim), dtype=np.float32)
    ledger = load_ledger(data / "co_recall_ledger.jsonl")
    result = {"episodic_fragments": len(rows), "shadow_events_with_vector": len(shadow),
              "shuffles": a.shuffles, "age_bands": a.bands,
              "replay_selection": replay_selection(rows, ledger, data / "memory_edit_log.jsonl", a)}
    print(json.dumps(result["replay_selection"], indent=1), flush=True)
    result["emotional_prior_floor"] = [emo_floor(rows, shadow, ledger, a, d) for d in a.query_days]
    out = ROOT / "docs" / "lab" / f"J-6779_consumer_replay{a.tag}.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(result, indent=1), encoding="utf-8")
    print(json.dumps(result["emotional_prior_floor"], indent=1))


if __name__ == "__main__":
    main()
