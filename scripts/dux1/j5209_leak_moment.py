"""J-5209 leakage check for the AT_MOMENT carrier: do (query, truth) pairs of the frozen frag questions share an exact moment key more often than same-origin random pairs?
Read-only: frozen questions, a DB copy. Usage: python j5209_leak_moment.py DB_COPY_FILE RETEST_RESULTS_JSON OUT_JSON"""
import collections, json, random, sqlite3, sys
sys.stdout.reconfigure(encoding="utf-8")
DB, RES, OUT = sys.argv[1:4]
random.seed(5209)
Q = json.load(open("docs/lab/J-5178_data/questions_frozen.json"))["questions"]
R = json.load(open(RES))["arms"]
cn = sqlite3.connect("file:%s?mode=ro" % DB.replace("\\", "/"), uri=True)
def keys(fid):
    r = cn.execute("SELECT moment_ts, own_moment_ts FROM fragment_context WHERE fragment_id=?", (fid[5:],)).fetchone()
    return {x for x in (r or ()) if x is not None}
org = {}
for r in cn.execute("SELECT fragment_id, origin FROM memory_fragments"):
    org["frag:" + r[0]] = r[1]
pool = []
with open("docs/lab/dux1_phase0/volumes/memory.dux1", encoding="utf-8") as fh:
    for line in fh:
        if line.startswith("{") and '"EXPERIENCE/1"' in line:
            pool.append(json.loads(line)["id"])
out = {}
for fam in ("DR", "DP", "DAN"):
    tp = sh = npairs = nsh = qk = 0
    for q in Q:
        if q["family"] != fam: continue
        kq = keys(q["query_id"]); qk += int(bool(kq))
        for t in q["truth"]:
            tp += 1; sh += int(bool(kq & keys(t)))
        oc = collections.Counter(org.get(t) for t in q["truth"]).most_common(1)[0][0]
        same = [i for i in pool if org.get(i) == oc and i != q["query_id"] and i not in q["truth"]]
        for r in random.sample(same, min(len(same), 200)):
            npairs += 1; nsh += int(bool(kq & keys(r)))
    out[fam] = {"queries_with_a_moment_key": qk, "truth_pairs": tp, "truth_pairs_sharing_a_moment_key": sh, "null_pairs": npairs, "null_pairs_sharing": nsh}
# which DR questions moved between arm a and arm b (D_hold R@10)
ra = {r["qid"]: r for r in R["a"]["rows"]}; rb = {r["qid"]: r for r in R["b"]["rows"]}
out["questions_changed_a_to_b"] = [(q, ra[q]["family"], round(ra[q]["m"]["D_hold"]["R@10"], 3), round(rb[q]["m"]["D_hold"]["R@10"], 3)) for q in ra if ra[q]["class"] in ("i", "ii") and abs(ra[q]["m"]["D_hold"]["R@10"] - rb[q]["m"]["D_hold"]["R@10"]) > 1e-12 and ra[q]["class"] in ("i", "ii")]
json.dump(out, open(OUT, "w"), indent=1)
print(json.dumps(out, indent=1))
