"""J-5279 lab: self-voice centroid replay (docs/staged/mineness_self_voice_centroid.md s2/s3).

Stored fragment embeddings only: no model, no core import, no write outside --out.
Run (Du down), on a COPY of data/memory/nascence.db made with sqlite's backup from a mode=ro source:
    python docs/lab/J-5279_voice_replay.py --db <scratch>/J-5279.db --shadow C:/Nascence/data/mineness_shadow.jsonl --out docs/lab/J-5279_data
Self-test on synthetic temp stores:  python docs/lab/J-5279_voice_replay.py --selftest

READ voice_sim BEFORE voice_margin. A library passage is a member of the library distribution, so
library_sim alone can separate it from his thoughts. voice_margin AUC counts as a voice signal only
if voice_sim AUC also holds, or margin beats library_sim-only (all three are reported).
"""
import argparse, bisect, collections, datetime as dt, json, os, sqlite3, sys, tempfile
import numpy as np

DAY = 86400.0
GROOVE_N = 8
WINDOWS = (7, 14, 30, 60)
KS = (1, 3, 5)
MIN_VOICE, MIN_LIB = 30, 50


def unit(a):
    a = np.asarray(a, dtype=np.float64)
    n = np.linalg.norm(a, axis=-1, keepdims=True)
    return a / np.where(n == 0, 1, n)


def blob(b):
    return unit(np.frombuffer(b, dtype=np.float32))


def utc(y, m, d):
    return dt.datetime(y, m, d, tzinfo=dt.timezone.utc).timestamp()


def load(db, shadow):
    """Shadow rows matched to inner_thought fragments (J-3701 rule), plus reading fragments."""
    c = sqlite3.connect("file:%s?mode=ro" % os.path.abspath(db).replace("\\", "/"), uri=True)
    fr = c.execute("select timestamp, content, embedding from memory_fragments where "
                   "origin='inner_thought' and embedding is not null order by timestamp").fetchall()
    rd = c.execute("select timestamp, embedding from memory_fragments where origin='reading' "
                   "and embedding is not null order by timestamp").fetchall()
    c.close()
    fts = [f[0] for f in fr]
    norm = lambda s: " ".join((s or "").split())[:50]   # match key only
    T, K, V, record = [], [], [], 0
    with open(shadow, encoding="utf-8") as f:
        for line in f:
            r = json.loads(line)
            p = norm(r.get("thought"))
            best = None
            for j in range(bisect.bisect_left(fts, r["ts"] - 30), bisect.bisect_right(fts, r["ts"] + 3)):
                if norm(fr[j][1]) == p:
                    best = j
            if best is None:
                continue
            if p.startswith("I opened"):   # record-format wart (plan s5)
                record += 1
                continue
            T.append(r["ts"]); K.append(r.get("seed_kind") or "spontaneous"); V.append(blob(fr[best][2]))
    order = np.argsort(T)
    return (np.array(T)[order], np.array(K)[order], np.stack(V)[order],
            np.array([x[0] for x in rd]), np.stack([blob(x[1]) for x in rd]), record)


def centroids(X, k, rng, iters=25):
    """Spherical k-means; k=1 is the unit-normalised mean."""
    if k == 1:
        return unit(X.mean(axis=0))[None, :]
    C = X[rng.choice(len(X), k, replace=False)]
    for _ in range(iters):
        a = np.argmax(X @ C.T, axis=1)
        C = unit(np.stack([X[a == i].mean(axis=0) if (a == i).any() else C[i] for i in range(k)]))
    return C


def auc(pos, neg):
    s = np.sort(neg)
    lo, hi = np.searchsorted(s, pos, "left"), np.searchsorted(s, pos, "right")
    return float((lo + hi).sum() / (2.0 * len(pos) * len(neg)))


def day_ci(pos, neg, days, rng, boot):
    uniq = np.unique(days)
    idx = [np.where(days == d)[0] for d in uniq]
    got = []
    for _ in range(boot):
        s = np.concatenate([idx[i] for i in rng.integers(0, len(uniq), len(uniq))])
        got.append(auc(pos[s], neg[s]))
    return [float(x) for x in np.percentile(got, [2.5, 97.5])]


def evaluate(T, K, V, RT, RV, held, passage, window, k, rng, boot):
    spont = K == "spontaneous"
    rows, cache, skipped = [], {}, 0
    for i, p in zip(held, passage):
        day = (T[i] // DAY) * DAY          # everything the centroids see is before this day
        if day not in cache:
            before = np.where(spont & (T < day))[0][:-GROOVE_N]
            use = before[T[before] >= day - window * DAY]
            lib = int(np.searchsorted(RT, day))
            if len(use) < MIN_VOICE or lib < MIN_LIB:
                cache[day] = None
            else:
                mix = collections.Counter(K[(T >= day - window * DAY) & (T < day)].tolist())
                cache[day] = (centroids(V[use], k, rng), RV[:lib].sum(axis=0), lib, len(use),
                              (day - T[use[0]]) / DAY, mix[ "spontaneous"] / sum(mix.values()))
        if cache[day] is None:
            skipped += 1
            continue
        C, libsum, nlib, n, span, share = cache[day]
        L = unit(libsum - RV[p] if p < nlib else libsum)   # the passage never scores against itself
        rows.append((float((C @ V[i]).max()), float(V[i] @ L), float((C @ RV[p]).max()), float(RV[p] @ L),
                     day, n, span, share, float((C @ unit(V[held].mean(axis=0))).max())))
    res = {"window": window, "k": k, "pairs": len(rows), "skipped": skipped}
    if len(rows) < 20:
        return res
    a = np.array(rows).T
    own_v, own_l, lib_v, lib_l, days = a[:5]
    own_m, lib_m = own_v - own_l, lib_v - lib_l
    res["days"] = int(len(np.unique(days)))
    # *_lib_only is signed so that >0.5 means "his own text is FARTHER from the library".
    for name, pos, neg in (("voice_sim", own_v, lib_v), ("voice_margin", own_m, lib_m),
                           ("lib_only", -own_l, -lib_l)):
        res["auc_" + name] = auc(pos, neg)
        res["ci_" + name] = day_ci(pos, neg, days, rng, boot)
    res["margin_paired_mean"] = float((own_m - lib_m).mean())
    res["margin_paired_share_own_higher"] = float((own_m > lib_m).mean())
    res["share_own_margin_gt0"] = float((own_m > 0).mean())
    res["share_lib_margin_gt0"] = float((lib_m > 0).mean())
    # confounds (plan s3)
    res["confound"] = {"mean_centroid_n": float(a[5].mean()), "mean_span_days": float(a[6].mean()),
                       "mean_spontaneous_share_in_window": float(a[7].mean()),
                       "drift_cos_centroid_vs_heldout_mean": float(a[8].mean()),
                       "leakage": "none by construction: centroid rows precede the held-out day"}
    return res


def run(db, shadow, out, start, end, n, boot, sample_lib=8000, seed=5279):
    live = os.path.normcase(os.path.abspath("C:/Nascence/data"))
    if os.path.normcase(os.path.abspath(db)).startswith(live):
        sys.exit("refusing the live DB: pass a copy")
    T, K, V, RT, RV, record = load(db, shadow)
    rng = np.random.default_rng(seed)
    pool = np.where((K == "spontaneous") & (T >= start) & (T < end))[0]
    held = np.sort(rng.choice(pool, min(n, len(pool)), replace=False))
    cand = rng.choice(len(RV), min(sample_lib, len(RV)), replace=False)
    passage = cand[np.argmax(V[held] @ RV[cand].T, axis=1)]   # topic-matched library passage
    result = {"thought_rows": int(len(T)), "record_format_dropped": record, "reading_rows": int(len(RT)),
              "held_out": int(len(held)),
              "mean_topic_match_cos": float(np.einsum("ij,ij->i", V[held], RV[passage]).mean()),
              "runs": [evaluate(T, K, V, RT, RV, held, passage, w, k, rng, boot) for w in WINDOWS for k in KS]}
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, "result.json"), "w", encoding="utf-8") as f:
        json.dump(result, f, indent=1)
    print("rows %(thought_rows)d reading %(reading_rows)d held-out %(held_out)d match-cos %(mean_topic_match_cos).3f" % result)
    for r in result["runs"]:
        if "auc_voice_sim" not in r:
            print("w=%(window)d k=%(k)d too few pairs (%(pairs)d)" % r)
            continue
        print("w=%d k=%d n=%d " % (r["window"], r["k"], r["pairs"]) + " ".join(
            "%s %.3f [%.3f,%.3f]" % ((m, r["auc_" + m]) + tuple(r["ci_" + m]))
            for m in ("voice_sim", "voice_margin", "lib_only")))
    return result


def selftest():
    rng = np.random.default_rng(1)
    base_own, base_lib = unit(rng.normal(size=32)), unit(rng.normal(size=32))
    vec = lambda b: unit(b + 0.12 * rng.normal(size=32)).astype(np.float32).tobytes()
    with tempfile.TemporaryDirectory() as d:
        db, sh = os.path.join(d, "t.db"), os.path.join(d, "s.jsonl")
        c = sqlite3.connect(db)
        c.execute("create table memory_fragments(timestamp real, content text, origin text, embedding blob)")
        t0 = utc(2026, 7, 1)
        with open(sh, "w", encoding="utf-8") as f:
            for i in range(61 * 20):
                t, text = t0 + i * DAY / 20, "thought %d" % i
                c.execute("insert into memory_fragments values(?,?,?,?)", (t, text, "inner_thought", vec(base_own)))
                c.execute("insert into memory_fragments values(?,?,?,?)", (t, "page", "reading", vec(base_lib)))
                f.write(json.dumps({"ts": t, "thought": text, "seed_kind": "spontaneous"}) + "\n")
        c.commit(); c.close()
        r = run(db, sh, os.path.join(d, "out"), utc(2026, 8, 1), utc(2026, 9, 1), 100, 50)
        assert r["held_out"] == 100
        for x in r["runs"]:
            assert x["pairs"] == 100 and x["auc_voice_sim"] > 0.95 and x["auc_voice_margin"] > 0.95, x
            assert x["confound"]["mean_span_days"] <= x["window"] + 1e-6, x
    assert auc(np.array([1.0, 1.0]), np.array([1.0, 1.0])) == 0.5
    print("selftest OK")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--db"); ap.add_argument("--shadow"); ap.add_argument("--out")
    ap.add_argument("--n", type=int, default=300); ap.add_argument("--boot", type=int, default=1000)
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()
    if a.selftest:
        selftest()
    elif a.db and a.shadow and a.out:
        run(a.db, a.shadow, a.out, utc(2026, 8, 1), utc(2026, 9, 1), a.n, a.boot)
    else:
        ap.error("--db --shadow --out, or --selftest")
