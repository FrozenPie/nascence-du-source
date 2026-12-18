"""J-6169, theme v4 + merge. Offline, no model calls. Reuses J-5851_theme_subclusters.py (tree/build) and its vecs.npy.
Holds Du's memory ids in its outputs, no text. RULE FIXED BEFORE ANY RESULT WAS LOOKED AT (one run, no tuning):
  Take leaves biggest first (ties by id). A leaf is REPEAT of an already-kept leaf when
  |inter| / min(|a|,|b|) >= 0.5 (the F-7204 / review rule). Two variants, both fixed here:
    UNION: a repeat leaf's members join the kept leaf it overlaps most (merge; the repeat disappears)
    DROP : a repeat leaf is removed (the review's count: 30)
  Then spread (M.spread) over the 300, and repeatability: same 5 resample pairs as J-5851, the same rule applied to
  both sides' trees, kappa on shared memories. Compared with v4 unmerged (0.49) and v3 (0.81).
    python docs/lab/J-6169_merge_leaves.py run
"""
import importlib.util, json, os, random, sys
HERE = os.path.dirname(os.path.abspath(__file__))
_s = importlib.util.spec_from_file_location("j5851s", os.path.join(HERE, "J-5851_theme_subclusters.py"))
S = importlib.util.module_from_spec(_s); sys.modules["j5851s"] = S; _s.loader.exec_module(S)
M = S.M
HALF = 0.5

def merge(leaves, union):
    kept = []
    for l in sorted(leaves, key=lambda l: (-len(l["members"]), l["id"])):
        m = set(l["members"]); best, bf = None, 0.0
        for k in kept:
            f = len(m & k) / min(len(m), len(k))
            if f > bf: best, bf = k, f
        if best is not None and bf >= HALF:
            if union: best |= m
        else:
            kept.append(m)
    return [sorted(k) for k in kept]

def sp(groups, ids):
    s = M.spread(groups, ids)
    sz = sorted((len(g) for g in groups), reverse=True)
    s["sizes_top10"] = sz[:10]; s["leaves"] = len(groups)
    return s

def run():
    smp, info = M.sample(); V = M.vectors()
    byp = {p: [i["fid"] for i in smp[p]] for p in M.PERIODS}
    ids = [f for p in M.PERIODS for f in byp[p]]
    full = json.load(open(os.path.join(M.OUT, "v4_leaves.json"), encoding="utf-8"))
    res = {"rule": "half of smaller inside bigger kept", "input_leaves": len(full["leaves"])}
    for name, u in (("union", True), ("drop", False)):
        res[name] = sp(merge(full["leaves"], u), ids)
    rs = {"union": [], "drop": []}
    for k in range(5):
        a = set(random.Random(M.SEED * 10 + 2 * k).sample(ids, 240))
        b = set(random.Random(M.SEED * 10 + 2 * k + 1).sample(ids, 240))
        ga = S.build({p: [f for f in byp[p] if f in a] for p in M.PERIODS}, V)["leaves"]
        gb = S.build({p: [f for f in byp[p] if f in b] for p in M.PERIODS}, V)["leaves"]
        for name, u in (("union", True), ("drop", False)):
            rs[name].append(M.C.agree(merge(ga, u), merge(gb, u), sorted(a & b))["kappa"])
    for name in rs:
        res[name]["resample_kappa"] = {"values": rs[name], "mean": sum(rs[name]) / 5}
    M.save("J-6169_merged.json", res)
    print(json.dumps(res, indent=1, default=float))

if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8"); {"run": run}[sys.argv[1]]()
