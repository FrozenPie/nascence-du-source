import json, glob, collections, math
D = r"C:\Nascence\docs\lab\J-3309"
S = collections.defaultdict(dict)
for f in glob.glob(D + r"\judge_pw_*_J-5093.jsonl"):
    for l in open(f, encoding="utf-8"):
        r = json.loads(l)
        if r["score"] is not None: S[(r["hub"], r["arm"], r["cycle_id"])][r["side"]] = r["score"]
def p(k, n): return sum(math.comb(n, i) for i in range(k, n + 1)) / 2 ** n if n else float("nan")
for hub in sorted({k[0] for k in S}):
    for arm in ("N", "A05", "A025"):
        d = [v["arm"] - v["plain"] for k, v in S.items() if k[0] == hub and k[1] == arm and len(v) == 2]
        w = sum(x > 0 for x in d); l = sum(x < 0 for x in d); t = len(d) - w - l
        print(hub, arm, "pairs", len(d), "arm>plain", w, "arm<plain", l, "tie", t, "mean diff", round(sum(d) / max(len(d), 1), 2), "one-sided p(win)", round(p(w, w + l), 3))
