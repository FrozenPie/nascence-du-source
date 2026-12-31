"""Events per claim: what the stored data says happened to it. Confidence is never stored; it is computed from these.

An event is an evidence memory (from the K1 proposals) or an outcome counter a home store already keeps. Evidence that
runs in a circle (the memory is a claim the claim itself leads back to, or the claim's own fragment) is kept in the
list marked `circ` so a rule can leave it out and the report can count it.
"""
from . import mirror, rules

STRONG = ("A", "B")


def _scc(nodes, edges):
    """Iterative Tarjan. Returns node -> component number."""
    index, low, on, stack, comp, out = {}, {}, set(), [], {}, 0
    for root in nodes:
        if root in index:
            continue
        work = [(root, iter(edges.get(root, ())))]
        index[root] = low[root] = len(index)
        stack.append(root)
        on.add(root)
        while work:
            v, it = work[-1]
            adv = False
            for w in it:
                if w not in index:
                    index[w] = low[w] = len(index)
                    stack.append(w)
                    on.add(w)
                    work.append((w, iter(edges.get(w, ()))))
                    adv = True
                    break
                if w in on:
                    low[v] = min(low[v], index[w])
            if adv:
                continue
            work.pop()
            if work:
                low[work[-1][0]] = min(low[work[-1][0]], low[v])
            if low[v] == index[v]:
                while True:
                    w = stack.pop()
                    on.discard(w)
                    comp[w] = out
                    if w == v:
                        break
                out += 1
    return comp


def outcome_events(c):
    """(positive, negative, ts) the home store's counters give. No per-event time is kept by the home, so one ts."""
    s, k = c["signals"], c["kind"]
    if k == "procedure":
        return int(s.get("successes") or 0), int(s.get("failures") or 0) + int(s.get("docks") or 0), s.get("last_reinforced") or c.get("ts")
    if k == "capability_belief":
        return int(s.get("positive") or 0), int(s.get("negative") or 0), s.get("last_tested") or c.get("ts")
    if k == "guidance_belief":
        return max(0, int(s.get("corroboration_count") or 0) - 1), int(s.get("conflict_count") or 0), s.get("last_ts") or c.get("ts")
    return 0, 0, c.get("ts")


def build(claims, props, frags):
    """claim id -> {"ev": [ {m, ts, origin, cls, circ, chain} ... ], "pos", "neg", "out_ts", "circular_n"}."""
    frag_claim = {c["_fragment_id"]: c["id"] for c in claims if "_fragment_id" in c}
    ev = {}
    for key, props_ in props.items():
        if key[0] != rules.EVIDENCE or key[2] != "memfrag":
            continue
        cls = min((r["cls"] for r, _ in props_), key="ABC".index)
        t, o = frags.get(key[3], (None, None))
        ev.setdefault(key[1], []).append({"m": key[3], "ts": t, "origin": o, "cls": cls,
                                          "rules": sorted(r["name"] for r, _ in props_)})
    edges = {}
    for cid, lst in ev.items():
        for e in lst:
            other = frag_claim.get(e["m"])
            if other:
                edges.setdefault(cid, set()).add(other)
    nodes = sorted(set(edges) | {w for s in edges.values() for w in s})
    comp = _scc(nodes, edges) if nodes else {}
    out = {}
    for c in claims:
        cid = c["id"]
        lst = ev.get(cid, [])
        circ_n = 0
        for e in lst:
            other = frag_claim.get(e["m"])
            e["chain"] = bool(other)
            e["circ"] = bool(other) and (other == cid or (cid in comp and other in comp and comp[cid] == comp[other]))
            circ_n += e["circ"]
        if c.get("_fragment_id") is not None:
            for e in lst:
                if e["m"] == c["_fragment_id"]:
                    e["circ"] = True
        pos, neg, ots = outcome_events(c)
        out[cid] = {"ev": sorted(lst, key=lambda e: (e["ts"] is None, e["ts"] or 0, e["m"])), "pos": pos, "neg": neg,
                    "out_ts": ots, "circular_n": sum(1 for e in lst if e["circ"])}
    return out
