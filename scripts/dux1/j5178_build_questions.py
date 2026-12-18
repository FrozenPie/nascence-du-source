"""J-5178 step 1: write the held-out question set and its ground truth, then freeze it with a sha256.
Run BEFORE any retrieval method. Ground truth comes from stored explicit edges by the rules in RULES; no method output is read.
Author of the rules and the selection: Claude (Sonnet 5.5) in job J-5178. Not a founder label."""
import collections, hashlib, json, subprocess, sys, os
sys.path.insert(0, os.path.dirname(__file__))
from j5178_common import Corpus, content_toks

VOL = "docs/lab/dux1_phase0/volumes"
OUT = "docs/lab/J-5178_data/questions_frozen.json"
SEED = "J-5178"
DF_MAX = 100          # a token is 'distinctive' if it occurs in at most this many corpus records
SHARE = 0.5           # class (i) if at least this share of answer records share a distinctive token with the query text
c = Corpus(VOL)


def rank(x):
    return hashlib.sha256((SEED + x).encode()).hexdigest()


df = collections.Counter()
for rid in c.ids:
    df.update(set(content_toks(c.text[rid])))
dist = lambda t: {w for w in content_toks(t) if df[w] <= DF_MAX}

E = c.edges
by_rel = collections.defaultdict(lambda: collections.defaultdict(set))
for s, d, t, b in E:
    if t == "SUPPORTS" and b == "du": by_rel["H"][d].add(s)
    if t == "DREAMT_FROM": by_rel["DR"][s].add(d)
    if t == "PART_OF": by_rel["DP"][d].add(s)
    if t == "OBSERVATION_OF": by_rel["OB"][d].add(s)

qs = []


def add(fam, qid, truth, rule, ctype):
    truth = sorted(x for x in truth if x in c.text and x != qid)
    qt = dist(c.text[qid])
    shared = [x for x in truth if qt & dist(c.text[x])]
    share = len(shared) / len(truth) if truth else 0.0
    cls = "iii" if not truth else ("i" if share >= SHARE else "ii")
    qs.append({"qid": "Q%02d" % (len(qs) + 1), "family": fam, "query_id": qid, "query_text": c.text[qid],
               "cand_type": ctype, "truth": truth, "n_truth": len(truth), "truth_rule": rule,
               "word_share": round(share, 3), "class": cls})


# H: hypothesis -> the observations it lists as support (explicit SUPPORTS edges written by Du)
for h in sorted(by_rel["H"]):
    if h in c.text: add("H", h, by_rel["H"][h], "SUPPORTS edges (by=du): observation -> this hypothesis", "obs")
# DR: fragment -> other fragments that appear in any dream the query fragment was DREAMT_FROM
dr_members = by_rel["DR"]
frag_dreams = collections.defaultdict(set)
for dream, ms in dr_members.items():
    for m in ms: frag_dreams[m].add(dream)
cand = [d for d, ms in dr_members.items() if len([m for m in ms if m in c.text]) >= 4]
cand.sort(key=rank)
for dream in cand[:20]:
    ms = sorted((m for m in dr_members[dream] if m in c.text), key=rank)
    q = ms[0]
    other = set().union(*[dr_members[d] for d in frag_dreams[q]])
    add("DR", q, other, "other fragments sharing a DREAMT_FROM dream with the query fragment (seed dream %s)" % dream, "frag")
# DP: fragment -> other fragments PART_OF the same dream scene
cand = [d for d, ms in by_rel["DP"].items() if len([m for m in ms if m in c.text]) >= 3]
cand.sort(key=rank)
for dream in cand[:8]:
    ms = sorted((m for m in by_rel["DP"][dream] if m in c.text), key=rank)
    add("DP", ms[0], set(ms[1:]), "other fragments with a PART_OF edge to the same dream (%s)" % dream, "frag")
# OB: observation -> other observations of the same object (OBSERVATION_OF)
cand = [o for o, ms in by_rel["OB"].items() if 3 <= len([m for m in ms if m in c.text]) <= 8]
cand.sort(key=rank)
for o in cand[:8]:
    ms = sorted((m for m in by_rel["OB"][o] if m in c.text), key=rank)
    add("OB", ms[0], set(ms[1:]), "other observations with OBSERVATION_OF to the same object (%s)" % o, "obs")
# DAN: dandelion, the answer key frozen in J-4566 (sha prefix e93cbb6afe44303c), rule time_window_word_match, by=script
key = json.loads(subprocess.check_output(["git", "show", "14b02a1e:docs/lab/jsondu_recall_routes/answer_key.json"]))
case = [x for x in key["cases"] if "dandelion" in x["hyp"]][0]
add("DAN", case["hyp"], set(case["key"]), "J-4566 frozen key: thoughts inside +-600 s that hold the word dandelion (the converter's own script bracket rule)", "frag")
# controls: fragments with no stored edge of any kind (truth = nothing linked)
touched = set()
for s, d, t, b in E: touched.add(s); touched.add(d)
dan_keys = set(case["key"])
free = sorted((x for x in c.ids if c.typ[x] == "frag" and x not in touched and x not in dan_keys), key=rank)
for x in free[:8]:
    add("CTL", x, set(), "fragment with no stored edge at all: nothing is linked to it", "frag")

body = {"protocol": "frozen before any retrieval method was run", "seed": SEED, "df_max": DF_MAX, "word_share_threshold": SHARE,
        "ground_truth_set_by": "Claude (Sonnet 5.5), job J-5178, by the rules in truth_rule, from stored edges in docs/lab/dux1_phase0/volumes/projection.sqlite; selection by sha256 rank with seed J-5178. NOT a founder label; no human checked these.",
        "class_rule": "i = at least 50% of answer records share a distinctive word (>=5 letters, not a stopword, in <=100 corpus records) with the query text; ii = fewer; iii = no answer record exists",
        "corpus": "EXPERIENCE (4000) + OBSERVATION (1587) + HYPOTHESIS (9) of the DuX1 phase0 volumes; candidates restricted to cand_type",
        "questions": qs}
raw = json.dumps(body, indent=1, sort_keys=True)
open(OUT, "w", encoding="utf-8").write(raw)
sha = hashlib.sha256(raw.encode()).hexdigest()
open(OUT.replace(".json", ".sha256"), "w").write(sha + "  questions_frozen.json\n")
print("sha256", sha)
print(collections.Counter((q["family"], q["class"]) for q in qs))
print(collections.Counter(q["class"] for q in qs), len(qs))
