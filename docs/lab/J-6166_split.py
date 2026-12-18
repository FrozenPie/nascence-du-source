"""J-6166: split J-3450 gemma26 results at fire_ts 2026-11-28 (local). Bar fixed before reading: linked = score>=4;
judge counts only if own>=80% and mism<=15% (all rows); post-11-28 on-topic = real linked share > shuf share by paired
exact sign test p<0.05. Pre-rewrite rows reported for contrast only."""
import json, datetime, sys
sys.path.insert(0, "scripts")
from doubt_seed_topic_judge_J3450 import jl, LIVE, RES, wilson, sign_p, ARMS
cut = datetime.datetime(2026, 11, 28).timestamp()
ft = {r["cycle_id"]: r["fire_ts"] for r in jl(LIVE / "logs" / "doubt_seed_shadow.jsonl") if r.get("kind") == "would_seed"}
by = {}
for d in jl(RES):
    if d["judge"] == "gemma26":
        by.setdefault(d["cycle_id"], {})[d["arm"]] = d
full = [(c, v) for c, v in by.items() if all(a in v and v[a]["score"] is not None for a in ARMS)]
out = {"rows_scored": len(full)}
for name, keep in (("all", lambda t: True), ("post_1128", lambda t: t >= cut), ("pre_1128", lambda t: t < cut)):
    sub = [v for c, v in full if keep(ft[c])]
    if not sub: continue
    g = {"n": len(sub)}
    for a in ARMS:
        k = sum(v[a]["score"] >= 4 for v in sub)
        g[a] = {"linked": k, "share": round(k / len(sub), 3), "ci95": wilson(k, len(sub)),
                "mean": round(sum(v[a]["score"] for v in sub) / len(sub), 2)}
    up = sum(v["real"]["score"] >= 4 > v["shuf"]["score"] for v in sub)
    dn = sum(v["shuf"]["score"] >= 4 > v["real"]["score"] for v in sub)
    g["real_vs_shuf"] = {"real_only": up, "shuf_only": dn, "sign_p": round(sign_p(up, dn), 5)}
    g["mean_diff_real_minus_shuf"] = round(sum(v["real"]["score"] - v["shuf"]["score"] for v in sub) / len(sub), 3)
    out[name] = g
out["controls_pass"] = out["all"]["own"]["share"] >= .8 and out["all"]["mism"]["share"] <= .15
p = "docs/lab/J-6166_data"
import os; os.makedirs(p, exist_ok=True)
json.dump(out, open(p + "/split_summary.json", "w"), indent=1)
print(json.dumps(out, indent=1))
