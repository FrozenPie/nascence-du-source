"""J-5211 analysis of the frozen-question run, by stratum (family x relation), gain rule of PREREG.md.
Usage: python j5211_analyse.py FROZEN_JSON RESULTS_JSON OUT_JSON OUT_MD"""
import collections, json, sys
sys.stdout.reconfigure(encoding="utf-8")
import numpy as np
FZ, RS, OUTJ, OUTM = sys.argv[1:5]
fz = json.load(open(FZ, encoding="utf-8")); R = json.load(open(RS))
Q = {q["qid"]: q for q in fz["questions"]}; VERD = fz["strata_verdicts"]
ARMS = R["arms"]; NUL = R["nulls"]
ROW = {a: {r["qid"]: r for r in v["rows"]} for a, v in ARMS.items()}
HEAD = {"L": ["L", "Ld", "Lr", "Lu"], "CH": ["CH"], "EN": ["EN"], "DF": ["DF"], "MO": ["MO", "MOc"], "SV": ["SVnsnd", "SV", "SVns", "SVnd"]}
rng = np.random.default_rng(5211)
def boot(x, B=2000):
    x = np.asarray(x, float)
    if len(x) == 0: return (None, None)
    ii = rng.integers(0, len(x), (B, len(x)))
    m = x[ii].mean(1)
    return (float(np.percentile(m, 2.5)), float(np.percentile(m, 97.5)))
def mean(x): return float(np.mean(x)) if len(x) else None
def r10(arm, qid, meth, k="R@10"):
    return ROW[arm][qid]["m"][meth][k]
out = {}; md = []
for key in sorted(VERD):
    fam, rel = key.split("|"); qids = [q for q, v in Q.items() if v["family"] == fam and rel in v["selected_for"]]
    v = VERD[key]; cell = {"n": len(qids), "verdict": v["verdict"], "testable": v["testable"], "why": v["why"], "embedding_flag": v["embedding_flag"],
                           "classes": dict(collections.Counter(Q[q]["class"] for q in qids))}
    base = {}
    for meth in ("A", "B", "T_time", "D_hold", "E_hold", "G_diffusion_hold", "G_bridge_hold"):
        base[meth] = {"R@10": mean([r10("a", q, meth) for q in qids]), "hit@20": mean([r10("a", q, meth, "hit@20") for q in qids]), "R@20": mean([r10("a", q, meth, "R@20") for q in qids])}
    cell["arm_a_and_controls"] = base
    cell["null_origin_R@10"] = mean([NUL[q]["null_origin"]["R@10"] for q in qids]); cell["null_origin_window_R@10"] = mean([NUL[q]["null_origin_window"]["R@10"] for q in qids])
    cell["null_origin_hit@20"] = mean([NUL[q]["null_origin"]["hit@20"] for q in qids]); cell["null_origin_window_hit@20"] = mean([NUL[q]["null_origin_window"]["hit@20"] for q in qids])
    cell["arms"] = {}
    for arm in HEAD[rel]:
        a = {}
        for meth in ("D_hold", "E_hold"):
            x = np.array([r10(arm, q, meth) - r10("a", q, meth) for q in qids])
            lo, hi = boot(x)
            a[meth] = {"R@10": mean([r10(arm, q, meth) for q in qids]), "R@10_minus_a": mean(x), "ci": [lo, hi], "better": int((x > 1e-12).sum()), "worse": int((x < -1e-12).sum())}
        xt = np.array([r10(arm, q, "D_hold") - r10(arm, q, "T_time") for q in qids]); lo, hi = boot(xt)
        a["D_hold_minus_T"] = {"mean": mean(xt), "ci": [lo, hi]}
        gain = bool(cell["testable"] and len(qids) >= 5 and a["D_hold"]["ci"][0] is not None and a["D_hold"]["ci"][0] > 0 and a["D_hold"]["R@10"] > base["T_time"]["R@10"] and v["verdict"] == "PASS")
        a["gain_declared"] = gain
        a["graph_only"] = {m: mean([r10(arm, q, m) for q in qids]) for m in ("G_diffusion_hold", "G_bridge_hold")}
        cell["arms"][arm] = a
    out[key] = cell
    md.append("| %s | %d (i %d / ii %d) | %s | %s | %.3f | %.3f | %.3f | %.3f | %.3f | %.4f | %.4f |" % (
        key, len(qids), cell["classes"].get("i", 0), cell["classes"].get("ii", 0), v["verdict"], "yes" if cell["testable"] else "no",
        base["A"]["R@10"], base["B"]["R@10"], base["T_time"]["R@10"], base["D_hold"]["R@10"], base["E_hold"]["R@10"], cell["null_origin_R@10"], cell["null_origin_window_R@10"]))
    for arm, a in cell["arms"].items():
        d = a["D_hold"]; e = a["E_hold"]
        md.append("|  arm %s | | | | D %.3f (%+.3f [%+.3f, %+.3f], %d better %d worse) | E %.3f (%+.3f [%+.3f, %+.3f]) | D-T %+.3f [%+.3f, %+.3f] | gain: %s | | | |" % (
            arm, d["R@10"], d["R@10_minus_a"], d["ci"][0], d["ci"][1], d["better"], d["worse"], e["R@10"], e["R@10_minus_a"], e["ci"][0], e["ci"][1],
            a["D_hold_minus_T"]["mean"], a["D_hold_minus_T"]["ci"][0], a["D_hold_minus_T"]["ci"][1], "YES" if a["gain_declared"] else "no"))
hdr = ["| stratum | n | leakage | testable | A R@10 | B R@10 | T_time R@10 | D_hold(a) R@10 | E_hold(a) R@10 | null origin | null origin+window |", "|---|---|---|---|---|---|---|---|---|---|---|"]
open(OUTM, "w", encoding="utf-8").write("\n".join(hdr + md) + "\n")
json.dump(out, open(OUTJ, "w"), indent=1)
print("\n".join(hdr + md))
