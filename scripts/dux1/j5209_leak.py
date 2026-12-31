"""J-5209 leakage checks (pre-registered): does the co-recall ledger or memory_links contain the answer of a held-out question, and is the ledger an embedding list?
Read-only: lab volumes, frozen questions, data/co_recall_ledger.jsonl, a DB copy. Usage: python j5209_leak.py DB_COPY_FILE RETEST_RESULTS_JSON OUT_JSON"""
import collections, json, os, random, sqlite3, sys, unicodedata
sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from j5178_common import Corpus
import carriers as K
DB, RES, OUT = sys.argv[1:4]
random.seed(5209)
c = Corpus("docs/lab/dux1_phase0/volumes")
Q = json.load(open("docs/lab/J-5178_data/questions_frozen.json"))["questions"]
R = json.load(open(RES))["arms"]["a"]["rows"]
Bt10 = {r["qid"]: r["top10"]["B"] for r in R}
rows, blank, bad = K.read_ledger()
origin = {}
with open("docs/lab/dux1_phase0/volumes/memory.dux1", encoding="utf-8") as fh:
    for line in fh:
        if line.startswith("{") and '"EXPERIENCE/1"' in line:
            r = json.loads(line); origin[r["id"]] = (r.get("body") or {}).get("origin")
pool = [i for i in c.ids if c.typ[i] == "frag"]
poolset = set(pool)
# row index per pool fragment
by_frag = collections.defaultdict(list)
for n, row in rows:
    for x in row.get("ids", []):
        if isinstance(x, str) and "frag:" + x in poolset:
            by_frag["frag:" + x].append((n, K.is_shadow_source(row.get("source")), row.get("source")))
def co(a, b, kind):
    A = {n: (s, src) for n, s, src in by_frag.get(a, [])}
    for n, s, src in by_frag.get(b, []):
        if n in A:
            if kind == "all" or (kind == "no_shadow" and not s) or (kind == "no_dream" and src != "dream") or (kind == "dream_only" and src == "dream") or (kind == "clean" and not s and src != "dream"):
                return True
    return False
out = {"ledger_rows": len(rows), "pool_fragments_in_ledger": len(by_frag), "pool_fragments": len(pool)}
fam = collections.defaultdict(lambda: collections.Counter())
srcpair = collections.Counter()
for q in Q:
    if q["cand_type"] != "frag" or not q["truth"] or q["family"] == "CTL": continue
    qi = q["query_id"]; truth = [t for t in q["truth"]]
    f = fam[q["family"]]
    oc = collections.Counter(origin.get(t) for t in truth).most_common(1)[0][0]
    same = [i for i in pool if origin.get(i) == oc and i != qi and i not in truth]
    for t in truth:
        f["truth_pairs"] += 1
        for kind in ("all", "no_shadow", "no_dream", "dream_only", "clean"):
            f["co_" + kind] += int(co(qi, t, kind))
        A = {n: src for n, s, src in by_frag.get(qi, [])}
        for n, s, src in by_frag.get(t, []):
            if n in A: srcpair[(q["family"], src)] += 1
    draw = random.sample(same, min(len(same), 200)) if same else []
    for r in draw:
        f["null_pairs"] += 1
        for kind in ("all", "no_shadow", "no_dream", "dream_only", "clean"):
            f["null_co_" + kind] += int(co(qi, r, kind))
out["co_service_of_truth_pairs"] = {k: dict(v) for k, v in fam.items()}
out["co_service_sources_for_truth_pairs"] = {"%s|%s" % k: v for k, v in srcpair.items()}
# the serving route alone and its overlap with B, for all rows and for clean rows (not shadow, not source=dream)
def route_alone(keep):
    ov, S_alone = [], collections.defaultdict(list)
    for q in Q:
        if q["cand_type"] != "frag" or q["family"] == "CTL" or not q["truth"]: continue
        qi = q["query_id"]; qn = {n for n, s, src in by_frag.get(qi, []) if keep(s, src)}
        cnt = collections.Counter()
        for cand in pool:
            if cand == qi: continue
            k = len({n for n, s, src in by_frag.get(cand, []) if keep(s, src)} & qn)
            if k: cnt[cand] = k
        top = [i for i, _ in sorted(cnt.items(), key=lambda x: (-x[1], x[0]))[:10]]
        S_alone[q["family"]].append((len(cnt), len(set(top) & set(q["truth"])) / len(q["truth"])))
        if top: ov.append(len(set(top) & set(Bt10[q["qid"]])) / len(top))
    return ({f: {"questions": len(v), "with_any_coserved_candidate": sum(1 for a, _ in v if a), "mean_R@10": sum(b for _, b in v) / len(v)} for f, v in S_alone.items()},
            {"questions_with_serving_candidates": len(ov), "mean_share_of_serving_top10_also_in_B_top10": (sum(ov) / len(ov)) if ov else None})
out["serving_route_alone_all_rows"], out["serving_top10_overlap_with_B_all_rows"] = route_alone(lambda s, src: True)
out["serving_route_alone_clean_rows"], out["serving_top10_overlap_with_B_clean_rows"] = route_alone(lambda s, src: (not s) and src != "dream")
out["serving_route_alone_no_dream_rows"], out["serving_top10_overlap_with_B_no_dream_rows"] = route_alone(lambda s, src: src != "dream")
# links
conn = sqlite3.connect("file:%s?mode=ro" % DB.replace("\\", "/"), uri=True)
def norm(s): return " ".join(unicodedata.normalize("NFC", s or "").split())
lk = collections.Counter(); same_text = 0; nq = 0
for q in Q:
    if q["cand_type"] != "frag" or not q["truth"] or q["family"] == "CTL": continue
    nq += 1; qi = q["query_id"][5:]
    for t in q["truth"]:
        ti = t[5:]
        for (lt,) in conn.execute("SELECT link_type FROM memory_links WHERE (parent_id=? AND child_id=?) OR (parent_id=? AND child_id=?)", (qi, ti, ti, qi)):
            lk[(q["family"], lt)] += 1
        lk[(q["family"], "truth_pairs")] += 1
    if any(norm(c.text[t]) == norm(c.text[q["query_id"]]) for t in q["truth"]): same_text += 1
out["links_joining_query_and_truth"] = {"%s|%s" % k: v for k, v in sorted(lk.items())}
out["frag_questions_with_a_truth_of_identical_text"] = {"questions": nq, "identical": same_text}
json.dump(out, open(OUT, "w"), indent=1)
print(json.dumps(out, indent=1))
