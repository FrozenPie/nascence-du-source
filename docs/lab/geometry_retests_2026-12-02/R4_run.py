"""R4 (J-5400): link distance against wording distance on R3's labelled pairs. Pre-registration:
R4_PREREGISTRATION.md (written first). No model call; store read mode=ro. Run: python R4_run.py <repo with data/>"""
from __future__ import annotations
import collections, json, random, sqlite3, sys
import numpy as np
from R3_run import P, PRIMARY, fit_clogit

REPO = sys.argv[1] if len(sys.argv) > 1 else "C:/Nascence"
MAXD = 6


def load():
    c = sqlite3.connect("file:%s/data/memory/nascence.db?mode=ro" % REPO, uri=True)
    flagged = {r[0] for r in c.execute("select edge_id from memory_edge_flags")}
    edges = [(("fragment", a), ("fragment", b), t, cr or 0, False) for a, b, t, cr in
             c.execute("select parent_id,child_id,link_type,created from memory_links")]
    edges += [((sk, s), (dk, d), t, cr or 0, i in flagged) for i, sk, s, dk, d, t, cr in c.execute(
        "select edge_id,src_kind,src_id,dst_kind,dst_id,edge_type,created from memory_edges")]
    c.close()
    return edges


def adjacency(edges):
    adj = collections.defaultdict(set)
    for a, b in edges:
        adj[a].add(b)
        adj[b].add(a)
    return adj


def reach(adj, start, targets):
    want, seen, front, out = set(targets), {start}, [start], {}
    for d in range(1, MAXD + 1):
        nxt = []
        for u in front:
            for v in adj.get(u, ()):
                if v not in seen:
                    seen.add(v)
                    nxt.append(v)
                    if v in want:
                        out[v] = d
        if len(out) == len(want) or not nxt:
            break
        front = nxt
    return [out.get(t, 0) for t in targets]


def distances(qs, edges, asof=False):
    """(nq, 3) hop counts, 0 = not reached. asof: only links that existed at the query's time."""
    order = sorted(range(len(qs)), key=lambda i: qs[i]["ts"])
    out = np.zeros((len(qs), 3), int)
    if not asof:
        adj = adjacency([(e[0], e[1]) for e in edges])
    else:
        es, adj, k = sorted(edges, key=lambda e: e[3]), collections.defaultdict(set), 0
    for i in order:
        if asof:
            while k < len(es) and es[k][3] <= qs[i]["ts"]:
                adj[es[k][0]].add(es[k][1])
                adj[es[k][1]].add(es[k][0])
                k += 1
        out[i] = reach(adj, ("fragment", qs[i]["q"]), [("fragment", m) for m in qs[i]["m"]])
    return out


def rewire(edges, seed):
    ends = [e[1] for e in edges]
    random.Random(seed).shuffle(ends)
    return [(e[0], b, e[2], e[3], e[4]) for e, b in zip(edges, ends)]


def hits(cols, train, Y):
    """Per held-out query: share of the two primary readers whose pick the fitted arm ranks first."""
    X = np.stack(cols, axis=2)
    tr = X[train].reshape(-1, X.shape[2])
    sd = tr.std(axis=0)
    X = (X - tr.mean(axis=0)) / np.where(sd > 0, sd, 1.0)
    w = fit_clogit(np.concatenate([X[train]] * len(Y)), np.concatenate([y[train] for y in Y]))
    pick = (X[~train] @ w).argmax(axis=1)
    return np.mean([pick == y[~train] for y in Y], axis=0), w


def compare(a, b):
    d = a - b
    rng = np.random.default_rng(42)
    bs = d[rng.integers(0, len(d), (2000, len(d)))].mean(axis=1)
    return {"points": round(100 * float(d.mean()), 2),
            "ci95": [round(100 * float(x), 2) for x in np.percentile(bs, [2.5, 97.5])]}


def main():
    pairs = collections.defaultdict(list)
    for l in open(P("R3_labelled_pairs.jsonl"), encoding="utf-8"):
        r = json.loads(l)
        pairs[r["qid"]].append(r)
    qs, sim, Y, train = [], [], [[] for _ in PRIMARY], []
    for qid in sorted(pairs):
        ps = pairs[qid]
        assert len(ps) == 3
        qs.append({"q": ps[0]["query_fragment_id"], "ts": ps[0]["query_ts"], "m": [p["memory_fragment_id"] for p in ps]})
        sim.append([p["features"]["semantic_sim"] for p in ps])
        train.append(ps[0]["split"] == "train")
        for n, rd in enumerate(PRIMARY):
            Y[n].append([i for i, p in enumerate(ps) if p["labels"][rd]["best"]][0])
    sim, train, Y = np.array(sim), np.array(train), [np.array(y) for y in Y]
    edges = load()
    clean = [e for e in edges if not e[4]]
    springs = [(e[0], e[1]) for e in clean if e[2] == "co_recalled_developing"]
    adj = adjacency([(e[0], e[1]) for e in clean])
    bad = sum(reach(adj, a, [b]) != [1] for a, b in springs if a != b)
    W, _ = hits([sim], train, Y)
    res = {"queries": len(qs), "heldout": int((~train).sum()), "edges": len(edges), "edges_unflagged": len(clean),
           "control": {"W_heldout": round(float(W.mean()), 3), "spring_edges": len(springs), "spring_not_at_1": bad},
           "arms": {}}
    feat = lambda D: np.where(D > 0, 1.0 / np.maximum(D, 1), 0.0)
    for name, es, asof, nrw in (("primary", clean, False, 20), ("with_flagged", edges, False, 20),
                                ("as_of_query", clean, True, 0)):
        D = distances(qs, es, asof)
        L = feat(D)
        WL, w = hits([sim, L], train, Y)
        vary = (L.max(axis=1) != L.min(axis=1))
        arm = {"pairs_reached": int((D > 0).sum()), "hop_counts": dict(sorted(collections.Counter(D[D > 0].tolist()).items())),
               "queries_vary": int(vary.sum()), "heldout_vary": int(vary[~train].sum()),
               "heldout_W": round(float(W.mean()), 4), "heldout_WL": round(float(WL.mean()), 4),
               "weights_sim_link": [round(float(x), 3) for x in w], "WL_minus_W": compare(WL, W)}
        if nrw:
            rs, reached = [], []
            for s in range(nrw):
                DR = distances(qs, rewire(es, s))
                rs.append(hits([sim, feat(DR)], train, Y)[0])
                reached.append(int((DR > 0).sum()))
                print(name, "rewire", s, "reached", reached[-1], flush=True)
            WR = np.mean(rs, axis=0)
            arm.update(heldout_WR=round(float(WR.mean()), 4), WL_minus_WR=compare(WL, WR),
                       rewired_pairs_reached_mean=float(np.mean(reached)))
        res["arms"][name] = arm
        if name == "primary":
            with open(P("R4_distances.jsonl"), "w", encoding="utf-8") as f:
                for i, q in enumerate(qs):
                    f.write(json.dumps({"qid": i, "query_fragment_id": q["q"], "memory_fragment_ids": q["m"],
                                        "hops": D[i].tolist()}) + "\n")
    json.dump(res, open(P("R4_result.json"), "w", encoding="utf-8"), indent=1)
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
