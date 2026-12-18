"""J-5211 harness check: the sparse-matrix BM25 and the numpy top-k of j5211_retest.py give the same ranking as the J-5178 BM25 class and heap-free sort on a 3,000-fragment sample.
Read-only on the DB copy. Usage: python j5211_tests.py DB_COPY"""
import collections, math, os, sys, random
sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, scipy.sparse as sp
from j5178_common import toks, STOP
import j5211_common as K
F, _ = K.load_frags(sys.argv[1])
random.seed(5211)
ids = sorted(random.sample(sorted(F), 3000)); text = {i: F[i]["text"] for i in ids}
def bm_tokens(s): return [w for w in toks(s) if len(w) >= 4 and w not in STOP]
class BM25:   # verbatim J-5178 / J-5209
    def __init__(self, ids):
        self.ids = ids; self.tf = [collections.Counter(bm_tokens(text[i])) for i in ids]
        self.len = np.array([sum(t.values()) for t in self.tf], float); self.avg = self.len.mean() or 1
        self.df = collections.Counter(); [self.df.update(t.keys()) for t in self.tf]
        self.inv = collections.defaultdict(list)
        for k, t in enumerate(self.tf):
            for w, n in t.items(): self.inv[w].append((k, n))
    def search(self, q, exclude):
        N = len(self.ids); sc = collections.defaultdict(float)
        for w in set(bm_tokens(q)):
            if w not in self.inv: continue
            idf = math.log(1 + (N - self.df[w] + .5) / (self.df[w] + .5))
            for k, n in self.inv[w]: sc[k] += idf * n * 2.2 / (n + 1.2 * (.25 + .75 * self.len[k] / self.avg))
        out = [(self.ids[k], s) for k, s in sc.items() if self.ids[k] != exclude]
        return sorted(out, key=lambda x: (-x[1], x[0]))
ref = BM25(ids)
# sparse construction exactly as the runner
N = len(ids); vocab = {}; rows_, cols_, vals_ = [], [], []
tfs = [collections.Counter(bm_tokens(text[i])) for i in ids]; dl = np.array([sum(c.values()) for c in tfs], float); avg = dl.mean()
df = collections.Counter(); [df.update(c.keys()) for c in tfs]
for i, c in enumerate(tfs):
    for w, n in c.items():
        t = vocab.setdefault(w, len(vocab)); rows_.append(t); cols_.append(i); vals_.append(n * 2.2 / (n + 1.2 * (.25 + .75 * dl[i] / avg)))
W = sp.csr_matrix((vals_, (rows_, cols_)), shape=(len(vocab), N)); idf = np.zeros(len(vocab))
for w, t in vocab.items(): idf[t] = math.log(1 + (N - df[w] + .5) / (df[w] + .5))
bad = 0; checked = 0
for qi in random.sample(range(N), 40):
    r = ref.search(text[ids[qi]], ids[qi])[:20]
    t = [vocab[w] for w in set(bm_tokens(text[ids[qi]])) if w in vocab]
    s = np.asarray(W[t].multiply(idf[t][:, None]).sum(axis=0)).ravel(); s[qi] = 0
    nz = np.flatnonzero(s > 0); order = np.lexsort((nz, -s[nz])); mine = [(ids[j], float(s[j])) for j in nz[order][:20]]
    checked += 1
    if [a for a, _ in r] != [a for a, _ in mine] or max(abs(x[1] - y[1]) for x, y in zip(r, mine)) > 1e-9 if r else False: bad += 1
print("bm25 queries checked", checked, "ranking or score mismatches", bad)
# top_np vs full sort
rng = np.random.default_rng(1); idx = np.arange(1000); vals = np.round(rng.random(1000), 1)
k = 50; thr = np.partition(-vals, k - 1)[k - 1]; keep = -vals <= thr
a = np.lexsort((idx[keep], -vals[keep]))[:k]; got = idx[keep][a]
full = np.lexsort((idx, -vals))[:k]
print("top_np equals full sort (with heavy ties):", bool((got == full).all()))
