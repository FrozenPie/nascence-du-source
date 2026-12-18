"""J-5178 step 3: tables from results.json (per method per class, bootstrap 95% CI over questions, only-D/E cases, D-hurts cases)."""
import json, random, collections
R = json.load(open("docs/lab/J-5178_data/results.json")); random.seed(5178)
M = ["A", "B", "D_hold", "D_full", "E_hold", "E_full", "T_time", "G_diffusion_hold", "G_bridge_hold"]
def ci(v):
    if len(v) < 2: return (None, None)
    bs = sorted(sum(random.choice(v) for _ in v) / len(v) for _ in range(2000)); return bs[50], bs[1949]
def agg(rows, m, met):
    v = [r["m"][m][met] for r in rows]; mu = sum(v) / len(v); lo, hi = ci(v); return mu, lo, hi
out = []
for cls in ("i", "ii"):
    rows = [r for r in R if r["class"] == cls]; out.append("\n### class %s (n=%d)\n| method | P@5 | P@10 | R@10 | R@20 | hit@10 |\n|---|---|---|---|---|---|" % (cls, len(rows)))
    for m in M:
        cells = []
        for met in ("P@5", "P@10", "R@10", "R@20", "hit@10"):
            mu, lo, hi = agg(rows, m, met); cells.append("%.2f [%.2f,%.2f]" % (mu, lo, hi))
        out.append("| %s | %s |" % (m, " | ".join(cells)))
    out.append("\npaired difference in R@10 (mean [95%% CI], questions where it differs from A):")
    for m in ("B", "D_hold", "D_full", "E_hold"):
        d = [r["m"][m]["R@10"] - r["m"]["A"]["R@10"] for r in rows]; lo, hi = ci(d)
        out.append("- %s - A: %+.3f [%+.3f, %+.3f]; better on %d, worse on %d, equal on %d" % (m, sum(d) / len(d), lo, hi, sum(x > 0 for x in d), sum(x < 0 for x in d), sum(x == 0 for x in d)))
# by family
out.append("\n### by family, R@10 (mean)\n| family | n | " + " | ".join(M[:6]) + " |\n|---|---|" + "---|" * 6)
for fam in sorted({r["family"] for r in R} - {"CTL"}):
    rows = [r for r in R if r["family"] == fam]
    out.append("| %s | %d | %s |" % (fam, len(rows), " | ".join("%.2f" % agg(rows, m, "R@10")[0] for m in M[:6])))
# controls
ct = [r for r in R if r["class"] == "iii"]
out.append("\n### controls (n=%d, no linked answer exists): fires = returns something under its own abstain rule" % len(ct))
for k in ("A", "B", "D_graph_hold", "D_graph_full", "D_time"):
    out.append("- %s fires on %d/%d" % (k, sum(r["fires"][k] for r in ct), len(ct)))
out.append("- B top-1 cosine on controls: mean %.2f, min %.2f, max %.2f" % (sum(r["fires"]["B_top1cos"] for r in ct) / len(ct), min(r["fires"]["B_top1cos"] for r in ct), max(r["fires"]["B_top1cos"] for r in ct)))
# only D/E, D hurts
body = [r for r in R if r["class"] in ("i", "ii")]
only = [r for r in body if r["m"]["A"]["hit@10"] == 0 and r["m"]["B"]["hit@10"] == 0 and (r["m"]["D_hold"]["hit@10"] or r["m"]["E_hold"]["hit@10"])]
onlyf = [r for r in body if r["m"]["A"]["hit@10"] == 0 and r["m"]["B"]["hit@10"] == 0 and (r["m"]["D_full"]["hit@10"] or r["m"]["E_full"]["hit@10"]) and r not in only]
out.append("\n### cases only D/E reach (A and B hit@10 = 0)\n- held-out graph (D_hold/E_hold): %d: %s" % (len(only), [(r["qid"], r["family"], round(r["m"]["D_hold"]["R@10"], 2)) for r in only]))
out.append("- only with the full graph (truth edges present): %d: %s" % (len(onlyf), [(r["qid"], r["family"], round(r["m"]["D_full"]["R@10"], 2)) for r in onlyf]))
hurt = [r for r in body if r["m"]["D_hold"]["R@10"] < r["m"]["A"]["R@10"] - 1e-9]
hurtE = [r for r in body if r["m"]["E_hold"]["R@10"] < max(r["m"]["A"]["R@10"], r["m"]["B"]["R@10"]) - 1e-9]
out.append("\n### D hurts\n- D_hold R@10 below A: %d of %d: %s" % (len(hurt), len(body), [(r["qid"], r["family"], round(r["m"]["A"]["R@10"], 2), round(r["m"]["D_hold"]["R@10"], 2)) for r in hurt]))
out.append("- E_hold R@10 below best of A,B: %d of %d: %s" % (len(hurtE), len(body), [(r["qid"], r["family"]) for r in hurtE]))
fam_cnt = collections.Counter((r["family"], r["class"]) for r in R); out.append("\ncounts: %s" % dict(fam_cnt))
open("docs/lab/J-5178_data/tables.md", "w").write("\n".join(out)); print("\n".join(out))
