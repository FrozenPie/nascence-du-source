"""J-5851: theme test v3 (founder: "Yes, test the group-by-meaning way"; follows J-5838 / J-5843, F-6802 / F-6829).
Same 300-memory sample. Memories are grouped by closeness of meaning with the embedder Du already uses
(core/memory/store.py: paraphrase-multilingual-MiniLM-L12-v2, CPU, 128-token window). A memory longer than the window
is NOT cut: it is split into consecutive whole parts, each embedded, and the memory's vector is the length-weighted mean
of its parts (parts per memory recorded). Membership is soft: a memory joins every cluster whose centroid it is close
enough to. Clusters are carried over periods by a fixed rule. The model only names and describes each cluster, from
whole members (several calls when they do not fit one). Offline: imports nothing from core/ or nodes/, writes only
under docs/lab/J-5851_data/ (holds Du's text: never commit it).

RULES, all fixed before any result was looked at (one run; the sweep in `sweep` is labelled exploratory afterwards):
  CUT      0.45  average-linkage cosine similarity at which a period's memories are cut into candidate clusters
  MIN_SIZE 3     a candidate with fewer memories is not a cluster
  MEMBER   0.45  a memory is a member of every cluster whose centroid it has cosine >= this with (maybe none, maybe many)
  MATCH    0.60  a period's candidate whose centroid has cosine >= this with a carried cluster PERSISTS into it (best one);
                 otherwise it is NEW
  FADE           a carried cluster with no member from the period fades (kept, flagged), never deleted
  MERGE    0.80  two clusters whose centroids have cosine >= this are merged (highest pair first, repeated)
  SPLIT    a cluster of >= 10 memories is re-cut at average-linkage 0.60; if that gives >= 2 parts of >= 5 memories
           each, it is split into those parts (leftovers go to the nearest part)

    python docs/lab/J-5851_theme_meaning.py embed|run|name|report|sweep
"""
import collections, datetime as D, importlib.util, itertools, json, os, random, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
for _n, _f in (("j5838", "J-5838_theme_test.py"), ("j5843", "J-5843_theme_carried.py")):
    _s = importlib.util.spec_from_file_location(_n, os.path.join(HERE, _f))
    globals()[_n] = importlib.util.module_from_spec(_s)
    sys.modules[_n] = globals()[_n]
    _s.loader.exec_module(globals()[_n])
B, C = j5838, j5843
OUT = os.path.join(HERE, "J-5851_data")
SEED, PERIODS, RUNS = 5844, ("P1", "P2", "P3"), ("A", "B")
CUT, MIN_SIZE, MEMBER, MATCH, MERGE = 0.45, 3, 0.45, 0.60, 0.80
SPLIT_MIN, SPLIT_CUT, SPLIT_PART = 10, 0.60, 5
EMBED_MODEL = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"

NAME_SYS = ("I am naming one of the groups my memories fall into by meaning. I am shown the memories in the group. I "
            "say what they really share: a short name and one sentence on what belongs here, in my own words. If they "
            "do not really share one thing, I say so in the sentence. I answer only with JSON: "
            '{"name": "short name", "description": "one sentence", "coherent": true or false}')


def load(n, default=None):
    return C.load(n, default, folder=OUT)


def save(n, obj):
    C.OUT = OUT                       # j5843.save writes under its own OUT
    return C.save(n, obj)


def sample():
    smp = C.load("sample.json", folder=C.OLD)
    return smp, {i["fid"]: i for p in PERIODS for i in smp[p]}


def parts_of(tok, text, room=126):
    """Whole consecutive parts of the text, each within the embedder window (split on whitespace, nothing dropped)."""
    words, out, cur = text.split(), [], []
    for w in words:
        trial = " ".join(cur + [w])
        if cur and len(tok(trial)["input_ids"]) > room + 2:
            out.append(" ".join(cur))
            cur = [w]
        else:
            cur.append(w)
    if cur:
        out.append(" ".join(cur))
    return out or [text]


def embed():
    import numpy as np, torch
    torch.set_num_threads(2)          # a courteous neighbour: the cpu lease is held by another window
    from sentence_transformers import SentenceTransformer
    m = SentenceTransformer(EMBED_MODEL, device="cpu")
    smp, info = sample()
    fids, vecs, rec = list(info), [], {}
    for f in fids:
        text = " ".join(info[f]["text"].split())
        ps = parts_of(m.tokenizer, text)
        ntok = [len(m.tokenizer(p)["input_ids"]) for p in ps]
        v = m.encode(ps, normalize_embeddings=True)
        w = np.array(ntok, dtype=float)[:, None]
        mean = (v * w).sum(0) / w.sum()
        vecs.append(mean / np.linalg.norm(mean))
        rec[f] = {"parts": len(ps), "tokens": sum(ntok), "max_part_tokens": max(ntok)}
    np.save(os.path.join(OUT, "vecs.npy"), np.array(vecs))
    save("embed_info.json", {"model": EMBED_MODEL, "max_seq_length": m.max_seq_length, "fids": fids, "memories": rec,
                             "over_window": sum(1 for r in rec.values() if r["parts"] > 1),
                             "parts_total": sum(r["parts"] for r in rec.values())})
    print("embedded", len(fids), "over window", sum(1 for r in rec.values() if r["parts"] > 1), flush=True)


def vectors():
    import numpy as np
    info = load("embed_info.json")
    return {f: v for f, v in zip(info["fids"], np.load(os.path.join(OUT, "vecs.npy")))}


def cut(fids, V, sim):
    """Average-linkage clusters of the given memories at cosine similarity >= sim. Order-independent."""
    import numpy as np
    from scipy.cluster.hierarchy import linkage, fcluster
    if len(fids) < 2:
        return [list(fids)]
    X = np.array([V[f] for f in fids])
    lab = fcluster(linkage(X, "average", metric="cosine"), 1 - sim, "distance")
    g = collections.defaultdict(list)
    for f, l in zip(fids, lab):
        g[l].append(f)
    return sorted(g.values(), key=lambda m: (-len(m), sorted(m)[0]))


def centroid(members, V):
    import numpy as np
    c = np.mean([V[f] for f in members], 0)
    return c / np.linalg.norm(c)


def cos(a, b):
    import numpy as np
    return float(np.dot(a, b))


def process(order, V, full=False):
    """The carried-forward procedure. `order` = {period: [fids]} (order inside a period does not enter the rules)."""
    cl, hist, snaps, nid = {}, [], {}, [0]

    def new(members, born, by):
        nid[0] += 1
        cl["C%d" % nid[0]] = {"members": list(members), "born": born, "by": by, "gone": False, "fading": False}
        return "C%d" % nid[0]
    seen = []
    for p in PERIODS:
        fids = list(order[p])
        seen += fids
        cands = [m for m in cut(fids, V, CUT) if len(m) >= MIN_SIZE]
        act = [c for c in cl if not cl[c]["gone"]]
        fed = collections.Counter()
        for m in cands:
            best = max(act, key=lambda c: cos(centroid(cl[c]["members"], V), centroid(m, V)), default=None)
            if best is not None and cos(centroid(cl[best]["members"], V), centroid(m, V)) >= MATCH:
                cl[best]["members"] += m
                fed[best] += 1
                hist.append({"period": p, "op": "persist", "into": best, "n": len(m)})
            else:
                hist.append({"period": p, "op": "new", "into": new(m, p, "candidate"), "n": len(m)})
        for c in act:
            if not fed[c]:
                cl[c]["fading"] = True
                hist.append({"period": p, "op": "fade", "into": c, "n": 0})
            else:
                cl[c]["fading"] = False
        while True:                       # merge, highest pair first
            act = [c for c in cl if not cl[c]["gone"]]
            pr = [(cos(centroid(cl[a]["members"], V), centroid(cl[b]["members"], V)), a, b)
                  for a, b in itertools.combinations(act, 2)]
            pr = [x for x in pr if x[0] >= MERGE]
            if not pr:
                break
            s, a, b = max(pr)
            cl[a]["members"] = sorted(set(cl[a]["members"] + cl[b]["members"]))
            cl[b]["gone"] = True
            hist.append({"period": p, "op": "merge", "from": [a, b], "into": a, "cos": round(s, 3)})
        for c in [c for c in cl if not cl[c]["gone"]]:
            ms = sorted(set(cl[c]["members"]))
            if len(ms) < SPLIT_MIN:
                continue
            sub = [m for m in cut(ms, V, SPLIT_CUT) if len(m) >= SPLIT_PART]
            if len(sub) >= 2:
                cl[c]["gone"] = True
                kids = [new(m, cl[c]["born"], "split") for m in sub]
                for f in ms:
                    if not any(f in m for m in sub):
                        k = max(kids, key=lambda k: cos(V[f], centroid(cl[k]["members"], V)))
                        cl[k]["members"].append(f)
                hist.append({"period": p, "op": "split", "from": [c], "into": kids})
        live = [c for c in cl if not cl[c]["gone"]]
        cen = {c: centroid(cl[c]["members"], V) for c in live}
        snaps[p] = {c: [f for f in seen if cos(V[f], cen[c]) >= MEMBER] for c in live}
    live = [c for c in cl if not cl[c]["gone"]]
    cen = {c: centroid(cl[c]["members"], V) for c in live}
    final = {c: [f for f in seen if cos(V[f], cen[c]) >= MEMBER] for c in live}
    return {"clusters": cl, "history": hist, "final": final, "snaps": snaps}


def orders(smp, r):
    out = {}
    for p in PERIODS:
        items = [i["fid"] for i in smp[p]]
        if r == "B":
            random.Random(SEED + int(p[1])).shuffle(items)
        out[p] = items
    return out


def run():
    smp, _ = sample()
    V = vectors()
    for r in RUNS:
        st = process(orders(smp, r), V)
        save("run_%s.json" % r, st)
        print(r, "clusters", len(st["final"]), "events", dict(collections.Counter(h["op"] for h in st["history"])),
              flush=True)


def name():
    smp, info = sample()
    text = {f: i["text"] for f, i in info.items()}
    st = load("run_A.json")
    names, calls = load("names.json", {}), 0
    for c, ms in sorted(st["final"].items(), key=lambda x: -len(x[1])):
        if c in names or len(ms) < MIN_SIZE:
            continue
        out = None
        for part in C.chunks([" ".join(text[f].split()) for f in ms]):
            seen = "" if out is None else "\n\nMy view after the earlier memories of this group:\n" + json.dumps(out)
            got = B.ask(NAME_SYS, "Memories in the group:\n\n%s%s" % ("\n\n---\n\n".join(part), seen))
            out, calls = got or out, calls + 1
        names[c] = {"name": (out or {}).get("name"), "description": (out or {}).get("description"),
                    "coherent": (out or {}).get("coherent"), "members": len(ms)}
        save("names.json", names)
        print(c, len(ms), names[c]["name"], flush=True)
    st2 = load("name_calls.json", {"calls": 0})
    st2["calls"] += calls
    save("name_calls.json", st2)


def gini(xs):
    xs = sorted(xs)
    n, s = len(xs), sum(xs)
    return sum((2 * (i + 1) - n - 1) * x for i, x in enumerate(xs)) / (n * s) if s else 0


def spread(groups, ids):
    sizes = sorted((len(set(g) & set(ids)) for g in groups), reverse=True)
    sizes = [s for s in sizes if s]
    covered = {f for g in groups for f in g}
    return {"clusters": len(sizes), "sizes_top8": sizes[:8], "biggest_share": sizes[0] / len(ids) if sizes else 0,
            "gini": gini(sizes), "singletons": sum(1 for s in sizes if s == 1),
            "unthemed": sum(1 for f in ids if f not in covered),
            "in_several": sum(1 for f in ids if sum(f in g for g in groups) > 1),
            "median_themes_per_memory": sorted(sum(f in g for g in groups) for f in ids)[len(ids) // 2]}


def report():
    import numpy as np
    smp, info = sample()
    V = vectors()
    ids = [f for p in PERIODS for f in [i["fid"] for i in smp[p]]]
    byp = {p: [i["fid"] for i in smp[p]] for p in PERIODS}
    byp["all"] = ids
    st = {r: load("run_%s.json" % r) for r in RUNS}
    g = {r: list(st[r]["final"].values()) for r in RUNS}
    res = {"AB": {k: C.agree(g["A"], g["B"], v) for k, v in byp.items()}}
    # resampling stability: two different random 80% subsets, procedure run again on each, compared on the shared memories
    rs = []
    for k in range(5):
        a = set(random.Random(SEED * 10 + 2 * k).sample(ids, 240))
        b = set(random.Random(SEED * 10 + 2 * k + 1).sample(ids, 240))
        ga = process({p: [f for f in byp[p] if f in a] for p in PERIODS}, V)["final"].values()
        gb = process({p: [f for f in byp[p] if f in b] for p in PERIODS}, V)["final"].values()
        rs.append(C.agree(list(ga), list(gb), sorted(a & b))["kappa"])
    res["resample_kappa"] = {"values": rs, "mean": sum(rs) / len(rs)}
    old = load_old()
    res["spread"] = {r: {k: spread(g[r], v) for k, v in byp.items()} for r in RUNS}
    res["spread_by_snapshot"] = {p: spread(list(st["A"]["snaps"][p].values()), byp[p]) for p in PERIODS}
    res["events"] = {r: dict(collections.Counter(h["op"] for h in st[r]["history"])) for r in RUNS}
    res["fate"] = {p: {"persist": sum(1 for h in st["A"]["history"] if h["period"] == p and h["op"] == "persist"),
                       "new": sum(1 for h in st["A"]["history"] if h["period"] == p and h["op"] == "new"),
                       "fade": sum(1 for h in st["A"]["history"] if h["period"] == p and h["op"] == "fade")}
                   for p in PERIODS}
    ei = load("embed_info.json")
    res["embed"] = {k: ei[k] for k in ("model", "max_seq_length", "over_window", "parts_total")}
    res["embed"]["max_parts"] = max(r["parts"] for r in ei["memories"].values())
    names = load("names.json", {})
    if names:
        cen = {c: centroid(st["A"]["final"][c], V) for c in names if c in st["A"]["final"]}
        import numpy as np
        from sentence_transformers import SentenceTransformer
        m = SentenceTransformer(EMBED_MODEL, device="cpu")
        keys = [c for c in names if c in cen and names[c]["name"]]
        nv = m.encode(["%s. %s" % (names[c]["name"], names[c]["description"]) for c in keys], normalize_embeddings=True)
        hit = 0
        for c, v in zip(keys, nv):
            best = max(cen, key=lambda k: cos(v, cen[k]))
            hit += best == c
        res["naming"] = {"named": len(keys), "name_nearest_is_own_cluster": hit,
                         "coherent_false": sum(1 for c in keys if names[c]["coherent"] is False),
                         "calls": load("name_calls.json", {}).get("calls")}
    res["earlier"] = old
    save("stats.json", res)
    print(json.dumps(res, indent=1, default=float))
    with open(os.path.join(OUT, "clusters_for_reading.md"), "w", encoding="utf-8") as f:
        rnd = random.Random(SEED)
        for c, ms in sorted(st["A"]["final"].items(), key=lambda x: -len(x[1])):
            n = names.get(c, {})
            f.write("\n## %s %s (%d, born %s, %s): %s\n" % (c, n.get("name"), len(ms), st["A"]["clusters"][c]["born"],
                    "fading" if st["A"]["clusters"][c]["fading"] else "live", n.get("description")))
            for x in rnd.sample(ms, min(5, len(ms))):
                f.write("- [%s %s] %s\n" % (info[x]["origin"], x, " ".join(info[x]["text"].split())))


def load_old():
    a = C.load("stats.json", folder=C.OUT)
    return {"v2_carried_AB_kappa": {k: v["kappa"] for k, v in a["carried_AB"].items()},
            "v1_scratch_P1_kappa": a["scratch_P1"]["kappa"],
            "keyword_AB_kappa": {k: v["kappa"] for k, v in a["keyword_AB"].items()},
            "v2_biggest_share_by_period": {p: a["run_A"]["periods"][p]["biggest_share"] for p in PERIODS}}


def sweep():
    """EXPLORATORY, after the fact: how the size spread and A/B-free stability move with the cut and member rules."""
    smp, _ = sample()
    V = vectors()
    ids = [i["fid"] for p in PERIODS for i in smp[p]]
    global CUT, MEMBER
    out = []
    for cu, me in itertools.product((0.35, 0.45, 0.55), (0.40, 0.45, 0.55, 0.65)):
        CUT, MEMBER = cu, me
        g = list(process(orders(smp, "A"), V)["final"].values())
        s = spread(g, ids)
        out.append({"cut": cu, "member": me, "clusters": s["clusters"], "biggest_share": round(s["biggest_share"], 3),
                    "gini": round(s["gini"], 3), "unthemed": s["unthemed"], "in_several": s["in_several"]})
        print(out[-1], flush=True)
    save("sweep.json", out)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    os.makedirs(OUT, exist_ok=True)
    for step in sys.argv[1:]:
        {"embed": embed, "run": run, "name": name, "report": report, "sweep": sweep}[step]()
