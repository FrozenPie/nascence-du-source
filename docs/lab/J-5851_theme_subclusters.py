"""J-5851 follow-up, theme test v4 (founder: "Yes, split them again"). Offline, no model calls, numpy/scipy only.
Reuses docs/lab/J-5851_data/vecs.npy (Du's MiniLM vectors, saved by J-5851 embed). Holds Du's text in its outputs: never commit data.

RULES, all fixed here before any result was looked at (one run, no tuning):
  Start: the v3 clusters (J-5851 process, unchanged: CUT .45, MEMBER .45, MATCH .60, MERGE .80, SPLIT .60) over the 300.
  BIG       40   a cluster with MORE than this many memories is re-clustered INSIDE (members only, meaning only)
  SUB_CUTS  (0.55, 0.65, 0.75)  average-linkage cosine cut used at depth 1, 2, 3 (stricter each level)
  SUB_MIN   3    a part with fewer memories is not a sub-cluster; its memories stay "loose" in the parent (not leaves)
  DEPTH     3    recursion stops here; a cluster still > BIG at depth 3 stays as a leaf (reported)
  Membership inside a split is hard (each member goes to the part it was cut into); v3 top clusters overlap, so leaves overlap.
  Leaves = clusters not split further. Unplaced = memory in no leaf.
  Repeatability: 5 pairs of random 80% samples (same draws as J-5851 report), v3 process + this tree re-run on each, kappa
  (j5843.agree) on the shared memories, leaves as groups.
  Fate persist/new/fade: tree built on memories seen up to each period; a leaf of period p PERSISTS if its centroid has
  cosine >= MATCH (.60) with a leaf of the previous period, else NEW; a previous leaf matched by none FADES.
  Hand sample: 6 members (random, seed fixed) of each of the 5 biggest leaves at depth >= 1, whole text.
    python docs/lab/J-5851_theme_subclusters.py run
"""
import collections, importlib.util, json, os, random, sys

HERE = os.path.dirname(os.path.abspath(__file__))
_s = importlib.util.spec_from_file_location("j5851", os.path.join(HERE, "J-5851_theme_meaning.py"))
M = importlib.util.module_from_spec(_s)
sys.modules["j5851"] = M
_s.loader.exec_module(M)
C = M.C
OUT = M.OUT
BIG, SUB_CUTS, SUB_MIN, DEPTH, MATCH, SEED = 40, (0.55, 0.65, 0.75), 3, 3, 0.60, 5844


def split(members, V, depth, tag, out):
    """Append leaves (dict) for this cluster; recurse into parts when > BIG."""
    if len(members) <= BIG or depth >= DEPTH:
        out["leaves"].append({"id": tag, "depth": depth, "members": sorted(members), "oversize": len(members) > BIG})
        return
    parts = [p for p in M.cut(members, V, SUB_CUTS[depth]) if len(p) >= SUB_MIN]
    inparts = {f for p in parts for f in p}
    out["loose"] += [f for f in members if f not in inparts]
    if not parts:
        out["leaves"].append({"id": tag, "depth": depth, "members": sorted(members), "oversize": True})
        return
    for k, p in enumerate(parts):
        split(p, V, depth + 1, "%s.%d" % (tag, k + 1), out)


def tree(top, V):
    out = {"leaves": [], "loose": []}
    for c, ms in top.items():
        split(ms, V, 0, c, out)
    seen, uniq = set(), []
    for l in out["leaves"]:                       # leaves with identical members count once
        key = tuple(l["members"])
        if key not in seen:
            seen.add(key)
            uniq.append(l)
    out["leaves"] = uniq
    return out


def build(order, V):
    return tree(M.process(order, V)["final"], V)


def stats(leaves, ids):
    g = [l["members"] for l in leaves]
    s = M.spread(g, ids)
    sizes = sorted((len(l["members"]) for l in leaves), reverse=True)
    s["sizes_top10"] = sizes[:10]
    s["median_size"] = sizes[len(sizes) // 2] if sizes else 0
    s["leaves"] = len(leaves)
    s["oversize_leaves"] = sum(1 for l in leaves if l["oversize"])
    s["depth_counts"] = dict(collections.Counter(l["depth"] for l in leaves))
    return s


def run():
    smp, info = M.sample()
    V = M.vectors()
    byp = {p: [i["fid"] for i in smp[p]] for p in M.PERIODS}
    ids = [f for p in M.PERIODS for f in byp[p]]
    order = M.orders(smp, "A")
    top = M.process(order, V)["final"]
    full = tree(top, V)
    res = {"rules": {"BIG": BIG, "SUB_CUTS": SUB_CUTS, "SUB_MIN": SUB_MIN, "DEPTH": DEPTH},
           "v3_top": M.spread(list(top.values()), ids), "v3_clusters": len(top),
           "v4": stats(full["leaves"], ids), "loose_in_parent": len(set(full["loose"]))}
    rs = []
    for k in range(5):
        a = set(random.Random(M.SEED * 10 + 2 * k).sample(ids, 240))
        b = set(random.Random(M.SEED * 10 + 2 * k + 1).sample(ids, 240))
        ga = build({p: [f for f in byp[p] if f in a] for p in M.PERIODS}, V)["leaves"]
        gb = build({p: [f for f in byp[p] if f in b] for p in M.PERIODS}, V)["leaves"]
        rs.append(M.C.agree([l["members"] for l in ga], [l["members"] for l in gb], sorted(a & b))["kappa"])
    res["resample_kappa"] = {"values": rs, "mean": sum(rs) / len(rs)}
    # fate across periods, cumulative trees
    prev, fate, seen = None, {}, []
    for p in M.PERIODS:
        seen += byp[p]
        lv = build({q: [f for f in byp[q] if f in set(seen)] for q in M.PERIODS}, V)["leaves"]
        cen = [M.centroid(l["members"], V) for l in lv]
        if prev is None:
            fate[p] = {"new": len(lv), "persist": 0, "fade": 0, "leaves": len(lv)}
        else:
            used, per = set(), 0
            for c in cen:
                j = max(range(len(prev[1])), key=lambda j: M.cos(c, prev[1][j]), default=None)
                if j is not None and M.cos(c, prev[1][j]) >= MATCH:
                    per += 1
                    used.add(j)
            fate[p] = {"persist": per, "new": len(lv) - per, "fade": len(prev[1]) - len(used), "leaves": len(lv)}
        prev = (lv, cen)
    res["fate"] = fate
    M.save("v4_stats.json", res)
    M.save("v4_leaves.json", full)
    rnd = random.Random(SEED)
    subs = sorted([l for l in full["leaves"] if l["depth"] >= 1], key=lambda l: -len(l["members"]))[:5]
    with open(os.path.join(OUT, "v4_for_reading.md"), "w", encoding="utf-8") as f:
        for l in subs:
            f.write("\n### %s (%d members, depth %d)\n" % (l["id"], len(l["members"]), l["depth"]))
            for x in rnd.sample(l["members"], min(6, len(l["members"]))):
                f.write("- [%s %s] %s\n" % (info[x]["origin"], x, " ".join(info[x]["text"].split())))
    print(json.dumps(res, indent=1, default=float))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    {"run": run}[sys.argv[1]]()
