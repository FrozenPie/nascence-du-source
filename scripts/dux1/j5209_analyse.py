"""J-5209 Part 2 analysis: tables from retest_results.json (J-5178 method set per arm, paired differences against baseline arm a with bootstrap CI over
questions, same-origin null, controls, the pre-registered gain rule) and the harness fidelity check against J-5178 results.json.
Usage: python j5209_analyse.py RESULTS_JSON OUT_MD OUT_JSON"""
import collections, json, math, os, random, sys
sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from j5178_common import Corpus
RES, OUT_MD, OUT_JSON = sys.argv[1:4]
R = json.load(open(RES)); ARMS = R["arms"]; INFO = R["info"]
J78 = json.load(open("docs/lab/J-5178_data/results.json"))
random.seed(5209)
c = Corpus("docs/lab/dux1_phase0/volumes")
Q = {q["qid"]: q for q in json.load(open("docs/lab/J-5178_data/questions_frozen.json"))["questions"]}
out, J = [], {}

def ci(v):
    if len(v) < 2: return (None, None)
    bs = sorted(sum(random.choice(v) for _ in v) / len(v) for _ in range(2000)); return bs[50], bs[1949]
def rows_of(arm, cls=None, fam=None):
    return [r for r in ARMS[arm]["rows"] if (cls is None or r["class"] == cls) and (fam is None or r["family"] == fam)]
def mean(v): return sum(v) / len(v) if v else float("nan")
def mm(rows, m, met): return [r["m"][m][met] for r in rows if m in r["m"]]

# ---- 1. fidelity: R0 against J-5178 results.json
fid = {"questions": len(J78), "methods": {}}
for m in ("A", "B", "D_hold", "D_full", "E_hold", "E_full", "T_time", "G_diffusion_hold", "G_bridge_hold", "G_diffusion_full", "G_bridge_full"):
    bad = 0
    for o, n in zip(J78, ARMS["R0"]["rows"]):
        assert o["qid"] == n["qid"]
        for k, v in o["m"][m].items():
            w = n["m"][m][k]
            if (v is None) != (w is None) or (v is not None and abs(v - w) > 1e-9): bad += 1
    fid["methods"][m] = bad
J["fidelity_R0_vs_J5178"] = fid
out.append("## 0. Harness check: arm R0 (lab volumes, J-5178 graph) against J-5178 results.json\nmetric cells that differ, by method (0 = identical): %s" % fid["methods"])

# ---- 2. per arm, per class
METH = ["A", "B", "T_time", "G_diffusion_hold", "G_bridge_hold", "D_hold", "E_hold", "D_full"]
def block(cls):
    rows0 = rows_of("a", cls)
    out.append("\n## Class %s (n=%d): R@10 (P@10 in brackets), hit@10; 95%% CI over questions on R@10" % (cls, len(rows0)))
    out.append("| arm | " + " | ".join(METH) + " |\n|---|" + "---|" * len(METH))
    for arm in ARMS:
        rows = rows_of(arm, cls); cells = []
        for m in METH:
            r10 = mm(rows, m, "R@10"); lo, hi = ci(r10)
            cells.append("%.2f (%.2f) h%.2f [%.2f,%.2f]" % (mean(r10), mean(mm(rows, m, "P@10")), mean(mm(rows, m, "hit@10")), lo, hi))
        out.append("| %s | %s |" % (arm, " | ".join(cells)))
        J.setdefault("class_tables", {}).setdefault(cls, {})[arm] = {m: {"R@10": mean(mm(rows, m, "R@10")), "P@10": mean(mm(rows, m, "P@10")), "hit@10": mean(mm(rows, m, "hit@10")),
                                                                         "R@20": mean(mm(rows, m, "R@20"))} for m in METH}
block("i"); block("ii")

# ---- 3. same-origin null (analytic, oracle-informed)
origin = {}
with open("docs/lab/dux1_phase0/volumes/memory.dux1", encoding="utf-8") as fh:
    for line in fh:
        if line.startswith("{") and '"EXPERIENCE/1"' in line:
            r = json.loads(line); origin[r["id"]] = (r.get("body") or {}).get("origin")
for i in c.ids:
    if c.typ[i] == "obs":
        t = i.split(":", 1)[1].split("_"); origin[i] = "_".join(t[1:3])
def null_row(qid):
    q = Q[qid]; truth = set(q["truth"])
    if not truth: return None
    oc = collections.Counter(origin.get(t) for t in truth).most_common(1)[0][0]
    pool = [i for i in c.ids if c.typ[i] == q["cand_type"] and origin.get(i) == oc and i != q["query_id"]]
    P = len(pool); t = len(truth & set(pool)); o = {"pool": P, "truth_in_pool": t, "origin": oc}
    for k in (5, 10, 20):
        kk = min(k, P)
        hits = kk * t / P if P else 0
        o["P@%d" % k] = hits / k; o["R@%d" % k] = hits / len(truth); o["hit@%d" % k] = 1 - (math.comb(P - t, kk) / math.comb(P, kk)) if P else 0
    return o
NULL = {qid: null_row(qid) for qid in Q}
out.append("\n## Same-origin null (expected value of a random draw from the pool members of the truth's own origin; oracle-informed base rate)")
for cls in ("i", "ii"):
    rs = [NULL[r["qid"]] for r in rows_of("a", cls) if NULL[r["qid"]]]
    out.append("- class %s (n=%d): R@10 %.3f, P@10 %.3f, hit@10 %.3f; mean pool %d" % (cls, len(rs), mean([x["R@10"] for x in rs]), mean([x["P@10"] for x in rs]), mean([x["hit@10"] for x in rs]), mean([x["pool"] for x in rs])))
    J.setdefault("null", {})[cls] = {"R@10": mean([x["R@10"] for x in rs]), "P@10": mean([x["P@10"] for x in rs]), "hit@10": mean([x["hit@10"] for x in rs])}
out.append("| family | n | null R@10 | A | B | T_time | D_hold(a) | E_hold(a) | D_hold(f) |\n|---|---|---|---|---|---|---|---|---|")
fam_tab = {}
for fam in ("H", "DR", "DP", "OB", "DAN"):
    rows = rows_of("a", None, fam); rows = [r for r in rows if r["class"] in ("i", "ii")]
    ids = [r["qid"] for r in rows]
    nl = mean([NULL[q]["R@10"] for q in ids if NULL[q]])
    cells = [mean(mm(rows, m, "R@10")) for m in ("A", "B", "T_time", "D_hold", "E_hold")]
    rf = [r for r in rows_of("f", None, fam) if r["class"] in ("i", "ii")]
    out.append("| %s | %d | %.2f | %s | %.2f |" % (fam, len(rows), nl, " | ".join("%.2f" % x for x in cells), mean(mm(rf, "D_hold", "R@10"))))
    fam_tab[fam] = {"n": len(rows), "null": nl, "A": cells[0], "B": cells[1], "T": cells[2], "D_hold_a": cells[3], "E_hold_a": cells[4], "D_hold_f": mean(mm(rf, "D_hold", "R@10"))}
J["family_R10"] = fam_tab

# ---- 4. paired differences against baseline a
out.append("\n## Paired R@10 differences against baseline arm a (mean [95%% CI]; better/worse/equal questions)")
GAIN = {}
for cls in ("i", "ii"):
    out.append("\n### class %s" % cls)
    for arm in ARMS:
        if arm in ("a",): continue
        cells = []
        for m in ("D_hold", "E_hold", "D_hold_X", "E_hold_X"):
            if m not in ARMS[arm]["rows"][0]["m"]: continue
            base_m = "D_hold" if m.startswith("D") else "E_hold"
            d = [x["m"][m]["R@10"] - y["m"][base_m]["R@10"] for x, y in zip(rows_of(arm, cls), rows_of("a", cls))]
            lo, hi = ci(d)
            cells.append("%s %+.3f [%+.3f,%+.3f] (%d/%d/%d)" % (m, mean(d), lo, hi, sum(v > 1e-12 for v in d), sum(v < -1e-12 for v in d), sum(abs(v) <= 1e-12 for v in d)))
            GAIN[(cls, arm, m)] = (mean(d), lo, hi)
        out.append("- %s: %s" % (arm, "; ".join(cells)))
J["paired_vs_a"] = {"%s|%s|%s" % k: v for k, v in GAIN.items()}
# D_hold minus the temporal-only control and minus A, baseline arm
out.append("\n## D_hold against the temporal-only control and word match, per arm (class ii, R@10 difference [95% CI])")
for arm in ARMS:
    rows = rows_of(arm, "ii")
    dT = [r["m"]["D_hold"]["R@10"] - r["m"]["T_time"]["R@10"] for r in rows]; dA = [r["m"]["D_hold"]["R@10"] - r["m"]["A"]["R@10"] for r in rows]
    a, b = ci(dT); c_, d_ = ci(dA)
    out.append("- %s: D_hold-T %+.3f [%+.3f,%+.3f]; D_hold-A %+.3f [%+.3f,%+.3f]" % (arm, mean(dT), a, b, mean(dA), c_, d_))
    J.setdefault("D_minus_T_class_ii", {})[arm] = [mean(dT), a, b]

# ---- 5. by family, D_hold R@10 per arm
out.append("\n## D_hold R@10 by family and arm (class i + ii)")
fams = ["H", "DR", "DP", "OB", "DAN"]
out.append("| arm | " + " | ".join(fams) + " |\n|---|" + "---|" * len(fams))
for arm in ARMS:
    cells = []
    for fam in fams:
        rows = [r for r in rows_of(arm, None, fam) if r["class"] in ("i", "ii")]
        cells.append("%.2f" % mean(mm(rows, "D_hold", "R@10")))
    out.append("| %s | %s |" % (arm, " | ".join(cells)))

# ---- 6. controls
out.append("\n## Controls (n=8, nothing linked): fires = returns something")
for arm in ARMS:
    ct = rows_of(arm, "iii")
    out.append("- %s: D graph (hold) fires %d/%d, D graph (full) %d/%d, temporal %d/%d" % (arm, sum(r["fires"]["D_graph_hold"] for r in ct), len(ct), sum(r["fires"]["D_graph_full"] for r in ct), len(ct), sum(r["fires"]["D_time"] for r in ct), len(ct)))
    J.setdefault("controls", {})[arm] = {"graph_hold": sum(r["fires"]["D_graph_hold"] for r in ct), "graph_full": sum(r["fires"]["D_graph_full"] for r in ct), "n": len(ct)}

# ---- 7. the pre-registered gain rule
out.append("\n## Pre-registered gain rule (interval of D_hold R@10 minus baseline a excludes zero, class ii or a family with n>=5, AND D_hold beats T_time there)")
verdict = {}
for arm in ARMS:
    if arm in ("a", "R0", "a0", "a0_sc", "a_sc"): continue
    hits = []
    for cls in ("ii",):
        k = (cls, arm, "D_hold")
        if k in GAIN and (GAIN[k][1] > 0 or GAIN[k][2] < 0):
            rows = rows_of(arm, cls); dT = mean([r["m"]["D_hold"]["R@10"] - r["m"]["T_time"]["R@10"] for r in rows])
            hits.append(("class " + cls, GAIN[k][0], "beats T" if dT > 0 else "does not beat T"))
    for fam in fams:
        rows = [r for r in rows_of(arm, None, fam) if r["class"] in ("i", "ii")]
        ra = [r for r in rows_of("a", None, fam) if r["class"] in ("i", "ii")]
        if len(rows) < 5: continue
        d = [x["m"]["D_hold"]["R@10"] - y["m"]["D_hold"]["R@10"] for x, y in zip(rows, ra)]; lo, hi = ci(d)
        if lo is not None and (lo > 0 or hi < 0):
            dT = mean([r["m"]["D_hold"]["R@10"] - r["m"]["T_time"]["R@10"] for r in rows])
            hits.append(("family " + fam, mean(d), "beats T" if dT > 0 else "does not beat T"))
    verdict[arm] = hits
    out.append("- %s: %s" % (arm, hits if hits else "no stratum meets the rule: no gain"))
J["gain_rule"] = verdict
J["info"] = INFO
J["edges_selected"] = {a: ARMS[a]["edges_selected"] for a in ARMS}
out.append("\ninfo: %s" % json.dumps(INFO))
out.append("edges selected per arm: %s" % J["edges_selected"])
open(OUT_MD, "w", encoding="utf-8").write("\n".join(out))
json.dump(J, open(OUT_JSON, "w"), indent=1, default=str)
print("\n".join(out))
