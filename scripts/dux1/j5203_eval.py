"""J-5203 final: prefix-join rule (chosen on the non-sample moments), reported on the frozen sample, the rest, and all.
Rule (all constants chosen on the rest): moment eligible if len(norm)>=20 (FLOOR). Candidate fragments = ANY fragment, ANY time, any origin whose normalised
text equals the moment text, or starts with it when the raw thought has exactly 220 chars (the cut length). matched = exactly one candidate AND that fragment
is the sole candidate of one moment AND |dt|<=120 s (TIME_AGREE). Time is a check, never a tie-breaker (D-1123)."""
import json, sys
from j5203_common import *
FLOOR, TIME_AGREE = 20, 120.0
D = load(); S = D["sample"]; N = len(D["mn"]); ALL = set(range(N)); REST = ALL - S
idxf = collections.defaultdict(list)
for f, t in enumerate(D["fn"]):
    if len(t) >= FLOOR: idxf[t[:FLOOR]].append(f)
cand = {}
for i, m in enumerate(D["mn"]):
    if len(m) < FLOOR: continue
    cut = len(D["mth"][i]) == CUT
    cand[i] = [f for f in idxf.get(m[:FLOOR], ()) if D["fn"][f] == m or (cut and D["fn"][f].startswith(m))]
claim = collections.Counter(f for v in cand.values() for f in v)
R = {}
for i in range(N):
    if len(D["mn"][i]) < FLOOR: R[i] = ("below_floor", None); continue
    v = cand[i]
    if not v: R[i] = ("no_match", None)
    elif len(v) > 1: R[i] = ("ambig_forward", v)
    elif claim[v[0]] > 1: R[i] = ("ambig_reverse", v)
    else:
        dt = abs(D["fts"][v[0]] - D["mts"][i]); R[i] = ("matched" if dt <= TIME_AGREE else "time_conflict", v[0])
T = own_truth(D, ALL)
# own key pointing the other way: fragment -> its moment, for conflict check
def cos(a, b): return float(np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b) + 1e-12))
rng = np.random.default_rng(5203)
inner = [f for f in range(len(D["fid"])) if D["fori"][f] == "inner_thought" and D["femb"][f].size]
def report(sub, name):
    out = {"subset": name, "moments": len(sub)}
    cc = collections.Counter(R[i][0] for i in sub); out["classes"] = dict(cc)
    out["pct"] = {k: round(100 * v / len(sub), 2) for k, v in cc.items()}
    M = [i for i in sub if R[i][0] == "matched"]
    eq = [i for i in M if D["mn"][i] == D["fn"][R[i][1]]]; pf = [i for i in M if i not in set(eq)]
    out["matched_equal_text"] = len(eq); out["matched_true_prefix"] = len(pf)
    bit = lambda i: D["memb"][i].shape == D["femb"][R[i][1]].shape and np.array_equal(D["memb"][i], D["femb"][R[i][1]])
    out["emb_bit_identical"] = {"equal_text": [sum(bit(i) for i in eq), len(eq)], "true_prefix": [sum(bit(i) for i in pf), len(pf)]}
    cs = [cos(D["memb"][i], D["femb"][R[i][1]]) for i in pf if D["memb"][i].size and D["femb"][R[i][1]].size]
    out["cosine_true_prefix"] = {"n": len(cs), "min": round(min(cs), 4), "p1": round(float(np.quantile(cs, .01)), 4), "median": round(float(np.median(cs)), 4)} if cs else None
    mi = rng.choice(M, min(2000, len(M)), replace=False); rf = rng.choice(inner, len(mi))
    rc = [cos(D["memb"][i], D["femb"][f]) for i, f in zip(mi, rf)]
    out["cosine_random_pairs"] = {"n": len(rc), "p99": round(float(np.quantile(rc, .99)), 4), "max": round(max(rc), 4)}
    out["cosine_true_prefix_below_random_p99"] = sum(1 for c in cs if c <= out["cosine_random_pairs"]["p99"])
    dts = [abs(D["fts"][R[i][1]] - D["mts"][i]) for i in M]
    out["dt_matched"] = {"median": round(float(np.median(dts)), 2), "p95": round(float(np.quantile(dts, .95)), 2), "max": round(max(dts), 2)}
    tc = [abs(D["fts"][R[i][1]] - D["mts"][i]) for i in sub if R[i][0] == "time_conflict"]
    out["time_conflict_dt_min"] = round(min(tc), 1) if tc else None
    # own key check
    ag = dis = nokey = 0; dis_ex = []
    for i in M:
        if i in T:
            if R[i][1] in T[i]: ag += 1
            else: dis += 1; dis_ex.append((i, D["fid"][R[i][1]], sorted(D["fid"][f] for f in T[i])))
        else: nokey += 1
    out["own_key"] = {"matched_with_key_agree": ag, "matched_with_key_DISAGREE": dis, "matched_without_key": nokey}
    keyed = [i for i in sub if i in T]
    out["own_key_recall"] = {"keyed_moments": len(keyed), "rule_matched_to_key_frag": ag,
        "keyed_but_class": dict(collections.Counter(R[i][0] for i in keyed if not (R[i][0] == "matched" and R[i][1] in T[i])))}
    out["origins_of_matched_fragments"] = dict(collections.Counter(D["fori"][R[i][1]] for i in M))
    # what time-only folding would add among ambiguous (NOT allowed, D-1123): ambig_forward with exactly one candidate within TIME_AGREE
    af = [i for i in sub if R[i][0] == "ambig_forward"]
    out["ambig_forward_resolvable_by_time_only(not used)"] = sum(1 for i in af if sum(1 for f in R[i][1] if abs(D["fts"][f] - D["mts"][i]) <= TIME_AGREE) == 1)
    ex = {}
    for k in ("ambig_forward", "ambig_reverse", "time_conflict", "no_match"):
        ids = [i for i in sub if R[i][0] == k][:3]
        ex[k] = [{"moment_idx": i, "moment_ts": D["mts"][i], "cand_frag_ids": ([D["fid"][f] for f in (R[i][1] if isinstance(R[i][1], list) else [R[i][1]])][:4] if R[i][1] else [])} for i in ids]
    ex["own_key_disagree"] = [{"moment_idx": a, "rule_frag": b, "key_frags": c} for a, b, c in dis_ex[:3]]
    out["examples_ids_only"] = ex
    return out
res = {"floor": FLOOR, "time_agree_s": TIME_AGREE, "cut": CUT, "sample": report(sorted(S), "held-out sample"), "rest": report(sorted(REST), "rest (fit set)"), "all": report(sorted(ALL), "all moments")}
json.dump(res, open("docs/lab/J-5203_data/join_results.json", "w"), indent=1)
for k in ("sample", "rest", "all"): print(json.dumps(res[k])[:3500]); print()
