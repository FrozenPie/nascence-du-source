"""J-5193 step 3: answer-leakage check J-5183 skipped. With a family's answer edges held out, which other edge types still connect query to answer,
and how much of the D_hold gain survives when those are removed too. Uses the J-5182 pools and the frozen GPT labels. Read-only, no core import."""
import collections, hashlib, json, os, random, re, sys
sys.path.insert(0, os.path.dirname(__file__))
from j5178_common import Corpus
from j5193_common import Graph, Routes, FAM_DROP
D = "docs/lab/J-5178_followup"; OUT = "docs/lab/J-5193_data"; VOL = "docs/lab/dux1_phase0/volumes"
raw = open(D + "/labels_frozen.json", "rb").read()
assert hashlib.sha256(raw).hexdigest() == open(D + "/labels_frozen.json.sha256").read().split()[0], "labels changed"
LAB = json.loads(raw)["labels"]; PROV = json.load(open(D + "/hidden_provenance.json"))["questions"]
c = Corpus(VOL); E = c.edges; R = Routes(c)
# ---- stored-relation rules, copied from j5183_eval.py
dream_of = collections.defaultdict(set); part_of = collections.defaultdict(set); obj_of = collections.defaultdict(set); hyp_obj = {}
person = collections.defaultdict(set); sup = collections.defaultdict(set); supports = set()
for s, d, t, b in E:
    if t == "DREAMT_FROM": dream_of[d].add(s)
    elif t == "PART_OF": part_of[s].add(d)
    elif t == "OBSERVATION_OF": obj_of[s].add(d)
    elif t == "HYPOTHESIS_ABOUT": hyp_obj[s] = d
    elif t in ("CORRESPONDENCE_WITH", "WROTE_TO", "RECEIVED_FROM"): person[s].add(d)
    elif t == "SUPERSEDES": sup[s].add(d); sup[d].add(s)
    elif t == "SUPPORTS": supports.add((s, d))
kind = lambda o: re.sub(r"(_[0-9a-f]{6}|_\d+)$", "", o)
def comp(x):
    seen = {x}; st = [x]
    while st:
        for y in sup[st.pop()]:
            if y not in seen: seen.add(y); st.append(y)
    return seen
def stored(f, q, x):
    if f == "H": return (x, q) in supports
    if f == "DR": return bool(dream_of[q] & dream_of[x])
    if f == "DP": return bool(part_of[q] & part_of[x])
    if f == "OB": return bool(obj_of[q] & obj_of[x])
    if f == "HO": return hyp_obj.get(q) in obj_of[x]
    if f == "CT": return bool(person[q] & person[x])
    if f == "OK": return any(kind(a) == kind(b2) and a != b2 for a in obj_of[q] for b2 in obj_of[x])
    if f == "SU": return x in comp(q)
    return False
FAMS = ["H", "HO", "OB", "OK", "CT", "SU", "DR", "DP"]
QS = [pq for pq in PROV if pq["family"] in FAMS]
def ct_of(pq): return c.typ[pq["candidates"][0]["id"]]
def edge_type_set(g, a, b): return g.typ.get((min(a, b), max(a, b)), set())
GR = {}
def graph_for(key, drop_types, fam):
    k = (key, fam)
    if k not in GR:
        base = FAM_DROP[fam]
        GR[k] = Graph(E, lambda s, d, t, b: base(s, d, t, b) or t in drop_types)
    return GR[k]
def positives_paths(fam, g):
    """for every stored-positive and stored-negative candidate: connected within cost 6 in g, and the edge types on the shortest path"""
    pos = {"n": 0, "conn": 0, "types": collections.Counter(), "cost": collections.Counter()}; neg = {"n": 0, "conn": 0}
    ex = []
    for pq in [x for x in QS if x["family"] == fam]:
        q = pq["query_id"]; ct = ct_of(pq)
        dif, br, dp = R.graph(g, q, ct)
        for cand in pq["candidates"]:
            x = cand["id"]; st = stored(fam, q, x)
            tgt = pos if st else neg; tgt["n"] += 1
            p = R.path(g, x, dp)
            if p is not None:
                tgt["conn"] += 1
                if st:
                    pos["cost"][p["cost"]] += 1
                    for t in {y for x in p["types"] for y in x.split("/")}: pos["types"][t] += 1
                    if len(ex) < 3: ex.append({"q": q, "a": x, "path_types": p["types"]})
    return pos, neg, ex
def frac_topk(scores, rel, k):
    order = sorted(set(scores), reverse=True); left = k; hits = 0.0
    for s in order:
        idx = [i for i, v in enumerate(scores) if v == s]
        take = min(left, len(idx)); hits += sum(rel[i] for i in idx) * take / len(idx); left -= take
        if left <= 0: break
    return hits
def fuse(parts):
    sc = collections.defaultdict(float)
    for p in parts:
        if not p: continue
        hi, lo = max(s for _, s in p), min(s for _, s in p)
        for i, s in p: sc[i] += (s - lo) / (hi - lo) if hi > lo else 1.0
    return dict(sc)
def p3(fam, g, mode):
    """per-question P@3 (yes/no labels only, as J-5183 variant a). mode: D, G (graph only), T, R (random)"""
    out = []
    for pq in [x for x in QS if x["family"] == fam]:
        q = pq["query_id"]; ct = ct_of(pq); T = R.time(q, ct); dif, br, _ = R.graph(g, q, ct)
        S = {"D": fuse([T, dif, br]), "G": fuse([dif, br]), "T": dict(T), "R": {}}[mode]
        cs = [(x["id"], LAB[pq["q"]].get(x["c"])) for x in pq["candidates"]]; cs = [(i, l) for i, l in cs if l in ("yes", "no")]
        if not cs: continue
        rel = [1 if l == "yes" else 0 for _, l in cs]; sc = [S.get(i, 0.0) for i, _ in cs]; k = min(3, len(cs))
        out.append((pq["q"], frac_topk(sc, rel, k) / k, sum(rel)))
    return out
rng = random.Random(51931)
def boot(f, B=2000):
    ms = sorted(f([rng.randrange(n) for _ in range(n)]) for n in [NQ] for _ in range(B))
    return [round(ms[int(.025 * B)], 3), round(ms[int(.975 * B)], 3)]
res = {}
for fam in FAMS:
    base = {}; drop = set(); steps = []
    for it in range(8):
        g = graph_for("it%d_%s" % (it, ",".join(sorted(drop))), set(drop), fam)
        pos, neg, ex = positives_paths(fam, g)
        steps.append({"extra_types_dropped": sorted(drop), "pos_n": pos["n"], "pos_connected": pos["conn"], "neg_n": neg["n"], "neg_connected": neg["conn"],
                      "pos_path_types": dict(pos["types"]), "pos_cost": {str(k): v for k, v in pos["cost"].items()}, "examples": ex})
        new = {t for t in pos["types"]} - drop
        if not new or pos["conn"] == 0: break
        drop |= new
    strict = set(drop)
    g_hold = graph_for("hold", set(), fam); g_strict = graph_for("strict_" + ",".join(sorted(strict)), strict, fam)
    r = {"steps": steps, "strict_extra_types": sorted(strict)}
    for name, g, mode in (("D_hold", g_hold, "D"), ("D_strict", g_strict, "D"), ("G_hold", g_hold, "G"), ("G_strict", g_strict, "G"), ("T", g_hold, "T"), ("random", g_hold, "R")):
        v = p3(fam, g, mode); r[name] = {"n_q": len(v), "p3": round(sum(x[1] for x in v) / len(v), 3) if v else None, "per_q": {a: round(b, 3) for a, b, _ in v}}
    if r["D_hold"]["n_q"]:
        qs = sorted(r["D_hold"]["per_q"]); NQ = len(qs); dh = [r["D_hold"]["per_q"][q] for q in qs]; ds = [r["D_strict"]["per_q"][q] for q in qs]; rr = [r["random"]["per_q"][q] for q in qs]; tt = [r["T"]["per_q"][q] for q in qs]
        gain_h = sum(dh) / NQ - sum(rr) / NQ; gain_s = sum(ds) / NQ - sum(rr) / NQ; gain_t = sum(tt) / NQ - sum(rr) / NQ
        r["gain_over_random"] = {"D_hold": round(gain_h, 3), "D_strict": round(gain_s, 3), "T": round(gain_t, 3), "survive_fraction_strict_vs_hold": round(gain_s / gain_h, 3) if abs(gain_h) > 1e-9 else None,
                                 "T_fraction_of_hold": round(gain_t / gain_h, 3) if abs(gain_h) > 1e-9 else None}
        def ratio(ix):
            h = sum(dh[i] - rr[i] for i in ix); s_ = sum(ds[i] - rr[i] for i in ix); return s_ / h if abs(h) > 1e-9 else 0.0
        if NQ >= 5: r["survive_ci95"] = boot(ratio)
    res[fam] = r
json.dump(res, open(OUT + "/leak.json", "w"), indent=1)
for fam, r in res.items():
    s0, sl = r["steps"][0], r["steps"][-1]
    print(fam, "hold: pos conn %d/%d neg conn %d/%d types %s" % (s0["pos_connected"], s0["pos_n"], s0["neg_connected"], s0["neg_n"], s0["pos_path_types"]),
          "| strict drops", r["strict_extra_types"], "pos conn %d/%d" % (sl["pos_connected"], sl["pos_n"]),
          "| P@3 hold %s strict %s T %s rand %s" % (r["D_hold"]["p3"], r["D_strict"]["p3"], r["T"]["p3"], r["random"]["p3"]), r.get("gain_over_random"), r.get("survive_ci95"))
