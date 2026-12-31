"""J-5195 part 2 step 1: freeze held-out questions for EVERY eligible record per family (cap 60 by sha256 rank), each tagged fe=1 if the
record has ALL the family's relevant edges (definitions in FE_RULE). Truth is set by rule from stored edges in the phase0 volumes
(same corpus as J-5178). Frozen by sha256 BEFORE any method runs. Author: Claude (Sonnet 5.5), job J-5195. Not a founder label."""
import collections, hashlib, json, sys, os
sys.path.insert(0, os.path.dirname(__file__))
from j5178_common import Corpus, content_toks
VOL = "docs/lab/dux1_phase0/volumes"; OUT = "docs/lab/J-5195_data/questions_frozen.json"; SEED = "J-5195"; DF_MAX = 100; SHARE = 0.5; CAP = 60
c = Corpus(VOL); rank = lambda x: hashlib.sha256((SEED + x).encode()).hexdigest()
df = collections.Counter()
for r in c.ids: df.update(set(content_toks(c.text[r])))
dist = lambda t: {w for w in content_toks(t) if df[w] <= DF_MAX}
by = collections.defaultdict(lambda: collections.defaultdict(set))   # relation -> key -> set
for s, d, t, b in c.edges:
    if t == "SUPPORTS": by["sup_h"][d].add(s); by["sup_o"][s].add(d)
    elif t == "DREAMT_FROM": by["dr_dream"][s].add(d); by["dr_frag"][d].add(s)
    elif t == "PART_OF": by["po_dream"][d].add(s); by["po_frag"][s].add(d)
    elif t == "OBSERVATION_OF": by["ob_obj"][d].add(s); by["ob_of"][s].add(d)
    elif t == "SUPERSEDES": by["sup_chain"][s].add(d); by["sup_chain"][d].add(s)
    elif t == "HYPOTHESIS_ABOUT": by["h_about"][s].add(d)
    elif t in ("CORRESPONDENCE_WITH",): by["cw"][s].add(d)
    elif t in ("WROTE_TO", "RECEIVED_FROM"): by["dir"][s].add(d)
INS = lambda x: x in c.text
qs = []
def add(fam, fe, qid, truth, rule, ctype):
    truth = sorted(x for x in truth if INS(x) and x != qid)
    if not truth: return
    qt = dist(c.text[qid]); sh = sum(1 for x in truth if qt & dist(c.text[x])) / len(truth)
    qs.append({"qid": "R%03d" % (len(qs) + 1), "family": fam, "fe": int(fe), "query_id": qid, "query_text": c.text[qid], "cand_type": ctype,
               "truth": truth, "n_truth": len(truth), "truth_rule": rule, "word_share": round(sh, 3), "class": "i" if sh >= SHARE else "ii"})
FE_RULE = {
 "H": "eligible: hypothesis with >=1 SUPPORTS (the J-5178 rule). fe: also HYPOTHESIS_ABOUT, >=2 SUPPORTS, and a SUPERSEDES link (either side)",
 "OB": "eligible: observation whose object has 3..8 observations (J-5178 rule). fe: the observation also has a SUPPORTS edge to a hypothesis",
 "OBL": "eligible: observation of an object with >=20 observations. fe: the observation has a SUPPORTS edge (all 25 such sit in objects of 63-222 observations)",
 "DR": "eligible: fragment that is a DREAMT_FROM source of a dream with >=4 sample source fragments. fe: that dream also has >=3 PART_OF scene fragments in the sample",
 "DP": "eligible: scene fragment (PART_OF) of a dream with >=3 scenes in the sample. fe: that dream also has >=4 DREAMT_FROM source fragments in the sample",
 "CT": "eligible: fragment with any person edge (CORRESPONDENCE_WITH, WROTE_TO, RECEIVED_FROM); truth = other fragments with an edge to the same person. fe: the fragment has BOTH an undirected and a directed edge to that person"}
# H
for h in sorted(by["sup_h"], key=rank):
    if not INS(h): continue
    fe = (h in by["h_about"] and len(by["sup_h"][h]) >= 2 and h in by["sup_chain"])
    add("H", fe, h, by["sup_h"][h], "SUPPORTS edges: observations listed as support", "obs")
# OB
for o, ms in sorted(by["ob_obj"].items(), key=lambda kv: rank(kv[0])):
    ms = {m for m in ms if INS(m)}
    if not 3 <= len(ms) <= 8: continue
    for m in sorted(ms, key=rank)[:3]:
        add("OB", m in by["sup_o"], m, ms - {m}, "other observations of the same object (%s)" % o, "obs")
# OBL: objects with >=20 observations (the only place a SUPPORTS-linked observation lives); precision is the meaningful metric
for o, ms in sorted(by["ob_obj"].items(), key=lambda kv: rank(kv[0])):
    ms = {m for m in ms if INS(m)}
    if len(ms) < 20: continue
    for m in dict.fromkeys([m for m in sorted(ms, key=rank) if m in by["sup_o"]] + sorted(ms, key=rank)[:80]):
        add("OBL", m in by["sup_o"], m, ms - {m}, "other observations of the same large object (%s); n_truth is large so read P@k, not recall" % o, "obs")
# DR / DP
srcs = {d: {m for m in ms if INS(m)} for d, ms in by["dr_dream"].items()}; scenes = {d: {m for m in ms if INS(m)} for d, ms in by["po_dream"].items()}
dr_of = collections.defaultdict(set)
for d, ms in srcs.items():
    for m in ms: dr_of[m].add(d)
for d in sorted((d for d in srcs if len(srcs[d]) >= 4), key=rank):
    m = sorted(srcs[d], key=rank)[0]; other = set().union(*[srcs[x] for x in dr_of[m]])
    add("DR", len(scenes.get(d, ())) >= 3, m, other, "fragments sharing a DREAMT_FROM dream with the query fragment (seed %s)" % d, "frag")
for d in sorted((d for d in scenes if len(scenes[d]) >= 3), key=rank):
    ms = sorted(scenes[d], key=rank); add("DP", len(srcs.get(d, ())) >= 4, ms[0], set(ms[1:]), "other scene fragments PART_OF the same dream (%s)" % d, "frag")
# CT: person -> fragments
pf = collections.defaultdict(set); fp_cw = collections.defaultdict(set); fp_dir = collections.defaultdict(set)
for f, ps in by["cw"].items():
    for p in ps: pf[p].add(f); fp_cw[f].add(p)
for f, ps in by["dir"].items():
    for p in ps: pf[p].add(f); fp_dir[f].add(p)
for f in sorted((f for f in set(fp_cw) | set(fp_dir) if INS(f)), key=rank):
    ps = fp_cw[f] | fp_dir[f]; p = sorted(ps)[0]
    add("CT", bool(fp_cw[f] & fp_dir[f]), f, pf[p], "other fragments with an edge to the same person (%s)" % p, "frag")
# cap per (family, fe) so both arms are represented
out = []; cnt = collections.Counter()
for q in sorted(qs, key=lambda q: rank(q["query_id"] + q["family"])):
    k = (q["family"], q["fe"])
    if cnt[k] < CAP: cnt[k] += 1; out.append(q)
for i, q in enumerate(out): q["qid"] = "R%03d" % (i + 1)
elig = collections.Counter((q["family"], q["fe"]) for q in qs)
body = {"protocol": "frozen before any retrieval method was run", "seed": SEED, "cap_per_family_arm": CAP, "fe_rules": FE_RULE,
        "ground_truth_set_by": "Claude (Sonnet 5.5), job J-5195, by rule from stored edges in the phase0 volumes. NOT a founder label.",
        "eligible_before_cap": {"%s_fe%d" % k: v for k, v in sorted(elig.items())}, "questions": out}
raw = json.dumps(body, indent=1, sort_keys=True); open(OUT, "w", encoding="utf-8").write(raw)
sha = hashlib.sha256(raw.encode()).hexdigest(); open(OUT.replace(".json", ".sha256"), "w").write(sha + "  questions_frozen.json\n")
print("sha256", sha); print("eligible", dict(elig)); print("used", dict(cnt))
