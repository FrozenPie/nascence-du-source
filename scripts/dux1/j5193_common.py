"""J-5193 shared route code: the j5178_run / j5183_eval D route (time + diffusion + bridge) with typed edges. Lab, read-only, no core import."""
import collections, os, sys
sys.path.insert(0, os.path.dirname(__file__))
import numpy as np, scipy.sparse as sp
from scipy.sparse.csgraph import dijkstra
RADIUS = 3600.0; POOL = 200
DREAM = lambda s, d: any(x.startswith(("dream:", "br:part_of:dream")) for x in (s, d))
FAM_DROP = {"H": lambda s, d, t, b: t == "SUPPORTS", "DR": lambda s, d, t, b: DREAM(s, d), "DP": lambda s, d, t, b: DREAM(s, d),
            "OB": lambda s, d, t, b: t in ("OBSERVATION_OF", "SAME_IN", "DISPUTED"),
            "HO": lambda s, d, t, b: t in ("OBSERVATION_OF", "HYPOTHESIS_ABOUT", "SAME_IN", "DISPUTED"),
            "CT": lambda s, d, t, b: t in ("CORRESPONDENCE_WITH", "WROTE_TO", "RECEIVED_FROM"),
            "OK": lambda s, d, t, b: t in ("OBSERVATION_OF", "SAME_IN", "DISPUTED"),
            "SU": lambda s, d, t, b: t == "SUPERSEDES", "CTL": lambda s, d, t, b: False}


class Graph:
    def __init__(self, edges, drop=None):
        pair = {}; self.typ = {}
        for s, d, t, b in edges:
            if drop and drop(s, d, t, b): continue
            cost = 2.0 if t == "MEMBER_OF" else 1.0
            k = (min(s, d), max(s, d))
            if k not in pair or cost < pair[k]: pair[k] = cost
            self.typ.setdefault(k, set()).add(t)
        self.nodes = sorted({x for k in pair for x in k}); self.ix = {n: i for i, n in enumerate(self.nodes)}
        r = [self.ix[k[0]] for k in pair] + [self.ix[k[1]] for k in pair]; cc = [self.ix[k[1]] for k in pair] + [self.ix[k[0]] for k in pair]
        n = len(self.nodes); w = list(pair.values()) * 2
        A = sp.csr_matrix((np.ones(len(r)), (r, cc)), shape=(n, n)); deg = np.asarray(A.sum(1)).ravel()
        self.deg = deg
        self.PT = (sp.diags(np.where(deg > 0, 1 / np.maximum(deg, 1), 0)) @ A).T.tocsr(); self.C = sp.csr_matrix((w, (r, cc)), shape=(n, n))


class Routes:
    def __init__(self, corpus):
        self.c = corpus
        tsl = sorted((corpus.ts[i], i) for i in corpus.ids if corpus.ts.get(i) is not None)
        self.tsl = tsl; self.tv = np.array([x[0] for x in tsl])

    def time(self, qid, ct):
        t0 = self.c.ts.get(qid)
        if t0 is None: return []
        lo, hi = np.searchsorted(self.tv, t0 - RADIUS), np.searchsorted(self.tv, t0 + RADIUS, side="right")
        out = [(i, 1 - abs(t - t0) / RADIUS) for t, i in self.tsl[lo:hi] if i != qid and self.c.typ[i] == ct]
        return sorted(out, key=lambda x: (-x[1], x[0]))[:POOL]

    def graph(self, g, qid, ct):
        s = g.ix.get(qid)
        if s is None: return [], [], None
        v0 = np.zeros(len(g.nodes)); v0[s] = 1; v = v0.copy()
        for _ in range(3): v = 0.7 * (g.PT @ v) + 0.3 * v0
        v[s] = 0; dif = [(g.nodes[k], float(v[k])) for k in np.nonzero(v)[0] if self.c.typ.get(g.nodes[k]) == ct]
        dist, pred = dijkstra(g.C, directed=False, indices=s, limit=6.0, return_predecessors=True)
        br = [(g.nodes[k], 1 / (1 + dist[k])) for k in np.nonzero(np.isfinite(dist))[0] if k != s and self.c.typ.get(g.nodes[k]) == ct]
        srt = lambda L: sorted(L, key=lambda x: (-x[1], x[0]))[:POOL]
        return srt(dif), srt(br), (dist, pred)

    def path(self, g, aid, dp):
        """edge-type sequence of the weighted shortest path q -> a, or None"""
        if dp is None or aid not in g.ix: return None
        dist, pred = dp; k = g.ix[aid]
        if not np.isfinite(dist[k]): return None
        nodes = [k]
        while pred[nodes[-1]] >= 0: nodes.append(int(pred[nodes[-1]]))
        nodes = nodes[::-1]; out = []
        for a, b in zip(nodes, nodes[1:]):
            na, nb = g.nodes[a], g.nodes[b]
            out.append("/".join(sorted(g.typ[(min(na, nb), max(na, nb))])))
        return {"cost": float(dist[k]), "types": out}

    def D(self, g, qid, ct):
        dif, br, dp = self.graph(g, qid, ct)
        parts = [self.time(qid, ct), dif, br]; sc = collections.defaultdict(float)
        for p in parts:
            if not p: continue
            hi, lo = max(s for _, s in p), min(s for _, s in p)
            for i, s in p: sc[i] += (s - lo) / (hi - lo) if hi > lo else 1.0
        return sorted(sc.items(), key=lambda x: (-x[1], x[0])), dif, br, dp
