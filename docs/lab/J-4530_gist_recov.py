"""J-4530: gist recoverability, per-kind split, embedding retention, erasure test.
Offline, read-only on a data/backups snapshot. Usage: python J-4530_gist_recov.py <backup.db> [per_kind_n]
Extends F-5279 (lexical proxy) with embedding-based retention."""
import sqlite3, sys, re, random, json
import numpy as np
db = sys.argv[1]; N = int(sys.argv[2]) if len(sys.argv) > 2 else 150
random.seed(4530); rng = np.random.default_rng(4530)
c = sqlite3.connect('file:' + db + '?mode=ro', uri=True)
emb = lambda b: np.frombuffer(b, dtype=np.float32)
def unit(m): return m / (np.linalg.norm(m, axis=-1, keepdims=True) + 1e-9)
W = re.compile(r"[a-z']{4,}")
STOP = set("that this with from have were they their there which would about what when your into than then them been just like some more very also only over such does even much will".split())
words = lambda t: set(w for w in W.findall((t or '').lower()) if w not in STOP)
gists = c.execute("select fragment_id,kind,content,embedding from memory_fragments where origin='gist' and abstraction_level=1 and embedding is not null").fetchall()
G = {g[0]: (g[1], g[2], emb(g[3])) for g in gists}
gid = list(G); GE = unit(np.stack([G[i][2] for i in gid])); gidx = {g: i for i, g in enumerate(gid)}
# random fragment pool for gist->source rank
ids = [r[0] for r in c.execute("select fragment_id from memory_fragments where embedding is not null and origin not in ('gist') order by random() limit 8000")]
pool = unit(np.stack([emb(r[0]) for r in c.execute("select embedding from memory_fragments where fragment_id in (%s)" % ','.join('?' * len(ids)), ids)]))
res = {}
for kind in ('episodic', 'self', 'semantic'):
    ks = [g for g in gid if G[g][0] == kind]
    random.shuffle(ks); R = []
    for g in ks:
        rows = c.execute("select f.fragment_id,f.content,f.embedding,f.cold from memory_links l join memory_fragments f on f.fragment_id=l.child_id where l.parent_id=? and l.link_type='distilled_from' and f.embedding is not null", (g,)).fetchall()
        if len(rows) < 3: continue
        R.append((g, rows))
        if len(R) >= N: break
    out = dict(n_gists=len(R), n_src=0, cold=0, own_beats_rand=[], src_gist_rank=[], gist_src_rank=[], cos_own=[], cos_rand=[], lex_cov=[], lex_cov_cold=[], lex_cov_warm=[], erase={})
    er = {k: dict(rank_all=[], rank_rem=[], cov_rem=[], cov_drop=[], cos_rem=[], cos_drop=[]) for k in ('1', 'half', 'n-1')}
    for g, rows in R:
        ge = GE[gidx[g]]; gw = words(G[g][1])
        S = unit(np.stack([emb(r[2]) for r in rows])); cold = np.array([r[3] for r in rows]); n = len(rows)
        out['n_src'] += n; out['cold'] += int(cold.sum())
        cs = S @ GE.T  # sources x gists
        own = cs[:, gidx[g]]
        rnd = rng.choice(len(gid), 30, replace=False); rnd = rnd[rnd != gidx[g]]
        out['own_beats_rand'] += list((own[:, None] > cs[:, rnd]).mean(1))
        out['cos_own'] += list(own); out['cos_rand'] += list(cs[:, rnd].mean(1))
        out['src_gist_rank'] += list((cs > own[:, None]).sum(1) + 1)
        out['gist_src_rank'] += [int((pool @ s > ge @ s).sum() + 1) for s in S]
        for r in rows:
            sw = words(r[1]); cv = len(sw & gw) / max(1, len(sw)); out['lex_cov'].append(cv)
            (out['lex_cov_cold'] if r[3] else out['lex_cov_warm']).append(cv)
        # erasure: drop k, query gist by centroid of remaining sources; compare coverage/cos remaining vs dropped
        for key, k in (('1', 1), ('half', n // 2), ('n-1', n - 1)):
            if k < 1 or n - k < 1: continue
            for _ in range(3):
                d = rng.choice(n, k, replace=False); keep = np.setdiff1d(np.arange(n), d)
                full = unit(S.mean(0)); rem = unit(S[keep].mean(0))
                er[key]['rank_all'].append(int((GE @ full > GE[gidx[g]] @ full).sum() + 1))
                er[key]['rank_rem'].append(int((GE @ rem > GE[gidx[g]] @ rem).sum() + 1))
                er[key]['cos_rem'].append(float((S[keep] @ ge).mean())); er[key]['cos_drop'].append(float((S[d] @ ge).mean()))
                cvs = [len(words(rows[i][1]) & gw) / max(1, len(words(rows[i][1]))) for i in range(n)]
                er[key]['cov_rem'].append(float(np.mean([cvs[i] for i in keep]))); er[key]['cov_drop'].append(float(np.mean([cvs[i] for i in d])))
    P = lambda a: dict(p50=float(np.median(a)), mean=float(np.mean(a)), p90=float(np.percentile(a, 90))) if len(a) else None
    srr = np.array(out['src_gist_rank']); grr = np.array(out['gist_src_rank'])
    res[kind] = dict(n_gists=out['n_gists'], n_src=out['n_src'], cold_frac=round(out['cold'] / max(1, out['n_src']), 3),
        own_beats_random_gist=round(float(np.mean(out['own_beats_rand'])), 3), cos_own=P(out['cos_own']), cos_rand=P(out['cos_rand']),
        src_to_gist_rank=P(srr), src_gist_top1=round(float((srr == 1).mean()), 3), src_gist_top10=round(float((srr <= 10).mean()), 3),
        gist_to_src_rank_in_8000=P(grr), gist_src_top100=round(float((grr <= 100).mean()), 3),
        lex_cov=P(out['lex_cov']), lex_cov_cold=P(out['lex_cov_cold']), lex_cov_warm=P(out['lex_cov_warm']), n_warm_src=len(out['lex_cov_warm']),
        erasure={k: {m: P(v) for m, v in d.items()} for k, d in er.items()})
print(json.dumps(res, indent=1))
