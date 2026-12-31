"""J-5203 extra checks: fragment-side own key conflicts, ambig_reverse structure, keyed vs unkeyed representativeness. Re-derives the rule from j5203_eval constants."""
import json
exec(open("scripts/dux1/j5203_eval.py").read().split("T = own_truth")[0])
T = own_truth(D, ALL)
out = {}
# 1. fragment-side own key: matched (i,f) where f has own key pointing to another moment
conf = 0; keyed_f = 0; ex = []
for i, (c, f) in R.items():
    if c != "matched": continue
    own = D["fown"][f]
    if own is None: continue
    idx = D["by_ts"].get(round(own, 3))
    if not idx: continue
    keyed_f += 1
    if i not in idx: conf += 1; ex.append((i, D["fid"][f]))
out["fragment_side_key"] = {"matched_whose_fragment_has_key_to_a_moment": keyed_f, "pointing_to_a_different_moment": conf, "ex": ex[:3]}
# 2. ambig_reverse: group moments by claimed fragment
byf = collections.defaultdict(list)
for i, (c, v) in R.items():
    if c == "ambig_reverse": byf[v[0]].append(i)
same = sum(1 for g in byf.values() if len({D["mn"][i] for i in g}) == 1); gaps = []
for g in byf.values():
    ts = sorted(D["mts"][i] for i in g); gaps += [b - a for a, b in zip(ts, ts[1:])]
out["ambig_reverse"] = {"fragments": len(byf), "moments": sum(len(g) for g in byf.values()), "groups_with_identical_moment_text": same, "groups_size": dict(collections.Counter(len(g) for g in byf.values())), "gap_s_median": round(float(np.median(gaps)), 1), "gap_s_max": round(max(gaps), 1)}
# 3. keyed vs unkeyed by era (ts decile of moments) among matched
ts = np.array(D["mts"]); q = np.quantile(ts, np.linspace(0, 1, 6))
for name, cond in (("keyed", lambda i: i in T), ("unkeyed", lambda i: i not in T)):
    h = np.histogram([D["mts"][i] for i in range(N) if R[i][0] == "matched" and cond(i)], bins=q)[0]
    out["era_quintile_counts_matched_" + name] = h.tolist()
# keyed share and match rate by quintile (all moments)
qi = np.digitize(ts, q[1:-1])
out["by_quintile_all"] = [{"q": k, "moments": int((qi == k).sum()), "keyed": int(sum(1 for i in np.where(qi == k)[0] if i in T)), "matched": int(sum(1 for i in np.where(qi == k)[0] if R[i][0] == "matched")), "no_match": int(sum(1 for i in np.where(qi == k)[0] if R[i][0] == "no_match"))} for k in range(5)]
# 4. no_match: is there any fragment with same text at normalised prefix looser? count with fragments in 300s whose text startswith first 20 chars
json.dump(out, open("docs/lab/J-5203_data/extra_checks.json", "w"), indent=1)
print(json.dumps(out))
