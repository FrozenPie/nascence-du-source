from j5203_common import *
D = load(); S = D["sample"]
dts = []; cat = collections.Counter(); emb = collections.Counter(); org = collections.Counter(); rl = collections.Counter()
for f, own in enumerate(D["fown"]):
    if own is None: continue
    idx = D["by_ts"].get(round(own, 3))
    if not idx or len(idx) > 1: continue
    i = idx[0]
    if i in S: continue
    m, fr = D["mn"][i], D["fn"][f]
    k = "equal" if m == fr else "prefix"
    dts.append(abs(D["fts"][f] - D["mts"][i]))
    cat[k] += 1; org[(k, D["fori"][f])] += 1
    me, fe = D["memb"][i], D["femb"][f]
    emb[(k, "bit" if (me.shape == fe.shape and np.array_equal(me, fe)) else ("missing" if fe.size == 0 else "diff"))] += 1
    if k == "prefix": rl[len(D["mth"][i])] += 1
print(cat); print(emb); print(org); print("prefix raw len", rl.most_common(5))
print("dt quantiles", [round(float(np.quantile(dts, q)), 2) for q in (.5, .9, .99, .999, 1)])
