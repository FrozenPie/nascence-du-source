"""J-5219 step 7: apply the two added gain rules of docs/lab/J-5219_data/PREREG.md to the j5211_analyse.py output and print one line per cell.
Usage: python j5219_rules.py SUMMARY_JSON FROZEN_JSON LEAKAGE_JSON OUT_JSON"""
import json, sys
sys.stdout.reconfigure(encoding="utf-8")
SM, FZ, LK, OUT = sys.argv[1:5]
S = json.load(open(SM, encoding="utf-8")); L = json.load(open(LK, encoding="utf-8"))["strata"]
NOT_INDEPENDENT = {"DR": "dreamt_from truth is embedding-recalled", "KP": "kept_from truth is a time rule"}
out = {}
for key, c in sorted(S.items()):
    fam, rel = key.split("|")
    why = NOT_INDEPENDENT.get(fam)
    if rel == "CH" and L[key]["rT_truth_share_reached_2hop"] >= 0.10:
        why = why or "chapter rT >= 0.10"
    row = {"n": c["n"], "verdict": c["verdict"], "no_gain_rule": why, "arms": {}}
    for arm, a in c["arms"].items():
        d = a["D_hold"]
        row["arms"][arm] = {"minus_a": d["R@10_minus_a"], "ci": d["ci"], "better": d["better"], "worse": d["worse"],
                            "gain": bool(a["gain_declared"] and not why)}
    out[key] = row
    for arm, a in row["arms"].items():
        print("%s %s n=%d %s %+.3f [%+.3f, %+.3f] %d/%d gain=%s%s" % (key, arm, row["n"], row["verdict"], a["minus_a"], a["ci"][0], a["ci"][1],
              a["better"], a["worse"], "YES" if a["gain"] else "no", " (%s)" % why if why else ""))
json.dump(out, open(OUT, "w"), indent=1)
