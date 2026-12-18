"""J-5868: four relatedness sensors on the same pairs. Pre-registration: docs/lab/J-5868_relatedness_prereg.md (committed
before the run; every rule below is the registered one). Offline: imports nothing from core/ or nodes/; reads a COPY of
data/memory/nascence.db (mode=ro) and the ledgers under data/ read-only; writes only under docs/lab/J-5868_data/ (holds Du's
text: never commit it). Calls go to llama-server :11433 with plain requests (no core.model_client, so no live telemetry).

    python docs/lab/J-5868_relatedness_benchmark.py build|s0|s1|s2f|s2p|s3|report   (DB copy path in env J5868_DB)
"""
import collections, json, os, random, re, sys, time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "J-5868_data")
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
DB = os.environ.get("J5868_DB", os.path.join(ROOT, "data", "memory", "nascence.db"))
SEED, N_HYP, PER_BOOK, MIN_CHARS = 5868, 300, 6, 300
EMBED_MODEL = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
LLAMA = "http://127.0.0.1:11433"
EXCLUDED_ORIGINS = ("study", "gist", "understanding", "essay")
TOPK, DECAY = 20, (1.0, 0.5, 0.25)
os.makedirs(OUT, exist_ok=True)

# ---- S0: verbatim from core/guidance_learning.py (_STOP, _tokens, _overlap) ----
_STOP = set(("the a an and or but of to in on at for with as is are be it this that these those i you he she "
             "we they my your our their me us them not no so if then than what which who how why when will can "
             "a of my me i it is true isn rather").split())


def _tokens(s):
    return {w for w in re.findall(r"[a-z]{3,}", (s or "").lower()) if w not in _STOP}


def _overlap(a, b):
    ta, tb = _tokens(a), _tokens(b)
    if not ta or not tb:
        return 0.0
    return len(ta & tb) / min(len(ta), len(tb))


def jload(n, default=None):
    p = os.path.join(OUT, n)
    return json.load(open(p, encoding="utf-8")) if os.path.exists(p) else default


def jsave(n, obj):
    json.dump(obj, open(os.path.join(OUT, n), "w", encoding="utf-8"), ensure_ascii=False, default=lambda o: o.item() if hasattr(o, "item") else str(o))


def db():
    import sqlite3
    return sqlite3.connect("file:" + DB.replace("\\", "/") + "?mode=ro", uri=True)


def strip_tag(t):
    return re.sub(r"^\[From '.*?'\]\s*", "", t or "")


def norm(s):
    return re.sub(r"[^a-z0-9]", "", (s or "").lower())


def parts_of(tok, text, room=126):
    words, out, cur = text.split(), [], []
    for w in words:
        trial = " ".join(cur + [w])
        if cur and len(tok(trial)["input_ids"]) > room + 2:
            out.append(" ".join(cur)); cur = [w]
        else:
            cur.append(w)
    if cur:
        out.append(" ".join(cur))
    return out or [text]


_M = None


def embedder():
    global _M
    if _M is None:
        import torch
        torch.set_num_threads(2)
        from sentence_transformers import SentenceTransformer
        _M = SentenceTransformer(EMBED_MODEL, device="cpu")
    return _M


def embed_whole(texts):
    m = embedder(); out = []
    for t in texts:
        text = " ".join(t.split())
        ps = parts_of(m.tokenizer, text)
        ntok = [len(m.tokenizer(p)["input_ids"]) for p in ps]
        v = m.encode(ps, normalize_embeddings=True)
        w = np.array(ntok, dtype=float)[:, None]
        mean = (v * w).sum(0) / w.sum()
        out.append(mean / np.linalg.norm(mean))
    return np.array(out)


# ------------------------------------------------------------------ build
def build():
    c = db()
    qs = []
    for f in ("frontier.json", "frontier_archive.json"):
        qs += json.load(open(os.path.join(ROOT, "data", f), encoding="utf-8"))["questions"]
    seen_id, seen_txt, hyps = set(), set(), []
    for x in qs:
        a = x.get("asked_by")
        if not (isinstance(a, dict) and a.get("book_title") and a.get("fragment_id")):
            continue
        if x["id"] in seen_id or x["q"] in seen_txt:
            continue
        seen_id.add(x["id"]); seen_txt.add(x["q"])
        hyps.append({"id": x["id"], "q": x["q"], "title": a["book_title"], "born": x["born"],
                     "parent": (a.get("parent_q_id") or ""), "about_key": x.get("about_key") or ""})
    print("hypotheses with book birth:", len(hyps))
    rows = c.execute("select fragment_id,source_id,timestamp,length(content),embedding from memory_fragments "
                     "where origin='reading' and source_type='book'").fetchall()
    ids = [r[0] for r in rows]; books = [r[1] for r in rows]; ts = np.array([r[2] or 0 for r in rows]); ln = np.array([r[3] or 0 for r in rows])
    V = np.array([np.frombuffer(r[4], dtype=np.float32) if r[4] else np.zeros(384, np.float32) for r in rows])
    V = V / np.maximum(np.linalg.norm(V, axis=1, keepdims=True), 1e-9)
    stems = {}
    for b in set(books):
        stems[b] = norm(os.path.splitext(os.path.basename(b))[0])
    by_stem = collections.defaultdict(list)
    for b, s in stems.items():
        by_stem[s].append(b)
    def match(title):
        t = norm(title); hit = [b for s, bs in by_stem.items() if s.startswith(t) or t.startswith(s) for b in bs]
        return hit[0] if len(hit) == 1 else None
    ok = []
    for h in hyps:
        b = match(h["title"])
        if b:
            h["book"] = b; ok.append(h)
    print("matched to a book file:", len(ok), "of", len(hyps))
    print("fragment ts vs born units:", float(ts[ts > 0].min()), float(ts.max()), ok[0]["born"])
    book_of = np.array(books)
    rng = random.Random(SEED)
    bybook = collections.defaultdict(list)
    for h in ok:
        bybook[h["book"]].append(h)
    capped = []
    for b in sorted(bybook):
        v = sorted(bybook[b], key=lambda h: h["id"]); rng.shuffle(v); capped += v[:PER_BOOK]
    capped.sort(key=lambda h: h["id"]); rng.shuffle(capped)
    cand = []
    hv = embed_whole([h["q"] for h in capped])
    for h, vec in zip(capped, hv):
        m = (ts < h["born"]) & (ln >= MIN_CHARS)
        pos = np.where(m & (book_of == h["book"]))[0]; neg = np.where(m & (book_of != h["book"]))[0]
        if len(pos) == 0 or len(neg) < 3:
            continue
        hard = int(neg[np.argmax(V[neg] @ vec)])
        p = int(pos[rng.randrange(len(pos))])
        rest = [int(i) for i in neg if i != hard]
        r2 = rng.sample(range(len(rest)), 2)
        cand.append({"hyp": h, "cands": [{"i": p, "label": 1, "kind": "pos"}, {"i": hard, "label": 0, "kind": "hard"},
                                         {"i": rest[r2[0]], "label": 0, "kind": "rand"}, {"i": rest[r2[1]], "label": 0, "kind": "rand"}]})
        if len(cand) >= N_HYP:
            break
    need = sorted({k["i"] for c_ in cand for k in c_["cands"]})
    text = {}
    for chunk in range(0, len(need), 500):
        part = need[chunk:chunk + 500]
        q = "select fragment_id,content from memory_fragments where fragment_id in (%s)" % ",".join("?" * len(part))
        for fid, content in c.execute(q, [ids[i] for i in part]):
            text[fid] = strip_tag(content)
    pairs = []
    for c_ in cand:
        h = c_["hyp"]
        for k in c_["cands"]:
            fid = ids[k["i"]]
            pairs.append({"hid": h["id"], "q": h["q"], "born": h["born"], "parent": h["parent"], "about_key": h["about_key"],
                          "book": os.path.basename(h["book"]), "fid": fid, "pbook": os.path.basename(books[k["i"]]),
                          "label": k["label"], "kind": k["kind"], "text": text[fid]})
    jsave("pairs.json", pairs)
    print("hypotheses", len(cand), "pairs", len(pairs), "books", len({p["book"] for p in pairs if p["label"]}))


# ------------------------------------------------------------------ scoring stages
def stage_s0():
    pairs = jload("pairs.json"); t = time.time()
    s = [_overlap(p["q"], p["text"]) for p in pairs]
    jsave("s0.json", {"scores": s, "sec_per_pair": (time.time() - t) / len(pairs)})
    print("S0 done", np.median(s))


def stage_s1():
    pairs = jload("pairs.json"); t = time.time()
    hq = sorted({p["q"] for p in pairs}); pt = sorted({p["fid"] for p in pairs}); txt = {p["fid"]: p["text"] for p in pairs}
    qv = dict(zip(hq, embed_whole(hq))); pv = dict(zip(pt, embed_whole([txt[f] for f in pt])))
    s = [float(qv[p["q"]] @ pv[p["fid"]]) for p in pairs]
    jsave("s1.json", {"scores": s, "sec_per_pair": (time.time() - t) / len(pairs)})
    np.save(os.path.join(OUT, "s1_hypvecs.npy"), np.array([qv[q] for q in hq])); jsave("s1_hypq.json", hq)
    print("S1 done", np.median(s))


def _post(path, body, tries=3):
    import requests
    for k in range(tries):
        try:
            r = requests.post(LLAMA + path, json=body, timeout=300)
            r.raise_for_status(); return r.json()
        except Exception:
            if k == tries - 1:
                raise
            time.sleep(2)


def stage_s2f():
    pairs = jload("pairs.json"); fn = os.path.join(OUT, "s2f.jsonl")
    done = {}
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
            r = _post("/v1/chat/completions", {"messages": [{"role": "user", "content": msg}], "max_tokens": 1, "temperature": 0,
                                               "logprobs": True, "top_logprobs": 10, "chat_template_kwargs": {"enable_thinking": False}})
            top = {x["token"]: x["logprob"] for x in r["choices"][0]["logprobs"]["content"][0]["top_logprobs"]}
            la, lb = top.get("A", -20.0), top.get("B", -20.0)
            d = {"k": k, "A": la, "B": lb, "score": la - lb, "first": r["choices"][0]["message"]["content"]}
            f.write(json.dumps(d) + "\n"); f.flush(); done[k] = d
            if i % 100 == 0:
                print("s2f", i, len(pairs), round(time.time() - t), "s", flush=True)
    sc = [done[p["hid"] + "|" + p["fid"]]["score"] for p in pairs]
    jsave("s2f.json", {"scores": sc, "sec_per_pair": (time.time() - t) / max(1, len(pairs) - n0)})
    print("S2F done")


def _tok(t):
    return _post("/tokenize", {"content": t, "add_special": False})["tokens"]


def _lp_seq(prefix_ids, hyp_ids, miss):
    tot = 0.0
    for i in range(len(hyp_ids)):
        r = _post("/completion", {"prompt": prefix_ids + hyp_ids[:i], "n_predict": 1, "n_probs": 256, "temperature": 0,
                                  "cache_prompt": True})
        top = r["completion_probabilities"][0]["top_logprobs"]
        d = {x["id"]: x["logprob"] for x in top}
        if hyp_ids[i] in d:
            tot += d[hyp_ids[i]]
        else:
            tot += min(d.values()); miss[0] += 1
    return tot


def stage_s2p():
    pairs = jload("pairs.json"); fn = os.path.join(OUT, "s2p.jsonl"); done = {}
    if os.path.exists(fn):
        for l in open(fn, encoding="utf-8"):
            try:
                d = json.loads(l); done[d["k"]] = d
            except Exception:
                pass
    t = time.time(); n0 = len(done); suffix = "A question or claim that this passage bears on:"
    unc = {}
    with open(fn, "a", encoding="utf-8") as f:
        for i, p in enumerate(pairs):
            k = p["hid"] + "|" + p["fid"]
            if k in done:
                continue
            h = _tok(" " + p["q"]); miss = [0]
            if p["hid"] not in unc:
                m2 = [0]; unc[p["hid"]] = (_lp_seq(_tok(suffix), h, m2), m2[0])
            cond = _lp_seq(_tok("Passage:\n" + p["text"] + "\n\n" + suffix), h, miss)
            d = {"k": k, "cond": cond, "uncond": unc[p["hid"]][0], "score": cond - unc[p["hid"]][0], "ntok": len(h),
                 "miss_cond": miss[0], "miss_uncond": unc[p["hid"]][1]}
            f.write(json.dumps(d) + "\n"); f.flush(); done[k] = d
            if i % 50 == 0:
                print("s2p", i, len(pairs), round(time.time() - t), "s", flush=True)
    sc = [done[p["hid"] + "|" + p["fid"]]["score"] for p in pairs]
    jsave("s2p.json", {"scores": sc, "sec_per_pair": (time.time() - t) / max(1, len(pairs) - n0),
                       "misses": sum(d["miss_cond"] + d["miss_uncond"] for d in done.values()),
                       "tokens": sum(d["ntok"] * 2 for d in done.values())})
    print("S2P done")


# ------------------------------------------------------------------ S3
def stage_s3():
    pairs = jload("pairs.json"); c = db(); tload = time.time()
    meta = {}
    for fid, o, ts_ in c.execute("select fragment_id,origin,timestamp from memory_fragments"):
        meta[fid] = (o, ts_ or 0)
    keep = {f for f, (o, _) in meta.items() if o not in EXCLUDED_ORIGINS}
    ids, vs, tss = [], [], []
    for fid, emb in c.execute("select fragment_id,embedding from memory_fragments where embedding is not null"):
        if fid in keep and emb is not None and len(emb) == 1536:
            ids.append(fid); vs.append(np.frombuffer(emb, dtype=np.float32)); tss.append(meta[fid][1])
    V = np.array(vs); V = V / np.maximum(np.linalg.norm(V, axis=1, keepdims=True), 1e-9); TS = np.array(tss); del vs
    # hubs: key -> list of (member, ts); member -> list of (hub, ts)
    members = collections.defaultdict(list); kinds = collections.Counter(); touched = collections.defaultdict(set)
    def add(hub, frag, ts_, kind):
        if frag in keep:
            members[hub].append((frag, ts_)); kinds[kind] += 1; touched[kind].add(frag)
    for n, l in enumerate(open(os.path.join(ROOT, "data", "co_recall_ledger.jsonl"), encoding="utf-8")):
        try:
            d = json.loads(l)
        except Exception:
            continue
        if len(d.get("ids", [])) >= 2:
            for i in d["ids"]:
                add(("cr", n), i, d["ts"], "co_recall")
    for et, sk, si, dk, di, cr in c.execute("select edge_type,src_kind,src_id,dst_kind,dst_id,created from memory_edges"):
        cr = cr or 0
        if et == "dreamt_from" and dk == "fragment":
            add(("dream", si), di, cr, "dreamt_from")
        elif et == "part_of" and sk == "fragment":
            add(("dream", di), si, cr, "part_of")
        elif et in ("answers", "resolves") and sk == "fragment":
            add((et, dk, di), si, cr, et)
        elif et == "co_recalled_developing" and sk == "fragment" and dk == "fragment":
            hub = ("crd", min(si, di), max(si, di)); add(hub, si, cr, et); add(hub, di, cr, et)
        elif et == "kept_from" and dk == "fragment":
            add(("kept", si), di, cr, et)
        elif et in ("correspondence_with", "wrote_to", "received_from") and sk == "fragment":
            add((et, di), si, cr, et)
    hubs_of = collections.defaultdict(list)
    for h, ms in members.items():
        for f, t_ in ms:
            hubs_of[f].append((h, t_))
    load_s = time.time() - tload
    reading = {p["fid"] for p in pairs}
    link_counts = {k: {"memberships": kinds[k], "distinct_fragments": len(touched[k]),
                       "reading_fragments": sum(1 for f in touched[k] if meta[f][0] == "reading")} for k in kinds}
    print("graph load s", round(load_s), "link kinds", json.dumps(link_counts))
    hv = dict(zip(jload("s1_hypq.json"), np.load(os.path.join(OUT, "s1_hypvecs.npy"))))
    byh = collections.defaultdict(list)
    for i, p in enumerate(pairs):
        byh[p["hid"]].append(i)
    scores = [0.0] * len(pairs); t = time.time(); cov = 0
    for hid, idxs in byh.items():
        p0 = pairs[idxs[0]]; born = p0["born"]; blocked = {p0["hid"], p0["parent"], p0["about_key"]}
        sim = V @ hv[p0["q"]]; sim[TS >= born] = -9
        top = np.argpartition(-sim, TOPK)[:TOPK]
        a = {ids[j]: max(float(sim[j]), 0.0) for j in top if sim[j] > -9}
        def valid_hubs(f):
            return [h for h, t_ in hubs_of.get(f, ()) if t_ < born and not (isinstance(h, tuple) and any(x in blocked for x in h[1:] if isinstance(x, str)))]
        def valid_members(h):
            return [f for f, t_ in members[h] if t_ < born]
        total = collections.defaultdict(float)
        for hop in range(3):
            hub_in = collections.defaultdict(float); own = {}
            for f, af in a.items():
                hs = valid_hubs(f)
                for h in hs:
                    hub_in[h] += af / len(hs); own[(h, f)] = af / len(hs)
            nxt = collections.defaultdict(float)
            for h, ah in hub_in.items():
                ms = list(dict.fromkeys(valid_members(h)))
                if len(ms) < 2:
                    continue
                for m in ms:
                    nxt[m] += (ah - own.get((h, m), 0.0)) / (len(ms) - 1)
            for f, v in nxt.items():
                total[f] += DECAY[hop] * v
            a = nxt
        for i in idxs:
            scores[i] = float(total.get(pairs[i]["fid"], 0.0))
    nz = sum(1 for s in scores if s > 0)
    jsave("s3.json", {"scores": scores, "sec_per_pair": (time.time() - t) / len(pairs), "graph_load_sec": load_s,
                      "link_counts": link_counts, "coverage_nonzero": nz / len(pairs),
                      "coverage_pos": float(np.mean([s > 0 for s, p in zip(scores, pairs) if p["label"]])),
                      "coverage_neg": float(np.mean([s > 0 for s, p in zip(scores, pairs) if not p["label"]]))})
    print("S3 done; coverage", nz / len(pairs))


# ------------------------------------------------------------------ report
def auc(pos, neg):
    pos, neg = np.asarray(pos, float), np.asarray(neg, float)
    allv = np.concatenate([pos, neg]); from scipy.stats import rankdata
    r = rankdata(allv)
    return (r[:len(pos)].sum() - len(pos) * (len(pos) + 1) / 2) / (len(pos) * len(neg))


def report():
    from scipy.stats import rankdata
    pairs = jload("pairs.json"); H = collections.OrderedDict()
    for i, p in enumerate(pairs):
        H.setdefault(p["hid"], []).append(i)
    hids = list(H)
    S = {n: np.array(jload(f + ".json")["scores"], float) for n, f in (("S0", "s0"), ("S1", "s1"), ("S2F", "s2f"), ("S2P", "s2p"), ("S3", "s3")) if jload(f + ".json")}
    def within_rank(sc):
        out = np.zeros(len(sc))
        for h, idx in H.items():
            out[idx] = (rankdata(sc[idx]) - 1) / (len(idx) - 1)
        return out
    S["C12"] = (within_rank(S["S1"]) + within_rank(S["S2F"])) / 2 if "S2F" in S else None
    S["C12P"] = (within_rank(S["S1"]) + within_rank(S["S2P"])) / 2 if "S2P" in S else None
    S["C13"] = (within_rank(S["S1"]) + within_rank(S["S3"])) / 2 if "S3" in S else None
    S = {k: v for k, v in S.items() if v is not None}
    lab = np.array([p["label"] for p in pairs]); kind = np.array([p["kind"] for p in pairs])
    posidx = np.array([H[h][[pairs[i]["label"] for i in H[h]].index(1)] for h in hids])
    med = float(np.median(S["S0"][posidx])); low = [k for k, h in enumerate(hids) if S["S0"][posidx[k]] < med]
    sets = {"full": list(range(len(hids))), "low_overlap": low}
    res = {"n_hyp": len(hids), "n_pairs": len(pairs), "s0_pos_median": med, "n_low": len(low), "sensors": {}}
    def pooled(sc, hsel, only=None):
        P, N = [], []
        for k in hsel:
            for i in H[hids[k]]:
                if pairs[i]["label"]:
                    P.append(sc[i])
                elif only is None or pairs[i]["kind"] == only:
                    N.append(sc[i])
        return auc(P, N)
    def at_k(sc, hsel):
        p1 = h3 = 0.0
        for k in hsel:
            idx = H[hids[k]]; s = sc[idx]; l = lab[idx]; ps = s[l == 1][0]; ns = s[l == 0]
            nb, nt = int((ns > ps).sum()), int((ns == ps).sum())
            p1 += (1 / (1 + nt)) if nb == 0 else 0.0
            h3 += sum(1 for pos in range(nb + 1, nb + nt + 2) if pos <= 3) / (nt + 1)
        return p1 / len(hsel), h3 / len(hsel)
    rng = np.random.default_rng(SEED); boots = {nm: [rng.integers(0, len(hs), len(hs)) for _ in range(1000)] for nm, hs in sets.items()}
    for nm, hs in sets.items():
        hs = np.array(hs)
        for sname, sc in S.items():
            d = res["sensors"].setdefault(sname, {})
            a = pooled(sc, hs); b = [pooled(sc, hs[bi]) for bi in boots[nm]]
            p1, h3 = at_k(sc, hs)
            d[nm] = {"auc": a, "ci": [float(np.percentile(b, 2.5)), float(np.percentile(b, 97.5))], "p@1": p1, "hit@3": h3,
                     "auc_random_neg_only": pooled(sc, hs, "rand"), "auc_hard_neg_only": pooled(sc, hs, "hard")}
            if sname != "S1":
                diffs = [pooled(sc, hs[bi]) - pooled(S["S1"], hs[bi]) for bi in boots[nm]]
                dd = a - pooled(S["S1"], hs)
                d[nm]["diff_vs_S1"] = {"diff": dd, "ci": [float(np.percentile(diffs, 2.5)), float(np.percentile(diffs, 97.5))]}
    for sname, d in res["sensors"].items():
        ex = jload({"S0": "s0", "S1": "s1", "S2F": "s2f", "S2P": "s2p", "S3": "s3"}.get(sname, "s0") + ".json") or {}
        d["sec_per_pair"] = ex.get("sec_per_pair") if sname in ("S0", "S1", "S2F", "S2P", "S3") else None
        if sname != "S1":
            f_, l_ = d["full"].get("diff_vs_S1"), d["low_overlap"].get("diff_vs_S1")
            d["beats_S1"] = bool(f_ and l_ and f_["diff"] >= 0.05 and f_["ci"][0] > 0 and l_["diff"] >= 0.05 and l_["ci"][0] > 0)
        d["useful_alone_full"] = d["full"]["auc"] >= 0.70
    for k in ("s2p", "s3"):
        j = jload(k + ".json")
        if j:
            res[k + "_extra"] = {x: j[x] for x in j if x not in ("scores",)}
    res["random_baseline"] = {"p@1": 0.25, "hit@3": 0.75}
    jsave("results.json", res)
    print(json.dumps({s: {n: {k: (round(v, 3) if isinstance(v, float) else v) for k, v in d[n].items() if k in ("auc", "p@1", "hit@3", "auc_random_neg_only", "auc_hard_neg_only")} for n in ("full", "low_overlap")} for s, d in res["sensors"].items()}, indent=1))
    for s, d in res["sensors"].items():
        print(s, "CI full", [round(x, 3) for x in d["full"]["ci"]], "low", [round(x, 3) for x in d["low_overlap"]["ci"]],
              "diff full", d["full"].get("diff_vs_S1"), "diff low", d["low_overlap"].get("diff_vs_S1"), "beats", d.get("beats_S1"),
              "useful", d["useful_alone_full"], "sec/pair", d["sec_per_pair"])
    print("n_hyp", res["n_hyp"], "pairs", res["n_pairs"], "low-overlap hyps", res["n_low"], "S0 pos median", med)


if __name__ == "__main__":
    {"build": build, "s0": stage_s0, "s1": stage_s1, "s2f": stage_s2f, "s2p": stage_s2p, "s3": stage_s3, "report": report}[sys.argv[1]]()
