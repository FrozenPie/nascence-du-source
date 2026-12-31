"""E7 interrupted thought. Store: data/hands_trace.jsonl (all idle thoughts 08-22..11-24, thought text, no embeddings).
Event = thought i holding a '?' sentence whose content tokens (minus tokens already in thought i+1) number >=3, where the next thought
(<30 min later) is a different subject (tf-idf cosine < P25 of consecutive pairs, regime-wise). Outcome = best single later thought's
IDF-weighted coverage of those question tokens (>=0.5 = 'resurfaces') within K thoughts / 24 h / 7 d, excluding near-verbatim repeats of thought i
(cos>0.8). Controls: A = a random far-away event's question tokens; B = same-thought statement tokens (same count). Lexical only."""
import sys; sys.path.insert(0, "docs/reviews/e7_e11_historical_2026-11-24")
from common import *
H = load_hands(); N = len(H); ts = np.array([h["ts"] for h in H])
TL = [toks(h["thought"]) for h in H]
voc, idf = build_vocab(TL)
def row(tl): return sorted({voc[t] for t in tl if t in voc})
rows = [row(tl) for tl in TL]; R1 = [set(r) for r in rows]
ip = np.cumsum([0] + [len(r) for r in rows]); ind = np.fromiter((c for r in rows for c in r), int)
B = sparse.csr_matrix((np.ones(len(ind)), ind, ip), shape=(N, len(voc)))
def tfidf(rows_, nv, idf_):
    ip_ = np.cumsum([0] + [len(r) for r in rows_]); ind_ = np.fromiter((c for r in rows_ for c in r), int)
    M = sparse.csr_matrix((np.ones(len(ind_)), ind_, ip_), shape=(N, nv)).multiply(idf_).tocsr()
    n_ = np.sqrt(M.multiply(M).sum(1)).A1; n_[n_ == 0] = 1
    return sparse.diags(1 / n_) @ M
voc2, idf2 = build_vocab(TL, max_df=0.25)          # broader vocab for the SUBJECT-similarity test (common topical words count)
rows2 = [sorted({voc2[t] for t in tl if t in voc2}) for tl in TL]
W = tfidf(rows2, len(voc2), idf2)
cos_next = np.append(np.asarray(W[:-1].multiply(W[1:]).sum(1)).ravel(), 0.0)
valid_pair = np.append(np.diff(ts) < 1800, False)
Qs, Ss = [], []
for h in H:
    q, s = set(), set()
    for st in sents(h["thought"]):
        (q if st.endswith("?") else s).update(voc[t] for t in toks(st) if t in voc)
    Qs.append(q); Ss.append(s - q)
print(f"thoughts {N}, vocab {len(voc)}; thoughts with ?-sentence tokens: {sum(1 for q in Qs if q)}")
rng = random.Random(7)
def maxcov(i, qset, K=None, T=None):
    if len(qset) < 1: return float("nan")
    j0 = i + 2
    j1 = min(N, i + 1 + K) if K else bisect.bisect_right(ts, ts[i] + T)
    if j1 <= j0: return float("nan")
    qv = sparse.csr_matrix((idf[list(qset)], (list(qset), [0] * len(qset))), shape=(len(voc), 1))
    cov = (B[j0:j1] @ qv).toarray().ravel() / idf[list(qset)].sum()
    rep = (W[j0:j1] @ W[i].T).toarray().ravel() > 0.8
    cov[rep] = 0
    return cov.max()
WINS = [("K10", dict(K=10)), ("K100", dict(K=100)), ("24h", dict(T=86400)), ("7d", dict(T=7 * 86400))]
for reg in ("pre", "post"):
    idx = [i for i in range(N - 2) if regime(ts[i]) == reg and valid_pair[i]]
    cs = np.array([cos_next[i] for i in idx]); p25, med = np.percentile(cs, 25), np.median(cs)
    ev = []
    for i in idx:
        qp = Qs[i] - set(R1[i + 1])
        if len(qp) >= 3 and ts[i + 1] - ts[i] < 1800: ev.append((i, qp))
    print(f"\n=== regime {reg}: consecutive pairs {len(idx)}, cos P25 {p25:.3f} median {med:.3f}; question events (>=3 tokens absent from next) {len(ev)}")
    for gname, sel in (("CHANGED subject (cos<=P25)", lambda i: cos_next[i] <= p25), ("CONTINUED (cos>=median)", lambda i: cos_next[i] >= med)):
        E = [(i, qp) for i, qp in ev if sel(i)]
        if len(E) < 30: print(gname, "n", len(E), "too few"); continue
        far = [e for e in ev]
        print(f"-- {gname}: n={len(E)}")
        for wn, kw in WINS:
            ob, ca, cb = [], [], []
            for i, qp in E:
                o = maxcov(i, qp, **kw)
                if np.isnan(o): continue
                for _ in range(20):
                    j, qj = rng.choice(far)
                    if abs(j - i) > 1000: break
                cq = qj - set(R1[i + 1]); a = maxcov(i, cq, **kw) if len(cq) >= 3 else float("nan")
                sp = list(Ss[i] - set(R1[i + 1]))
                b = maxcov(i, set(rng.sample(sp, len(qp))), **kw) if len(sp) >= len(qp) else float("nan")
                ob.append(o); ca.append(a); cb.append(b)
            ob, ca, cb = map(np.array, (ob, ca, cb))
            r = lambda x, th=.5: (x >= th).astype(float)
            m = ~np.isnan(ca); mb = ~np.isnan(cb)
            d = r(ob[m]) - r(ca[m]); lo, hi = boot_ci(d)
            db = r(ob[mb]) - r(cb[mb]); lob, hib = boot_ci(db) if mb.sum() > 20 else (np.nan, np.nan)
            print(f"  {wn:<5} n={len(ob):4d} resurface>=.5 {100*r(ob).mean():5.1f}% | vsA(far-q) {100*r(ca[m]).mean():5.1f}% diff {100*d.mean():+5.1f} [{100*lo:+.1f},{100*hi:+.1f}] n={m.sum()} | vsB(same-thought stmt) {100*r(cb[mb]).mean():5.1f}% diff {100*db.mean():+5.1f} [{100*lob:+.1f},{100*hib:+.1f}] n={mb.sum()} | vanish(<.34) {100*(ob<.34).mean():4.1f}%")
