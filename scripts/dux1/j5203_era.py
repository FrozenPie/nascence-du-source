"""J-5203: per-era (moment-timestamp quintile) corroboration of matched pairs: bit-identical emb for equal text, cosine for true prefix, dt."""
import json
exec(open("scripts/dux1/j5203_eval.py").read().split("T = own_truth")[0])
def cos(a, b): return float(np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b) + 1e-12))
ts = np.array(D["mts"]); q = np.quantile(ts, np.linspace(0, 1, 6)); qi = np.digitize(ts, q[1:-1])
out = []
for k in range(5):
    M = [i for i in np.where(qi == k)[0] if R[i][0] == "matched"]
    eq = [i for i in M if D["mn"][i] == D["fn"][R[i][1]]]; pf = [i for i in M if D["mn"][i] != D["fn"][R[i][1]]]
    b = sum(1 for i in eq if np.array_equal(D["memb"][i], D["femb"][R[i][1]]))
    cs = [cos(D["memb"][i], D["femb"][R[i][1]]) for i in pf]
    dts = [abs(D["fts"][R[i][1]] - D["mts"][i]) for i in M]
    out.append({"quintile": k, "matched": len(M), "equal": len(eq), "equal_bit_identical": b, "prefix": len(pf),
        "prefix_cos_p1": round(float(np.quantile(cs, .01)), 3) if cs else None, "prefix_cos_median": round(float(np.median(cs)), 3) if cs else None,
        "prefix_cos_below_0.7": sum(1 for c in cs if c < 0.7), "dt_median": round(float(np.median(dts)), 2), "dt_p99": round(float(np.quantile(dts, .99)), 1)})
json.dump(out, open("docs/lab/J-5203_data/era_checks.json", "w"), indent=1)
for r in out: print(r)
