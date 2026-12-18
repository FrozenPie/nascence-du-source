"""J-5510 / I-0194: offline, read-only contradiction-pair candidates over a memory BACKUP.
Usage: python -u J-5510_contradiction_candidates.py BACKUP.db OUTDIR
Claim pair: two stored sentences with the same subject and attribute, both asserted (not question,
supposition, dream or figure), standing rather than time-varying, that cannot both be true.
Corpus: layer='semantic' plus the distilled origins. Candidates: sentence TF-IDF cosine >= .45 with
different text, split into 'polarity' (negation on one side only) and 'other'. A judge outside Du reads
the candidate file. No model is called, no Du store is written."""
import sqlite3, sys, os, re, math, collections, json, random
db, out = sys.argv[1], sys.argv[2]
c = sqlite3.connect(f"file:{db}?mode=ro&immutable=1", uri=True)
q = "select fragment_id,content,origin,layer,timestamp from memory_fragments where "
rows = {r[0]: r for r in c.execute(q + "layer='semantic'")}
for o in ("gist", "consolidation", "understanding", "standing_insight", "session_summary"):
    rows.update({r[0]: r for r in c.execute(q + "origin=?", (o,))})
print("fragments", len(rows), collections.Counter((r[2], r[3]) for r in rows.values()).most_common(20))
STOP = set("the a an and or but of to in on at is are was were be been it its this that these those i my me you your he his she her they their we our as with for from by so if then than there here into out up down about not no".split())
NEG = re.compile(r"\b(not|no|never|nothing|nobody|cannot|none|neither|without)\b|n't\b", re.I)
HEDGE = re.compile(r"\?|\b(perhaps|maybe|might|wonder|as if|as though|suppose|imagine|dream(ed|t)?|if)\b|\blike a\b", re.I)
sents = {}
for r in rows.values():
    for s in re.split(r"(?<=[.!?])\s+|\n+", r[1] or ""):
        s = s.strip()
        if 25 <= len(s) and not HEDGE.search(s):
            sents.setdefault(s.lower(), (s, r))
S = list(sents.values())
toks = [[w for w in re.findall(r"[a-z']+", s.lower()) if w not in STOP and not NEG.fullmatch(w)] for s, _ in S]
df = collections.Counter(w for t in toks for w in set(t))
N = len(S)
vec, inv = [], collections.defaultdict(list)
for i, t in enumerate(toks):
    v = {w: n * math.log(N / df[w]) for w, n in collections.Counter(t).items()}
    norm = math.sqrt(sum(x * x for x in v.values())) or 1
    vec.append({w: x / norm for w, x in v.items()})
    for w, x in vec[i].items():
        if df[w] <= 1500:
            inv[w].append(i)
pairs = {}
for i, v in enumerate(vec):
    if len(v) < 3:
        continue
    acc = collections.defaultdict(float)
    for w, x in v.items():
        for j in inv.get(w, ()):
            if j > i:
                acc[j] += x * vec[j][w]
    for j, s in acc.items():
        if .45 <= s < .97 and len(vec[j]) >= 3 and S[i][1][0] != S[j][1][0]:
            pairs[(i, j)] = s
pol = [p for p in pairs if bool(NEG.search(S[p[0]][0])) != bool(NEG.search(S[p[1]][0]))]
oth = [p for p in pairs if p not in set(pol)]
print("sentences", N, "similar pairs", len(pairs), "polarity", len(pol), "other", len(oth))
def pick(ps, n):
    # at most 2 pairs per sentence so one recurring line cannot fill the sample
    random.Random(5510).shuffle(ps); use = collections.Counter(); got = []
    for i, j in ps:
        if use[i] < 2 and use[j] < 2:
            use[i] += 1; use[j] += 1; got.append((i, j))
        if len(got) == n: break
    return got
with open(os.path.join(out, "J-5510_pairs.txt"), "w", encoding="utf-8") as f:
    for tag, ps, n in (("P", pol, 150), ("O", oth, 80)):
        for k, (i, j) in enumerate(pick(ps, n)):
            f.write(f"{tag}{k} {pairs[(i,j)]:.2f}\n  [{S[i][1][2]}] {S[i][0]}\n  [{S[j][1][2]}] {S[j][0]}\n")
