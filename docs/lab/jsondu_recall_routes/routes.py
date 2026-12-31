"""J-4566: script-side recall routes over the .jsondu Phase 0 volumes. Lab only, read-only, no LLM, no core import.

Everything reads a COPY of the volumes folder (argument), through the projection (sqlite opened mode=ro) and the
raw memory volume for embeddings. Nothing here is wired into Du.
"""
import base64
import json
import os
import sqlite3
import time

import numpy as np
import scipy.sparse as sp
from scipy.sparse.csgraph import dijkstra

TYPED_COST = 1.0       # a stored typed relation (SUPPORTS, HYPOTHESIS_ABOUT, OBSERVATION_OF, PART_OF, ...)
MEMBER_COST = 2.0      # co-membership in a bracket: weaker than a typed relation


class Lab:
    def __init__(self, folder, exclude_by=()):
        self.folder = folder
        db = sqlite3.connect("file:%s?mode=ro" % os.path.join(folder, "projection.sqlite").replace("\\", "/"), uri=True)
        rows = db.execute("SELECT id, t, ts, volume FROM rec WHERE current=1").fetchall()
        self.ids = [r[0] for r in rows]
        self.ix = {rid: i for i, rid in enumerate(self.ids)}
        self.t = {r[0]: r[1] for r in rows}
        self.ts = np.array([r[2] if r[2] is not None else np.nan for r in rows])
        self.vol = {r[0]: r[3] for r in rows}
        n = len(self.ids)
        edges = db.execute("SELECT src, dst, t, by FROM edge").fetchall()
        edges = [e[:3] for e in edges if e[3] not in exclude_by]
        self.edges = []
        for s, d, t in edges:
            if s in self.ix and d in self.ix:
                self.edges.append((self.ix[s], self.ix[d], t))
        db.close()
        pair = {}                                              # dedupe: one undirected edge per pair, cheapest wins
        for s_, d_, t_ in self.edges:
            c_ = TYPED_COST if t_ != "MEMBER_OF" else MEMBER_COST
            k_ = (min(s_, d_), max(s_, d_))
            if k_ not in pair or c_ < pair[k_]:
                pair[k_] = c_
        r = [k_[0] for k_ in pair] + [k_[1] for k_ in pair]
        c = [k_[1] for k_ in pair] + [k_[0] for k_ in pair]
        cost = list(pair.values()) * 2
        self.A = sp.csr_matrix((np.ones(len(r)), (r, c)), shape=(n, n))
        deg = np.asarray(self.A.sum(axis=1)).ravel()
        self.deg = deg
        dinv = np.where(deg > 0, 1.0 / np.maximum(deg, 1), 0.0)
        self.P = sp.diags(dinv) @ self.A                       # row-stochastic transition matrix
        self.C = sp.csr_matrix((cost, (r, c)), shape=(n, n))
        self.etype = {}
        for s, d, t in self.edges:
            self.etype[(s, d)] = t
            self.etype[(d, s)] = t
        # temporal index: sorted array of (ts, node)
        ok = ~np.isnan(self.ts)
        order = np.argsort(self.ts[ok])
        self.t_nodes = np.nonzero(ok)[0][order]
        self.t_vals = self.ts[self.t_nodes]
        # embeddings: from the raw memory volume (EXPERIENCE bodies carry a base64 float32 vector)
        self.emb_nodes, vecs = [], []
        with open(os.path.join(folder, "memory.jsondu"), encoding="utf-8") as f:
            for line in f:
                if '"EXPERIENCE/1"' not in line[:300] or not line.startswith("{"):
                    continue
                rec = json.loads(line)
                e = rec["body"].get("embedding")
                if isinstance(e, dict) and "$b64" in e and rec["id"] in self.ix:
                    v = np.frombuffer(base64.b64decode(e["$b64"]), dtype=np.float32).astype(np.float64)
                    nv = np.linalg.norm(v)
                    if nv > 0:
                        self.emb_nodes.append(self.ix[rec["id"]])
                        vecs.append(v / nv)
        self.E = np.vstack(vecs) if vecs else np.zeros((0, 1))
        self.emb_pos = {n: i for i, n in enumerate(self.emb_nodes)}
        self.is_exp = np.array([self.t[i] == "EXPERIENCE/1" for i in self.ids])

    # ---- routes: each returns [(id, score)] best first, bounded by k ----
    def temporal(self, seed, radius=600.0, k=50):
        s = self.ix[seed]
        t0 = self.ts[s]
        lo = np.searchsorted(self.t_vals, t0 - radius)
        hi = np.searchsorted(self.t_vals, t0 + radius, side="right")
        cand = [n for n in self.t_nodes[lo:hi] if n != s]
        cand.sort(key=lambda n: abs(self.ts[n] - t0))
        return [(self.ids[n], 1.0 - abs(self.ts[n] - t0) / radius) for n in cand[:k]]

    def relational(self, seed, a=0.7, steps=3, k=50):
        s = self.ix[seed]
        v0 = np.zeros(len(self.ids))
        v0[s] = 1.0
        v = v0.copy()
        PT = self.P.T.tocsr()
        for _ in range(steps):
            v = a * (PT @ v) + (1 - a) * v0
        v[s] = 0.0
        nz = np.nonzero(v)[0]
        nz = nz[np.argsort(-v[nz])][:k]
        return [(self.ids[n], float(v[n])) for n in nz]

    def semantic(self, seed, k=50, n_example=3):
        """Query by example: the centroid of the n nearest-in-time experiences (the seed has no vector of its
        own and no model may be called). Leaks time proximity into the query, which is stated in the report."""
        if not len(self.E):
            return []
        s = self.ix[seed]
        t0 = self.ts[s]
        pos = [(abs(self.ts[n] - t0), i) for i, n in enumerate(self.emb_nodes) if not np.isnan(self.ts[n])]
        pos.sort()
        q = self.E[[i for _, i in pos[:n_example]]].mean(axis=0)
        q /= np.linalg.norm(q) + 1e-12
        sims = self.E @ q
        order = np.argsort(-sims)
        out = []
        for i in order:
            if self.emb_nodes[i] != s:
                out.append((self.ids[self.emb_nodes[i]], float(sims[i])))
            if len(out) == k:
                break
        return out

    def combined(self, seed, w=(1.0, 1.0, 1.0), k=50, pool=200):
        parts = [self.temporal(seed, k=pool), self.relational(seed, k=pool), self.semantic(seed, k=pool)]
        score = {}
        for wt, part in zip(w, parts):
            if wt == 0 or not part:
                continue
            mx = max(s for _, s in part) or 1.0
            lo = min(s for _, s in part)
            for rid, s in part:
                score[rid] = score.get(rid, 0.0) + wt * ((s - lo) / (mx - lo) if mx > lo else 1.0)
        return sorted(score.items(), key=lambda x: -x[1])[:k]

    def bridge(self, a, b):
        """Weighted shortest path between two records over stored relations. Returns None when unreachable."""
        ia, ib = self.ix[a], self.ix[b]
        dist, pred = dijkstra(self.C, directed=False, indices=ia, return_predecessors=True)
        if not np.isfinite(dist[ib]):
            return None
        path = [ib]
        while path[-1] != ia:
            path.append(int(pred[path[-1]]))
        path.reverse()
        types = [self.etype.get((path[i], path[i + 1]), "?") for i in range(len(path) - 1)]
        return {"cost": float(dist[ib]), "hops": len(path) - 1, "path": [self.ids[n] for n in path], "edge_types": types}


def timed(fn, reps=30):
    lat = []
    out = None
    for _ in range(reps):
        t = time.perf_counter()
        out = fn()
        lat.append((time.perf_counter() - t) * 1000.0)
    lat.sort()
    return out, {"p50_ms": round(lat[len(lat) // 2], 2), "p99_ms": round(lat[min(len(lat) - 1, int(len(lat) * 0.99))], 2)}
