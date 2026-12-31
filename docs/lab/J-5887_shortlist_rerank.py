"""J-5887: shortlist (S1 top-10) then S2F re-rank vs S1, S2F-all, C12. Offline lab; :11433 only. See J-5887_nightmatch_prereg.md.
Usage: python J-5887_shortlist_rerank.py build | s1 | s2f | report"""
import collections, importlib.util, json, os, random, sys, time
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "J-5887_data"); os.makedirs(OUT, exist_ok=True)
spec = importlib.util.spec_from_file_location("b5868", os.path.join(HERE, "J-5868_relatedness_benchmark.py"))
B = importlib.util.module_from_spec(spec); spec.loader.exec_module(B)
SEED, N_HYP, PER_BOOK, MIN_CHARS, NNEAR, NRAND = 5871, 300, 6, 300, 10, 29


def jl(n, d=None):
    p = os.path.join(OUT, n)
    return json.load(open(p, encoding="utf-8")) if os.path.exists(p) else d


def js(n, o):
    json.dump(o, open(os.path.join(OUT, n), "w", encoding="utf-8"), ensure_ascii=False)


def build():
    c = B.db()
    used = {p["hid"] for p in json.load(open(os.path.join(HERE, "J-5868_data", "pairs.json"), encoding="utf-8"))}
    qs = []
    for f in ("frontier.json", "frontier_archive.json"):
        qs += json.load(open(os.path.join(B.ROOT, "data", f), encoding="utf-8"))["questions"]
    sid, stx, hyps = set(), set(), []
    for x in qs:
        a = x.get("asked_by")
        if not (isinstance(a, dict) and a.get("book_title") and a.get("fragment_id")):
            continue
        if x["id"] in sid or x["q"] in stx or x["id"] in used:
            continue
        sid.add(x["id"]); stx.add(x["q"]); hyps.append({"id": x["id"], "q": x["q"], "title": a["book_title"], "born": x["born"]})
    rows = c.execute("select fragment_id,source_id,timestamp,length(content),embedding from memory_fragments "
                     "where origin='reading' and source_type='book'").fetchall()
    ids = [r[0] for r in rows]; books = [r[1] for r in rows]; ts = np.array([r[2] or 0 for r in rows]); ln = np.array([r[3] or 0 for r in rows])
    V = np.array([np.frombuffer(r[4], dtype=np.float32) if r[4] else np.zeros(384, np.float32) for r in rows])
    V = V / np.maximum(np.linalg.norm(V, axis=1, keepdims=True), 1e-9)
    by_stem = collections.defaultdict(list)
    for b in set(books):
        by_stem[B.norm(os.path.splitext(os.path.basename(b))[0])].append(b)
    def match(title):
        t = B.norm(title); hit = [b for s, bs in by_stem.items() if s.startswith(t) or t.startswith(s) for b in bs]
        return hit[0] if len(hit) == 1 else None
    ok = []
    for h in hyps:
        b = match(h["title"])
        if b:
            h["book"] = b; ok.append(h)
    print("eligible new claims:", len(ok))
    book_of = np.array(books); rng = random.Random(SEED)
    bb = collections.defaultdict(list)
    for h in ok:
        bb[h["book"]].append(h)
    capped = []
    for b in sorted(bb):
        v = sorted(bb[b], key=lambda h: h["id"]); rng.shuffle(v); capped += v[:PER_BOOK]
    capped.sort(key=lambda h: h["id"]); rng.shuffle(capped)
    hv = B.embed_whole([h["q"] for h in capped]); cand = []
    for h, vec in zip(capped, hv):
        m = (ts < h["born"]) & (ln >= MIN_CHARS)
        pos = np.where(m & (book_of == h["book"]))[0]; neg = np.where(m & (book_of != h["book"]))[0]
        if len(pos) == 0 or len(neg) < NNEAR + NRAND:
            continue
        near = neg[np.argsort(-(V[neg] @ vec))[:NNEAR]]
        ns = set(int(i) for i in near); rest = [int(i) for i in neg if int(i) not in ns]
        rnd = rng.sample(rest, NRAND)
        cs = [{"i": int(pos[rng.randrange(len(pos))]), "label": 1, "kind": "pos"}] + \
             [{"i": int(i), "label": 0, "kind": "near"} for i in near] + [{"i": i, "label": 0, "kind": "rand"} for i in rnd]
        rng.shuffle(cs); cand.append((h, cs))
        if len(cand) >= N_HYP:
            break
    need = sorted({k["i"] for _, cs in cand for k in cs}); text = {}
    for ch in range(0, len(need), 500):
        part = need[ch:ch + 500]
        q = "select fragment_id,content from memory_fragments where fragment_id in (%s)" % ",".join("?" * len(part))
        for fid, content in c.execute(q, [ids[i] for i in part]):
            text[fid] = B.strip_tag(content)
    pairs = [{"hid": h["id"], "q": h["q"], "book": os.path.basename(h["book"]), "fid": ids[k["i"]], "pbook": os.path.basename(books[k["i"]]),
              "label": k["label"], "kind": k["kind"], "text": text[ids[k["i"]]]} for h, cs in cand for k in cs]
    js("pairs.json", pairs)
    print("claims", len(cand), "pairs", len(pairs), "books", len({h["book"] for h, _ in cand}))


def s1():
    pairs = jl("pairs.json"); t = time.time()
    hq = sorted({p["q"] for p in pairs}); pt = sorted({p["fid"] for p in pairs}); tx = {p["fid"]: p["text"] for p in pairs}
    qv = dict(zip(hq, B.embed_whole(hq))); pv = dict(zip(pt, B.embed_whole([tx[f] for f in pt])))
    js("s1.json", {"scores": [float(qv[p["q"]] @ pv[p["fid"]]) for p in pairs], "sec": time.time() - t, "n_claims": len(hq)})
    print("S1 done", round(time.time() - t), "s")


def s2f():
    pairs = jl("pairs.json"); fn = os.path.join(OUT, "s2f.jsonl"); done = {}
    if os.path.exists(fn):
        for l in open(fn, encoding="utf-8"):
            try:
                d = json.loads(l); done[d["k"]] = d
            except Exception:
                pass
    t = time.time(); n0 = len(done)
    with open(fn, "a", encoding="utf-8") as f:
        for i, p in enumerate(pairs):
            k = p["hid"] + "|" + p["fid"]
            if k in done:
                continue
            msg = ("Does this passage bear on this question or claim? Answer A if it does, B if it does not.\n\nPassage:\n"
                   + p["text"] + "\n\nQuestion or claim:\n" + p["q"] + "\n\nAnswer with one letter, A or B.")
            r = B._post("/v1/chat/completions", {"messages": [{"role": "user", "content": msg}], "max_tokens": 1, "temperature": 0,
                                                 "logprobs": True, "top_logprobs": 10, "chat_template_kwargs": {"enable_thinking": False}})
            top = {x["token"]: x["logprob"] for x in r["choices"][0]["logprobs"]["content"][0]["top_logprobs"]}
            la, lb = top.get("A", -20.0), top.get("B", -20.0)
            t1 = time.time()
            f.write(json.dumps({"k": k, "score": la - lb, "sec": None}) + "\n"); f.flush(); done[k] = 1
            if i % 200 == 0:
                print("s2f", i, len(pairs), round(time.time() - t), "s", flush=True)
    nn = max(1, len(pairs) - n0)
    js("s2f_timing.json", {"sec_per_call": round((time.time() - t) / nn, 3), "calls_this_run": nn})
    print("S2F done", round(time.time() - t), "s this run")


def ranks_desc(sc):  # position 0 = best; ties broken by index
    return np.argsort(-np.asarray(sc), kind="stable")


def load_scores():
    pairs = jl("pairs.json"); s1_ = jl("s1.json")["scores"]; d = {}
    for l in open(os.path.join(OUT, "s2f.jsonl"), encoding="utf-8"):
        x = json.loads(l); d[x["k"]] = x["score"]
    s2 = [d[p["hid"] + "|" + p["fid"]] for p in pairs]
    groups = collections.OrderedDict()
    for i, p in enumerate(pairs):
        groups.setdefault(p["hid"], []).append(i)
    return pairs, np.array(s1_), np.array(s2), groups


def rankers(s1v, s2v, idx):
    """return final ordering (list of local positions best first) for each ranker over a claim's candidates idx"""
    from scipy.stats import rankdata
    a, b = s1v[idx], s2v[idx]; n = len(idx)
    oa = list(ranks_desc(a)); ob = list(ranks_desc(b))
    sl = oa[:10]; oc = sorted(sl, key=lambda j: -b[j]) + oa[10:]
    c12 = (rankdata(a) + rankdata(b)) / (2 * n); od = list(ranks_desc(c12))
    return {"a_S1": oa, "b_S2F": ob, "c_shortlist": oc, "d_C12": od}


def metrics_for(order, lab):
    pos_rank = [r for r, j in enumerate(order) if lab[j] == 1][0]  # 0-based
    n = len(order)
    return {"p1": float(pos_rank == 0), "hit3": float(pos_rank < 3), "mrr": 1.0 / (pos_rank + 1), "auc": 1.0 - pos_rank / (n - 1)}


def report():
    pairs, s1v, s2v, groups = load_scores(); per = {}
    names = ["a_S1", "b_S2F", "c_shortlist", "d_C12"]; keys = ["p1", "hit3", "mrr", "auc"]
    claims = []
    for hid, idx in groups.items():
        idx = np.array(idx); lab = [pairs[i]["label"] for i in idx]
        R = rankers(s1v, s2v, idx); claims.append({"hid": hid, "book": pairs[idx[0]]["book"], "m": {n: metrics_for(R[n], lab) for n in names},
                                                    "rank": {n: [pairs[idx[j]]["fid"] for j in R[n]] for n in ("a_S1", "c_shortlist")}})
    books = sorted({c["book"] for c in claims}); byb = collections.defaultdict(list)
    for i, c in enumerate(claims):
        byb[c["book"]].append(i)
    rng = np.random.default_rng(SEED)
    arr = {n: {k: np.array([c["m"][n][k] for c in claims]) for k in keys} for n in names}
    boots = [np.concatenate([byb[books[j]] for j in rng.integers(0, len(books), len(books))]) for _ in range(2000)]
    lines = ["claims %d  books %d  pairs %d" % (len(claims), len(books), len(pairs)), "%-14s %-10s %-10s %-10s %-10s  S2F calls/claim" % ("ranker", "P@1", "hit@3", "MRR", "AUC")]
    calls = {"a_S1": 0, "b_S2F": 40, "c_shortlist": 10, "d_C12": 40}
    for n in names:
        cells = []
        for k in keys:
            m = arr[n][k].mean(); bs = [arr[n][k][b].mean() for b in boots]
            cells.append("%.3f[%.3f,%.3f]" % (m, np.percentile(bs, 2.5), np.percentile(bs, 97.5)))
        lines.append("%-14s %s  %d" % (n, "  ".join(cells), calls[n]))
    def diff(x, y, k="mrr"):
        d = arr[x][k] - arr[y][k]; bs = [d[b].mean() for b in boots]
        return d.mean(), np.percentile(bs, 2.5), np.percentile(bs, 97.5)
    for x, y in (("c_shortlist", "a_S1"), ("c_shortlist", "b_S2F"), ("d_C12", "a_S1"), ("b_S2F", "a_S1")):
        m, lo, hi = diff(x, y); lines.append("MRR %s - %s = %+.3f  CI [%+.3f, %+.3f]" % (x, y, m, lo, hi))
    mc, mb = arr["c_shortlist"]["mrr"].mean(), arr["b_S2F"]["mrr"].mean()
    m, lo, hi = diff("c_shortlist", "a_S1")
    p1 = mc >= 0.9 * mb; p2 = (m >= 0.05 and lo > 0)
    lines.append("PASS1 (c MRR >= 0.9 x b MRR: %.3f vs %.3f) %s" % (mc, 0.9 * mb, p1))
    lines.append("PASS2 (c - a >= 0.05, CI > 0) %s" % p2)
    t = jl("s1.json"); n_s2 = sum(1 for _ in open(os.path.join(OUT, "s2f.jsonl")))
    lines.append("S1 seconds total %.0f (%.2f per claim); S2F measured ~%s s/call from the run log" % (t["sec"], t["sec"] / len(claims), jl("s2f_timing.json", {}).get("sec_per_call", "n/a")))
    # recall of positive within S1 top-10
    inn = np.mean([1.0 if any(c["rank"]["a_S1"][:10][j] and True for j in range(0)) else 0 for c in claims])
    kinds = {}
    js("report_rows.json", claims)
    # disagreements a vs c at rank 1
    dis = [c for c in claims if c["rank"]["a_S1"][0] != c["rank"]["c_shortlist"][0]]
    lines.append("claims where top-1 of (a) differs from (c): %d" % len(dis))
    random.Random(SEED).shuffle(dis); js("disagree20.json", dis[:20])
    open(os.path.join(OUT, "report.txt"), "w").write("\n".join(lines)); print("\n".join(lines))


if __name__ == "__main__":
    {"build": build, "s1": s1, "s2f": s2f, "report": report}[sys.argv[1]]()
