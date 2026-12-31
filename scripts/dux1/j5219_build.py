"""J-5219 step 2: the J-5211 question builder at cap 60 on the 17 cells of docs/lab/J-5219_data/PREREG.md, J-5211 query fragments removed before ranking.
No method is run, no leakage rate is looked at.
Usage: python j5219_build.py DB_COPY EDGES_PKL CAND_PKL OUT_JSON"""
import collections, json, os, sys
sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from j5178_common import content_toks
import j5211_common as K

DB, EDGES, CAND, OUT = sys.argv[1:5]
SEL = ("L", "CH", "EN", "DF", "MO", "SV")   # strata; the three link types are analysed on the L questions (flags kept per type)
CELLS = {"TI": ("L", "CH", "EN", "DF", "MO", "SV"), "DR": ("L", "CH", "EN", "DF", "MO"), "KP": ("L", "CH", "DF"), "SRC": ("L", "EN", "SV")}
OLD = {q["query_id"] for q in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "docs", "lab", "J-5211_data", "questions_frozen.json"), encoding="utf-8"))["questions"]}
PER = 60; CAP_COUNT = 3000; DF_MAX = 3600; SHARE = 0.5
F, E = K.load_frags(DB)
print("fragments", len(F), flush=True)
REL = K.Rel(EDGES, CAND)
print("relations loaded", {k: len(v) for k, v in REL.adj.items()}, flush=True)
FAM = {k: v for k, v in K.families(F, E).items() if k in CELLS}
df = collections.Counter()
for r in F.values():
    df.update(set(content_toks(r["text"])))
dist = lambda t: {w for w in content_toks(t) if df[w] <= DF_MAX}
print("df done", len(df), flush=True)

selected = {}            # query id -> record
stats = {}
for fam, qmap in FAM.items():
    ranked = sorted((q for q in qmap if q not in OLD), key=K.rank)
    cand = []
    for q in ranked:
        if len(K.norm(F[q]["text"])) < 40:
            continue
        tr = K.hygiene(F, q, qmap[q])
        if 1 <= len(tr) <= 25:
            cand.append((q, tr))
    stats[fam] = {"queries_with_rule_truth": len(qmap), "after_hygiene_and_length": len(cand)}
    capped = cand[:CAP_COUNT]
    stats[fam]["counted_over_first"] = len(capped)
    for R in CELLS[fam]:
        n_elig = 0; taken = []
        for q, tr in capped:
            rc = len(REL.reach(R, q))
            if rc >= 1:
                n_elig += 1
                if len(taken) < PER:
                    taken.append((q, tr))
        stats[fam]["eligible_" + R] = n_elig; stats[fam]["taken_" + R] = len(taken)
        for q, tr in taken:
            rec = selected.setdefault((fam, q), {"query_id": q, "family": fam, "truth": sorted(tr), "selected_for": []})
            rec["selected_for"].append(R)
    print(fam, {k: v for k, v in stats[fam].items()}, flush=True)

qs = []
for (_fam, q), rec in sorted(selected.items(), key=lambda x: (x[1]["family"], K.rank(x[0][1]))):
    tr = rec["truth"]
    qt = dist(F[q]["text"])
    shared = [t for t in tr if qt & dist(F[t]["text"])]
    share = len(shared) / len(tr)
    oc = collections.Counter(F[t]["origin"] for t in tr).most_common(1)[0][0]
    flags = {R: len(REL.reach(R, q)) for R in K.RELS}
    flags.update({R: len(REL.reach(R, q)) for R in ("MOc", "SVns", "SVnd", "SVnsnd")})
    qs.append({"qid": "N%03d" % (len(qs) + 1), "family": rec["family"], "query_id": q, "query_text": F[q]["text"], "truth": tr, "n_truth": len(tr),
               "truth_origin": oc, "query_origin": F[q]["origin"], "word_share": round(share, 3), "class": "i" if share >= SHARE else "ii",
               "selected_for": sorted(rec["selected_for"]), "reach_by_relation": flags})
json.dump({"stats": stats, "questions": qs, "per_cell_cap": PER, "cap_count": CAP_COUNT, "df_max": DF_MAX}, open(OUT, "w"), indent=0)
print("questions", len(qs), collections.Counter(q["family"] for q in qs), collections.Counter(q["class"] for q in qs))
print("old J-5211 queries excluded", len(OLD))
for R in SEL:
    print(R, {fam: sum(1 for q in qs if q["family"] == fam and R in q["selected_for"]) for fam in FAM})
