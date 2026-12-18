# exploration on the NON-sample moments only
import collections, statistics
from j5203_common import *
D = load(); S = D["sample"]
rest = [i for i in range(len(D["mn"])) if i not in S]
L = collections.Counter(len(D["mn"][i]) for i in rest)
print("rest", len(rest)); print("top lengths", L.most_common(12))
ml = [len(D["mn"][i]) for i in rest]
print("len quantiles", [int(np.quantile(ml, q)) for q in (0, .01, .1, .25, .5, .75, .9, 1)])
print("raw len top", collections.Counter(len(D["mth"][i]) for i in rest).most_common(8))
print("frag origins", collections.Counter(D["fori"]).most_common(8))
# own_moment_ts pairs restricted to rest moments
n=0; ts_dup=0; pref=0; eq=0; notpref=0; ex=[]
for f, own in enumerate(D["fown"]):
    if own is None: continue
    idx = D["by_ts"].get(round(own, 3))
    if not idx: continue
    if len(idx) > 1: ts_dup += 1; continue
    i = idx[0]
    if i in S: continue
    n += 1
    m, fr = D["mn"][i], D["fn"][f]
    if m == fr: eq += 1
    elif m and fr.startswith(m): pref += 1
    else:
        notpref += 1
        if len(ex) < 3: ex.append((i, D["fid"][f], len(m), len(fr), D["fori"][f]))
print("own pairs rest", n, "dup-ts", ts_dup, "equal", eq, "prefix", pref, "other", notpref, ex)
