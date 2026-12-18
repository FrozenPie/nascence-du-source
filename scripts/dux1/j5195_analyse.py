"""J-5195 step 3: per family and fe arm: n, mean P@10 / R@10 [95% bootstrap CI over questions] for A,B,D_hold,E_hold,T_time; paired D_hold-A, E_hold-A; word-share class mix."""
import json, random, collections
R = json.load(open("docs/lab/J-5195_data/results.json")); random.seed(5195)
M = ["A", "B", "D_hold", "E_hold", "T_time", "D_full"]
def ci(v):
    if len(v) < 5: return None
    bs = sorted(sum(random.choice(v) for _ in v) / len(v) for _ in range(2000)); return bs[50], bs[1949]
def f(v):
    mu = sum(v) / len(v); c = ci(v); return "%.2f" % mu + (" [%.2f,%.2f]" % c if c else "")
out = []
for fam in ("H", "DR", "DP", "CT", "OB", "OBL"):
    for fe in (1, 0):
        rows = [r for r in R if r["family"] == fam and r["fe"] == fe]
        if not rows: continue
        met = "P@10" if fam == "OBL" else "R@10"
        cls = collections.Counter(r["class"] for r in rows)
        out.append("\n%s fe=%d n=%d class=%s median n_truth=%d metric=%s" % (fam, fe, len(rows), dict(cls), sorted(r["n_truth"] for r in rows)[len(rows) // 2], met))
        out.append("  " + " | ".join("%s %s" % (m, f([r["m"][m][met] for r in rows])) for m in M))
        for m in ("D_hold", "E_hold"):
            d = [r["m"][m][met] - r["m"]["A"][met] for r in rows]
            out.append("  %s-A: %+.3f %s; better %d worse %d equal %d" % (m, sum(d) / len(d), ci(d) or "", sum(x > 1e-9 for x in d), sum(x < -1e-9 for x in d), sum(abs(x) <= 1e-9 for x in d)))
        out.append("  hit@10 A %.2f B %.2f D_hold %.2f E_hold %.2f" % tuple(sum(r["m"][m]["hit@10"] for r in rows) / len(rows) for m in ("A", "B", "D_hold", "E_hold")))
open("docs/lab/J-5195_data/tables.md", "w").write("\n".join(out)); print("\n".join(out))
