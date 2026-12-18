"""J-5211 step 3: leakage check of every (family, relation) stratum BEFORE any method runs. Thresholds are fixed in docs/lab/J-5211_data/PREREG.md.
Read-only: DB copy, converted-edges pickle, candidate questions, data/co_recall_ledger.jsonl (via carriers.read_ledger), data/dream_log not needed.
Usage: python j5211_leak.py DB_COPY EDGES_PKL CAND_PKL QUESTIONS_JSON OUT_JSON"""
import collections, json, os, random, sys
sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import j5211_common as K
import carriers as CAR

DB, EDGES, CAND, QF, OUT = sys.argv[1:6]
random.seed(5211)
Q = json.load(open(QF, encoding="utf-8"))["questions"]
F, E = K.load_frags(DB)
REL = K.Rel(EDGES, CAND)
SEL = ("L", "CH", "EN", "DF", "MO", "SV")
by_origin = collections.defaultdict(list)
for fid, r in F.items():
    by_origin[r["origin"]].append(fid)
conn = K.ro(DB)
def vec(ids):
    out = {}
    ids = list(ids)
    for i in range(0, len(ids), 500):
        part = [x[5:] for x in ids[i:i + 500]]
        for fid, b in conn.execute("SELECT fragment_id,embedding FROM memory_fragments WHERE fragment_id IN (%s)" % ",".join("?" * len(part)), part):
            v = np.frombuffer(b, dtype=np.float32).astype(np.float64); n = np.linalg.norm(v)
            out["frag:" + fid] = v / n if n > 0 else v
    return out

res = {"strata": {}}
for fam in sorted({q["family"] for q in Q}):
    for R in SEL:
        qs = [q for q in Q if q["family"] == fam and R in q["selected_for"]]
        if not qs:
            continue
        rT = []; rN = []; rT_by = collections.defaultdict(list); coc = {k: [] for k in ("SV", "SVns", "SVnd", "SVnsnd")}
        cos_rel = []; cos_tr = []; cos_null = []; reach_sizes = []
        need = set()
        plan = []
        for q in qs:
            qi = q["query_id"]; tr = set(q["truth"])
            reach = REL.reach(R, qi); reach_sizes.append(len(reach))
            S = by_origin[q["truth_origin"]]
            nS = len(S) - 1 - len(tr)
            rn_hits = sum(1 for x in reach if F[x]["origin"] == q["truth_origin"] and x not in tr)
            rN.append(rn_hits / nS if nS > 0 else 0.0)
            rT.append(len(tr & reach) / len(tr))
            if R == "L":
                for lt in ("Ld", "Lr", "Lu"):
                    rT_by[lt].append(len(tr & REL.reach(lt, qi, hops=2)) / len(tr))
                    rT_by[lt + "_direct"].append(len(tr & REL.reach(lt, qi, hops=1)) / len(tr))
            if R == "SV":
                for k in coc:
                    coc[k].append(len(tr & REL.reach(k, qi)) / len(tr))
            samp_rel = random.sample(sorted(reach), min(len(reach), 40)) if reach else []
            samp_null = random.sample(S, 40)
            samp_tr = sorted(tr)[:25]
            plan.append((qi, samp_rel, samp_tr, samp_null)); need |= {qi} | set(samp_rel) | set(samp_tr) | set(samp_null)
        V = vec(need)
        for qi, a, b, c_ in plan:
            if qi not in V: continue
            if a: cos_rel.append(float(np.mean([V[x] @ V[qi] for x in a if x in V])))
            cos_tr.append(float(np.mean([V[x] @ V[qi] for x in b if x in V])))
            cos_null.append(float(np.mean([V[x] @ V[qi] for x in c_ if x in V])))
        m = lambda L: round(float(np.mean(L)), 4) if L else None
        cell = {"n_questions": len(qs), "rT_truth_share_reached_2hop": m(rT), "rN_same_origin_random_share": m(rN), "mean_reach_size": m(reach_sizes),
                "questions_with_any_truth_reached": sum(1 for x in rT if x > 0),
                "mean_cos_query_to_relation_neighbours": m(cos_rel), "mean_cos_query_to_truth": m(cos_tr), "mean_cos_query_to_same_origin_random": m(cos_null)}
        if rT_by: cell["link_types_truth_share"] = {k: m(v) for k, v in rT_by.items()}
        if R == "SV": cell["coservice_truth_share"] = {k: m(v) for k, v in coc.items()}
        # verdict by the pre-registered rule
        rt = cell["rT_truth_share_reached_2hop"]; rn = cell["rN_same_origin_random_share"] or 0.0
        verdict = "PASS"; why = []
        emb_flag = (cell["mean_cos_query_to_relation_neighbours"] is not None and cell["mean_cos_query_to_same_origin_random"] is not None and
                    cell["mean_cos_query_to_relation_neighbours"] - cell["mean_cos_query_to_same_origin_random"] >= 0.15 and
                    cell["mean_cos_query_to_truth"] - cell["mean_cos_query_to_same_origin_random"] >= 0.15)
        if rt >= 0.30: verdict = "FAIL"; why.append("rT>=0.30")
        if R == "SV":
            a_, d_ = cell["coservice_truth_share"]["SV"], cell["coservice_truth_share"]["SVnd"]
            if a_ >= 0.10 and d_ < 0.5 * a_: verdict = "FAIL"; why.append("SV: no-dream co-service < half of all-rows")
        if verdict != "FAIL":
            if rt >= 0.10: verdict = "FLAG"; why.append("0.10<=rT<0.30")
            if rt >= 0.05 and rt >= 5 * rn: verdict = "FLAG"; why.append("rT>=5xrN")
            if emb_flag: verdict = "FLAG"; why.append("embedding-selected relation and embedding-correlated truth")
        if len(qs) < 5: why.append("n<5: not testable"); cell["testable"] = False
        else: cell["testable"] = verdict != "FAIL"
        cell["verdict"] = verdict; cell["why"] = why; cell["embedding_flag"] = bool(emb_flag)
        res["strata"]["%s|%s" % (fam, R)] = cell
        print(fam, R, "n", len(qs), "rT", rt, "rN", round(rn, 4), "reach", cell["mean_reach_size"], verdict, why, flush=True)

# ledger: share of source=dream rows whose id set equals one dream's DREAMT_FROM member set
dream_sets = collections.defaultdict(set)
for t, sk, s, dk, d in E:
    if t == "dreamt_from" and dk == "fragment":
        dream_sets[s].add(d)
sets = {frozenset(v) for v in dream_sets.values() if len(v) >= 2}
rows, blank, bad = CAR.read_ledger()
cnt = collections.Counter(); eq = collections.Counter()
for n, row in rows:
    src = row.get("source"); cnt[src] += 1
    ids = frozenset(x for x in row.get("ids", []) if isinstance(x, str))
    if ids in sets: eq[src] += 1
res["ledger_rows_equal_to_one_dream_member_set"] = {"by_source_all": dict(cnt.most_common(8)), "equal_set": dict(eq)}
json.dump(res, open(OUT, "w"), indent=1)
print("ledger dream rows equal to a dream set:", eq.get("dream"), "of", cnt.get("dream"))
