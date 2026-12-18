from j5203_common import *
D = load(); S = D["sample"]; rest = set(range(len(D["mn"]))) - S
T = own_truth(D, rest)
c = collections.Counter()
for i, fs in T.items():
    for f in fs:
        raw_t, raw_c = D["mth"][i], D["fct"][f]
        c["raw_prefix" if raw_c.startswith(raw_t) else "raw_not_prefix"] += 1
        c["raw_cut220" if (len(raw_t) == 220 and raw_c[:220] == raw_t) else ("raw_equal" if raw_c == raw_t else "other")] += 1
        c["nfrag_per_moment_%d" % len(fs)] += 1
print(c)
dts = sorted(abs(D["fts"][f] - D["mts"][i]) for i, fs in T.items() for f in fs)
print([ (w, round(sum(1 for d in dts if d <= w)/len(dts), 4)) for w in (10, 30, 60, 120, 300, 600)])
# duplicated moment raw text
cnt = collections.Counter(D["mn"][i] for i in range(len(D["mn"])))
print("moments whose norm text occurs >1 times:", sum(v for v in cnt.values() if v > 1))
