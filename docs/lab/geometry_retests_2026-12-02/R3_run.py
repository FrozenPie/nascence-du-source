"""R3 (J-5399, D-1243 A): fitted recall ranker on reader-labelled pairs, scrambled arm, later-period hold-out.

Pre-registration: R3_PREREGISTRATION.md in this folder (written first). Lab only: reads Du's store mode=ro, writes
only into this folder. Stages:  prep  |  read <gemma4|phi4|falcon3> [limit]  |  fit
Text is passed whole to every reader; a case too long for the reader window is left out, never cut.
"""
from __future__ import annotations
import hashlib, json, math, os, random, sqlite3, sys, time, urllib.request
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
DB = os.path.join(REPO, "data", "memory", "nascence.db")
BOUNDARY = 1787957042.9
SEED = 42
N_STRATA, PER_STRATUM = 30, 20
SHORT = 200
MAX_CHARS = 16000
CAT = ("place", "weather", "fire", "cat_at", "daylight")
NUM = ("warmth", "valence", "arousal", "season", "tod")
TUPLE = CAT + NUM
SIX = ("semantic_sim", "recency", "affect_match", "salience", "abstraction", "provenance")
TUP_F = tuple("m_" + c for c in TUPLE)
SOURCES = ("word", "euclid", "tuple")
READERS = {"gemma4": ("http://127.0.0.1:11433", "gemma4:12b", "Google"),
           "phi4": ("http://127.0.0.1:11433", "phi4:latest", "Microsoft"),
           "falcon3": ("http://127.0.0.1:11440", "falcon3:7b", "TII")}
PRIMARY = ("gemma4", "phi4")

_ABS_LAYER = {"working": 0.0, "episodic": 0.33, "semantic": 0.66, "archive": 1.0}
_ABS_BUMP = {"consolidation": 0.30, "chapter": 0.30, "subconscious_synthesis": 0.20}
_PROV = {"lived": 1.0, "seed": 1.0, "session_summary": 0.9, "action": 0.85, "consolidation": 0.75, "chapter": 0.75,
         "study": 0.70, "inner_thought": 0.60, "subconscious_synthesis": 0.60, "reading": 0.60, "dream": 0.50,
         "active_imagination": 0.50, "research": 0.40, "parametric_library": 0.30}

SYSTEM = "You are a careful reader. You answer with JSON only."
PROMPT = (
    "Below is one thought a person had, and three memories from that person's own past, marked A, B and C.\n\n"
    "A memory serves the thought when calling it to mind at that moment would give the thinker something to think "
    "with: an earlier experience, a fact, a contrast, a consequence or a detail that bears on what the thought is "
    "about. A memory that only says the thought again in other words serves it little. A memory about something "
    "else does not serve it, however well it is written.\n\n"
    "THOUGHT:\n{thought}\n\nMEMORY A:\n{A}\n\nMEMORY B:\n{B}\n\nMEMORY C:\n{C}\n\n"
    "Grade each memory from 0 to 3 (0 = does not serve the thought, 1 = serves it a little, 2 = serves it, "
    "3 = serves it well). Then name the one memory that serves the thought best.\n"
    "Reply with JSON only, with exactly these keys: \"A\", \"B\", \"C\" (each a whole number from 0 to 3) and "
    "\"best\" (one of \"A\", \"B\", \"C\").")


def P(name):
    return os.path.join(HERE, name)


def ro():
    con = sqlite3.connect("file:%s?mode=ro" % DB.replace("\\", "/"), uri=True)
    con.row_factory = sqlite3.Row
    return con


def unit(m):
    n = np.linalg.norm(m, axis=1, keepdims=True)
    n[n == 0] = 1.0
    return m / n


def abstraction(layer, origin):
    return min(1.0, _ABS_LAYER.get((layer or "").lower(), 0.33) + _ABS_BUMP.get((origin or "").lower(), 0.0))


def tuple_match(qc, cc, sd):
    """qc: dict of the query's ten coordinates; cc: dict of arrays/lists (one candidate each) -> (n, 10) array."""
    n = len(cc[TUPLE[0]])
    out = np.zeros((n, len(TUPLE)), dtype=np.float64)
    for j, c in enumerate(TUPLE):
        qv = qc[c]
        for i in range(n):
            cv = cc[c][i]
            if c in CAT:
                out[i, j] = 1.0 if qv == cv else 0.0
            else:
                if qv is None or cv is None:
                    out[i, j] = 0.0
                else:
                    gap = abs(float(qv) - float(cv))
                    if c == "tod":
                        gap = min(gap % 1.0, 1.0 - (gap % 1.0))
                    out[i, j] = math.exp(-0.5 * (gap / sd[c]) ** 2)
    return out


# ───────────────────────────── prep ─────────────────────────────
def prep():
    t0 = time.time()
    con = ro()
    cols = ", ".join("c.%s" % c for c in TUPLE)
    rows = con.execute(
        "SELECT m.rowid AS rid, m.fragment_id, m.timestamp, m.origin, m.layer, m.importance, length(m.content) AS n, "
        "m.embedding, m.emotion_embedding, %s FROM memory_fragments m JOIN fragment_context c USING(fragment_id) "
        "WHERE c.source LIKE 'experienced:%%' AND m.embedding IS NOT NULL AND m.origin != 'system_note' "
        "AND m.timestamp >= ? ORDER BY m.timestamp, m.rowid" % cols, (BOUNDARY,))
    meta, E, EM, has_em = [], [], [], []
    for r in rows:
        e = np.frombuffer(r["embedding"], dtype=np.float32)
        if e.shape[0] != 384:
            continue
        E.append(e)
        em = r["emotion_embedding"]
        if em is not None and len(em) == 1536:
            EM.append(np.frombuffer(em, dtype=np.float32)); has_em.append(True)
        else:
            EM.append(np.zeros(384, dtype=np.float32)); has_em.append(False)
        meta.append({"rid": r["rid"], "fid": r["fragment_id"], "ts": float(r["timestamp"]), "origin": r["origin"],
                     "layer": r["layer"], "imp": r["importance"], "n": r["n"] or 0,
                     **{c: r[c] for c in TUPLE}})
    N = len(meta)
    E = unit(np.vstack(E).astype(np.float32)); EM = unit(np.vstack(EM).astype(np.float32))
    has_em = np.array(has_em)
    ts = np.array([m["ts"] for m in meta])
    ln = np.array([m["n"] for m in meta])
    sal = np.array([float(m["imp"] or 0.5) for m in meta])
    absn = np.array([abstraction(m["layer"], m["origin"]) for m in meta])
    prov = np.array([_PROV.get((m["origin"] or "").lower(), 0.5) for m in meta])
    sd = {}
    for c in NUM:
        v = np.array([float(m[c]) for m in meta if m[c] is not None])
        sd[c] = 0.25 if c == "tod" else float(v.std())
    print("cohort", N, "emotion filled", int(has_em.sum()), "sd", sd, "load s", round(time.time() - t0, 1))

    elig = [i for i, m in enumerate(meta) if m["origin"] == "inner_thought" and m["n"] >= 80
            and m["ts"] >= BOUNDARY + 14 * 86400]
    strata = np.array_split(np.array(elig), N_STRATA)
    rng = random.Random(SEED)
    need = np.array([1.0, 0.5, 1.0, 1.0, 0.5, 0.8])
    chosen, skipped = [], {"short": 0, "too_long": 0}

    def text_of(rids):
        out = {}
        rids = list(rids)
        for k in range(0, len(rids), 400):
            part = rids[k:k + 400]
            for r in con.execute("SELECT rowid, content FROM memory_fragments WHERE rowid IN (%s)"
                                 % ",".join("?" * len(part)), part):
                out[r[0]] = r[1] or ""
        return out

    for s_i, st in enumerate(strata):
        order = list(st)
        rng.shuffle(order)
        got = 0
        for qi in order:
            if got >= PER_STRATUM:
                break
            k = int(np.searchsorted(ts, ts[qi] - 60.0, side="right"))
            if k < 3:
                skipped["short"] += 1; continue
            sims = E[:k] @ E[qi]
            ok = (sims < 0.95) & (ln[:k] >= 40)
            idx = np.where(ok)[0]
            if idx.size < 3:
                skipped["short"] += 1; continue
            take = min(idx.size, SHORT * 3)                       # extra, so 200 remain after dropping repeated texts
            top = idx[np.argpartition(-sims[idx], take - 1)[:take]]
            top = top[np.argsort(-sims[top], kind="stable")]
            texts = text_of([meta[i]["rid"] for i in top] + [meta[qi]["rid"]])
            seen, short = set(), []
            for i in top:
                key = " ".join(texts[meta[i]["rid"]].split()).lower()
                if key in seen:
                    continue
                seen.add(key); short.append(int(i))
                if len(short) >= SHORT:
                    break
            if len(short) < 3:
                skipped["short"] += 1; continue
            sh = np.array(short)
            sem = sims[sh].astype(np.float64)
            rec = np.exp(-np.maximum(0.0, ts[qi] - ts[sh]) / (14.0 * 86400.0))
            if has_em[qi]:
                aff = np.where(has_em[sh], np.maximum(0.0, EM[sh] @ EM[qi]), 0.0).astype(np.float64)
            else:
                aff = np.zeros(len(sh))
            six = np.stack([sem, rec, aff, sal[sh], absn[sh], prov[sh]], axis=1)
            v = abs(float(meta[qi]["valence"] or 0.0))
            w = np.array([1.0, 0.5, 0.3 + 1.2 * min(1.0, v * 2), 0.4, 0.2, 0.2])
            dist = np.sqrt(((need - six) ** 2 * w).sum(axis=1))
            qc = {c: meta[qi][c] for c in TUPLE}
            cc = {c: [meta[i][c] for i in sh] for c in TUPLE}
            tm = tuple_match(qc, cc, sd)
            tsum = tm.sum(axis=1)
            picks = {}
            picks["word"] = 0
            for j in np.argsort(dist, kind="stable"):
                if int(j) not in picks.values():
                    picks["euclid"] = int(j); break
            for j in np.lexsort((-sem, -tsum)):
                if int(j) not in picks.values():
                    picks["tuple"] = int(j); break
            total = len(texts[meta[qi]["rid"]]) + sum(len(texts[meta[sh[j]]["rid"]]) for j in picks.values())
            if total > MAX_CHARS:
                skipped["too_long"] += 1; continue
            cands = []
            for src in SOURCES:
                j = picks[src]; i = int(sh[j])
                cands.append({"source": src, "fid": meta[i]["fid"], "rid": meta[i]["rid"], "ts": meta[i]["ts"],
                              "origin": meta[i]["origin"], "layer": meta[i]["layer"], "rank_cos": j + 1,
                              "rank_euclid": int(np.where(np.argsort(dist, kind="stable") == j)[0][0]) + 1,
                              "tuple_sum": float(tsum[j]), "euclid_dist": float(dist[j]),
                              "has_emotion": bool(has_em[i]),
                              "feat": {**{f: float(six[j, a]) for a, f in enumerate(SIX)},
                                       **{f: float(tm[j, a]) for a, f in enumerate(TUP_F)}},
                              "ctx": {c: meta[i][c] for c in TUPLE},
                              "text": texts[meta[i]["rid"]]})
            chosen.append({"stratum": s_i, "fid": meta[qi]["fid"], "rid": meta[qi]["rid"], "ts": meta[qi]["ts"],
                           "has_emotion": bool(has_em[qi]), "pool": int(idx.size), "shortlist": len(short),
                           "ctx": qc, "text": texts[meta[qi]["rid"]], "cands": cands, "_qi": int(qi)})
            got += 1
        print("stratum", s_i, "taken", got, "elapsed", round(time.time() - t0, 1), flush=True)
    chosen.sort(key=lambda q: q["ts"])
    n_train = int(round(len(chosen) * 0.7))
    with open(P("R3_pairs.jsonl"), "w", encoding="utf-8") as f:
        for n, q in enumerate(chosen):
            q["qid"] = n; q["split"] = "train" if n < n_train else "heldout"
            qi = q.pop("_qi")
            f.write(json.dumps(q, ensure_ascii=False) + "\n")
            q["_qi"] = qi

    # dimension check (before any reader call)
    feats = SIX + TUP_F
    X = np.array([[c["feat"][f] for f in feats] for q in chosen for c in q["cands"]])
    per = {}
    for a, f in enumerate(feats):
        col = np.round(X[:, a], 6)
        vals, cnt = np.unique(col, return_counts=True)
        per[f] = {"fill": 1.0, "distinct": int(vals.size), "sd": float(X[:, a].std()), "mean": float(X[:, a].mean()),
                  "modal_share": float(cnt.max() / col.size)}
        per[f]["dead"] = bool(per[f]["sd"] < 1e-6 or per[f]["modal_share"] > 0.98)
    live = [a for a, f in enumerate(feats) if not per[f]["dead"]]
    C = np.corrcoef(X[:, live].T)
    ev = np.linalg.eigvalsh(C)
    pr = float(ev.sum() ** 2 / (ev ** 2).sum())
    rr = random.Random(SEED)
    qidx = [q["_qi"] for q in chosen if q["has_emotion"]]
    cos = [float(EM[a] @ EM[b]) for a, b in (rr.sample(qidx, 2) for _ in range(2000))] if len(qidx) > 2 else []
    by_src = {s: {f: float(np.mean([c["feat"][f] for q in chosen for c in q["cands"] if c["source"] == s]))
                  for f in feats} for s in SOURCES}
    dim = {"cohort": N, "cohort_emotion_filled": int(has_em.sum()), "eligible_queries": len(elig),
           "queries": len(chosen), "pairs": int(X.shape[0]), "skipped": skipped, "numeric_sd": sd,
           "features": per, "dead": [f for f in feats if per[f]["dead"]], "live_n": len(live),
           "participation_ratio": pr, "eigenvalues": [float(x) for x in ev[::-1]],
           "query_emotion_filled": len(qidx),
           "query_emotion_pairwise_cos": {"mean": float(np.mean(cos)) if cos else None,
                                          "p05": float(np.percentile(cos, 5)) if cos else None,
                                          "p95": float(np.percentile(cos, 95)) if cos else None},
           "cand_origin": {o: sum(1 for q in chosen for c in q["cands"] if c["origin"] == o)
                           for o in sorted({c["origin"] for q in chosen for c in q["cands"]})},
           "cand_emotion_filled": sum(1 for q in chosen for c in q["cands"] if c["has_emotion"]),
           "feature_mean_by_source": by_src,
           "rank_cos_median_by_source": {s: float(np.median([c["rank_cos"] for q in chosen for c in q["cands"]
                                                             if c["source"] == s])) for s in SOURCES},
           "written": time.time()}
    json.dump(dim, open(P("R3_dimension_check.json"), "w", encoding="utf-8"), indent=1)
    print("queries", len(chosen), "pairs", X.shape[0], "skipped", skipped, "dead", dim["dead"], "PR", round(pr, 2),
          "emo cos", dim["query_emotion_pairwise_cos"])


def load_pairs():
    return [json.loads(l) for l in open(P("R3_pairs.jsonl"), encoding="utf-8")]


# ───────────────────────────── readers ─────────────────────────────
def call(url, model, prompt, temperature):
    payload = {"model": model, "stream": False, "think": False, "format": "json", "keep_alive": "10m",
               "options": {"temperature": temperature, "num_predict": 80, "num_ctx": 8192},
               "messages": [{"role": "system", "content": SYSTEM}, {"role": "user", "content": prompt}]}
    req = urllib.request.Request(url + "/api/chat", data=json.dumps(payload).encode("utf-8"),
                                 headers={"Content-Type": "application/json"})
    r = json.loads(urllib.request.urlopen(req, timeout=600).read())
    return (r.get("message") or {}).get("content") or "", r.get("prompt_eval_count")


def parse(txt):
    try:
        d = json.loads(txt)
        g = {k: int(d[k]) for k in "ABC"}
        b = str(d["best"]).strip().upper()
        if b in g and all(0 <= v <= 3 for v in g.values()):
            return g, b
    except Exception:
        pass
    return None


def read(reader, limit=None):
    url, model, fam = READERS[reader]
    out = P("R3_reader_%s.jsonl" % reader)
    done = set()
    if os.path.exists(out):
        done = {json.loads(l)["qid"] for l in open(out, encoding="utf-8")}
    qs = [q for q in load_pairs() if q["qid"] not in done]
    if limit:
        qs = qs[:limit]
    t0 = time.time()
    for n, q in enumerate(qs):
        order = list(range(3))
        random.Random("%d|%d|%s" % (SEED, q["qid"], reader)).shuffle(order)      # order[k] = candidate at letter k
        prompt = PROMPT.format(thought=q["text"], **{"ABC"[k]: q["cands"][order[k]]["text"] for k in range(3)})
        rec = {"qid": q["qid"], "reader": reader, "model": model, "family": fam,
               "order": [q["cands"][order[k]]["source"] for k in range(3)], "tries": 0}
        res = None
        for temp in (0.0, 0.4):
            rec["tries"] += 1
            t = time.time()
            try:
                txt, ptok = call(url, model, prompt, temp)
            except Exception as e:
                txt, ptok = "ERROR %s" % e, None
            rec["raw"], rec["prompt_tokens"], rec["secs"] = txt, ptok, round(time.time() - t, 2)
            res = parse(txt)
            if res:
                break
        if res:
            g, b = res
            rec["grades"] = {q["cands"][order[k]]["source"]: g["ABC"[k]] for k in range(3)}
            rec["best"] = q["cands"][order["ABC".index(b)]]["source"]
            rec["best_letter"] = b
        else:
            rec["grades"], rec["best"], rec["best_letter"] = None, None, None
        with open(out, "a", encoding="utf-8") as f:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
        if n % 50 == 0:
            print(reader, n, "of", len(qs), round(time.time() - t0), "s", flush=True)
    print(reader, "done", len(qs), round(time.time() - t0), "s")


# ───────────────────────────── fit ─────────────────────────────
def fit_clogit(X, y, l2=1.0):
    """X: (n, 3, d) standardised; y: (n,) chosen index. -> w"""
    from scipy.optimize import minimize
    d = X.shape[2]

    def nll(w):
        s = X @ w
        s = s - s.max(axis=1, keepdims=True)
        lp = s - np.log(np.exp(s).sum(axis=1, keepdims=True))
        p = np.exp(lp)
        g = -(X[np.arange(len(y)), y] - (p[:, :, None] * X).sum(axis=1)).sum(axis=0) + 2 * l2 * w
        return -lp[np.arange(len(y)), y].sum() + l2 * (w @ w), g
    r = minimize(nll, np.zeros(d), jac=True, method="L-BFGS-B")
    return r.x


def kappa(a, b):
    cats = sorted(set(a) | set(b))
    n = len(a)
    po = sum(1 for x, y in zip(a, b) if x == y) / n
    pe = sum((a.count(c) / n) * (b.count(c) / n) for c in cats)
    return (po - pe) / (1 - pe) if pe < 1 else float("nan")


def fit():
    from scipy.stats import spearmanr
    qs = load_pairs()
    nq = len(qs)
    dim = json.load(open(P("R3_dimension_check.json"), encoding="utf-8"))
    dead = set(dim["dead"]); sd = dim["numeric_sd"]
    labels = {}
    for rd in READERS:
        p = P("R3_reader_%s.jsonl" % rd)
        labels[rd] = {}
        if os.path.exists(p):
            for l in open(p, encoding="utf-8"):
                r = json.loads(l)
                labels[rd][r["qid"]] = r
    feats_all = SIX + TUP_F
    F = np.array([[[c["feat"][f] for f in feats_all] for c in q["cands"]] for q in qs])       # (nq, 3, 15)
    fi = {f: a for a, f in enumerate(feats_all)}
    train = np.array([q["split"] == "train" for q in qs])
    held = ~train

    def cols(names):
        return [fi[f] for f in names if f not in dead]
    ARMS = {"W": ["semantic_sim"], "W6": list(SIX), "WL": list(SIX) + list(TUP_F),
            "W+place": ["semantic_sim", "m_place"], "W+weather": ["semantic_sim", "m_weather"]}

    def judgments(readers, split_mask, only=None):
        rows = []
        for qi in range(nq):
            if not split_mask[qi] or (only is not None and qi not in only):
                continue
            for rd in readers:
                r = labels[rd].get(qi)
                if r and r.get("best"):
                    rows.append((qi, SOURCES.index(r["best"])))
        return np.array([a for a, _ in rows], dtype=int), np.array([b for _, b in rows], dtype=int)

    def run_arm(Fm, names, readers, only=None):
        c = cols(names)
        X = Fm[:, :, c]
        mu = X[train].reshape(-1, len(c)).mean(axis=0); s = X[train].reshape(-1, len(c)).std(axis=0); s[s == 0] = 1.0
        Xs = (X - mu) / s
        qtr, ytr = judgments(readers, train, only)
        w = fit_clogit(Xs[qtr], ytr)
        sc = Xs @ w
        pick = sc.argmax(axis=1)                                                   # per query
        if readers == PRIMARY and only is None and Fm is F:
            SCORES[tuple(names)] = sc
        return w, pick, [feats_all[a] for a in c]

    SCORES = {}

    def scrambled_F(seed, which):
        """which='tuple': permute candidates' context rows whole; 'five': permute the five non-wording features."""
        rng = np.random.default_rng(seed)
        Fm = F.copy()
        perm = rng.permutation(nq * 3)
        if which == "five":
            flat = F.reshape(nq * 3, -1)[perm].reshape(nq, 3, -1)
            for f in SIX[1:]:
                Fm[:, :, fi[f]] = flat[:, :, fi[f]]
        else:
            ctxs = [c["ctx"] for q in qs for c in q["cands"]]
            for qn, q in enumerate(qs):
                cc = {c: [ctxs[perm[qn * 3 + k]][c] for k in range(3)] for c in TUPLE}
                Fm[qn, :, len(SIX):] = tuple_match(q["ctx"], cc, sd)
        return Fm

    def correct(pick, readers, mask, only=None):
        """-> per-query mean correctness over the readers' judgments (nan if none)."""
        out = np.full(nq, np.nan)
        for qi in range(nq):
            if not mask[qi] or (only is not None and qi not in only):
                continue
            v = [1.0 if SOURCES.index(labels[rd][qi]["best"]) == pick[qi] else 0.0
                 for rd in readers if labels[rd].get(qi) and labels[rd][qi].get("best")]
            if v:
                out[qi] = np.mean(v)
        return out

    def boot(diff):
        d = diff[~np.isnan(diff)]
        rng = np.random.default_rng(SEED)
        m = [d[rng.integers(0, len(d), len(d))].mean() for _ in range(2000)]
        return [float(d.mean()), float(np.percentile(m, 2.5)), float(np.percentile(m, 97.5))]

    def table(readers, only=None):
        res = {"readers": list(readers), "arms": {}, "diffs": {}}
        corr = {}
        for arm, names in ARMS.items():
            w, pick, used = run_arm(F, names, readers, only)
            ch, ct = correct(pick, readers, held, only), correct(pick, readers, train, only)
            corr[arm] = ch
            grades = [labels[rd][qi]["grades"][SOURCES[pick[qi]]] for qi in range(nq) if held[qi]
                      and (only is None or qi in only) for rd in readers
                      if labels[rd].get(qi) and labels[rd][qi].get("grades")]
            res["arms"][arm] = {"heldout": float(np.nanmean(ch)), "train": float(np.nanmean(ct)),
                                "weights": {f: float(x) for f, x in zip(used, w)},
                                "pick_share": {s: float(np.mean(pick[held] == k)) for k, s in enumerate(SOURCES)},
                                "mean_grade_of_pick": float(np.mean(grades)) if grades else None}
        scr = {"WS": ("WL", "tuple"), "W6s": ("W6", "five"), "W+place_s": ("W+place", "tuple"),
               "W+weather_s": ("W+weather", "tuple")}
        for sname, (arm, which) in scr.items():
            per, vals = [], []
            for seed in range(20):
                w, pick, _ = run_arm(scrambled_F(seed, which), ARMS[arm], readers, only)
                c = correct(pick, readers, held, only)
                per.append(c); vals.append(float(np.nanmean(c)))
            corr[sname] = np.mean(np.stack(per), axis=0)
            res["arms"][sname] = {"heldout": float(np.mean(vals)), "min": min(vals), "max": max(vals), "of": arm}
        for a, b in (("W6", "W"), ("WL", "W"), ("WL", "WS"), ("W6", "W6s"), ("WL", "W6"), ("WS", "W"), ("W6s", "W"),
                     ("W+place", "W"), ("W+place", "W+place_s"), ("W+weather", "W"), ("W+weather", "W+weather_s")):
            res["diffs"]["%s-%s" % (a, b)] = boot(corr[a] - corr[b])
        res["n_heldout_queries"] = int(np.sum(~np.isnan(corr["W"])))
        return res

    out = {"queries": nq, "train": int(train.sum()), "heldout": int(held.sum()), "dead": sorted(dead)}
    out["reader"] = {}
    for rd in READERS:
        L = labels[rd]
        ok = [r for r in L.values() if r.get("best")]
        out["reader"][rd] = {
            "judgments": len(L), "valid": len(ok), "retried": sum(1 for r in L.values() if r["tries"] > 1),
            "best_by_letter": {x: sum(1 for r in ok if r["best_letter"] == x) for x in "ABC"},
            "best_by_source": {s: sum(1 for r in ok if r["best"] == s) for s in SOURCES},
            "best_by_source_heldout": {s: sum(1 for r in ok if r["best"] == s and held[r["qid"]]) for s in SOURCES},
            "mean_grade_by_source": {s: float(np.mean([r["grades"][s] for r in ok])) if ok else None for s in SOURCES},
            "best_not_top_grade": sum(1 for r in ok if r["grades"][r["best"]] < max(r["grades"].values())),
            "median_secs": float(np.median([r["secs"] for r in L.values()])) if L else None}
    out["agreement"] = {}
    names = [rd for rd in READERS if labels[rd]]
    for i in range(len(names)):
        for j in range(i + 1, len(names)):
            a, b = names[i], names[j]
            both = [q for q in range(nq) if labels[a].get(q, {}).get("best") and labels[b].get(q, {}).get("best")]
            ga = [labels[a][q]["grades"][s] for q in both for s in SOURCES]
            gb = [labels[b][q]["grades"][s] for q in both for s in SOURCES]
            out["agreement"]["%s~%s" % (a, b)] = {
                "n": len(both), "raw": float(np.mean([labels[a][q]["best"] == labels[b][q]["best"] for q in both])),
                "kappa_best": kappa([labels[a][q]["best"] for q in both], [labels[b][q]["best"] for q in both]),
                "spearman_grades": float(spearmanr(ga, gb)[0])}
    if all(labels[rd] for rd in PRIMARY):
        out["primary"] = table(PRIMARY)
        agree = {q for q in range(nq) if labels[PRIMARY[0]].get(q, {}).get("best")
                 and labels[PRIMARY[0]][q]["best"] == labels[PRIMARY[1]].get(q, {}).get("best")}
        out["agreed_only"] = table(PRIMARY, only=agree)
        out["agreed_only"]["n_agree"] = len(agree)
        for rd in PRIMARY:
            out["alone_" + rd] = table((rd,))
        if labels["falcon3"]:
            out["three_readers"] = table(tuple(READERS))
            out["alone_falcon3"] = table(("falcon3",))
        p = out["primary"]
        verdicts = {}
        for arm, ctl in (("W6", "W6s"), ("WL", "WS")):
            dw, dc = p["diffs"]["%s-W" % arm], p["diffs"]["%s-%s" % (arm, ctl)]
            verdicts[arm] = {"vs_W": dw, "vs_scrambled": dc,
                             "useful": bool(dw[0] >= 0.03 and dw[1] > 0 and dc[0] >= 0.03 and dc[1] > 0)}
        best = max(("W6", "WL"), key=lambda a: p["arms"][a]["heldout"])
        ctl = {"W6": "W6s", "WL": "WS"}[best]
        nu = p["diffs"]["%s-W" % best][0] < 0.01 or p["diffs"]["%s-%s" % (best, ctl)][0] < 0.01
        k = out["agreement"].get("gemma4~phi4", {}).get("kappa_best")
        out["verdict"] = {"per_arm": verdicts, "best_arm": best,
                          "result": "useful" if any(v["useful"] for v in verdicts.values())
                          else ("not useful" if nu else "inconclusive"),
                          "labels_weak": bool(k is not None and k < 0.20), "kappa_primary": k}
    json.dump(out, open(P("R3_result.json"), "w", encoding="utf-8"), indent=1)
    if SCORES:
        json.dump({arm: SCORES[tuple(names)].round(4).tolist() for arm, names in ARMS.items()
                   if tuple(names) in SCORES}, open(P("R3_scores.json"), "w", encoding="utf-8"))

    # labelled pairs for R4
    with open(P("R3_labelled_pairs.jsonl"), "w", encoding="utf-8") as f:
        for q in qs:
            for c in q["cands"]:
                row = {"qid": q["qid"], "split": q["split"], "query_fragment_id": q["fid"], "query_ts": q["ts"],
                       "memory_fragment_id": c["fid"], "memory_ts": c["ts"], "memory_origin": c["origin"],
                       "source_ranker": c["source"], "rank_cos": c["rank_cos"], "features": c["feat"], "labels": {}}
                for rd in READERS:
                    r = labels[rd].get(q["qid"])
                    if r and r.get("best"):
                        row["labels"][rd] = {"grade": r["grades"][c["source"]], "best": r["best"] == c["source"],
                                             "model": r["model"], "family": r["family"]}
                f.write(json.dumps(row, ensure_ascii=False) + "\n")
    print(json.dumps({k: out[k] for k in ("reader", "agreement", "verdict") if k in out}, indent=1))
    if "primary" in out:
        print(json.dumps({a: round(v["heldout"], 4) for a, v in out["primary"]["arms"].items()}))
        print(json.dumps({a: [round(x, 4) for x in v] for a, v in out["primary"]["diffs"].items()}))


if __name__ == "__main__":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    cmd = sys.argv[1]
    if cmd == "prep":
        prep()
    elif cmd == "read":
        read(sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else None)
    elif cmd == "fit":
        fit()
