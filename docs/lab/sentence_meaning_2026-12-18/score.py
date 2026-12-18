import json, sys
from common import load, HERE
sys.stdout.reconfigure(encoding="utf-8")
rows = load()
P = {n: {json.loads(l)["id"]: json.loads(l) for l in open(HERE / f"pred_{n}.jsonl", encoding="utf-8")} for n in "ABCD"}

def score(n, split, sure_only=False):
    R = [r for r in rows if r["split"] == split and not (sure_only and r["gold"]["doubt"])]
    pos = [r for r in R if r["gold"]["act"]]
    acted = lambda r: P[n][r["id"]]["acts"]
    hit = [r for r in pos if set(acted(r)) & set(r["gold"]["act"])]
    wrong = [r for r in pos if acted(r) and r not in hit]
    false = [r for r in R if not r["gold"]["act"] and acted(r)]
    neg = [r for r in R if r["gold"]["neg"]]
    nonlook = [r for r in pos if "look" not in r["gold"]["act"]]
    return dict(n=len(R), pos=len(pos), right=len(hit), wrong=len(wrong), missed=len(pos) - len(hit) - len(wrong),
                false=len(false), neg=len(neg), negfalse=sum(r in false for r in neg),
                nonlook=f"{sum(r in hit for r in nonlook)}/{len(nonlook)}",
                ms=1000 * sum(P[n][r["id"]]["secs"] for r in R) / len(R), _false=false, _missed=[r for r in pos if r not in hit])

for split, sure in (("held", False), ("held", True), ("dev", False)):
    if split == "dev":
        print("DEV (B, C tuned here; D not run)")
    print(f"== {split}{' sure labels only' if sure else ''}")
    for n in "ABCD":
        if split == "dev" and n == "D":
            continue
        s = score(n, split, sure)
        print(n, {k: (round(v, 1) if k == "ms" else v) for k, v in s.items() if k[0] != "_"})
held = [r for r in rows if r["split"] == "held"]
print("held negated:", sum(r["gold"]["neg"] for r in held), "neg stratum:", sum(r["stratum"] == "neg" for r in held),
      "false acts in neg stratum:", {n: sum(bool(P[n][r["id"]]["acts"]) for r in held if r["stratum"] == "neg" and not r["gold"]["act"]) for n in "ABCD"})
print("held strata positives:", {k: sum(bool(r["gold"]["act"]) for r in held if r["stratum"] == k) for k in ("random", "frame", "neg", "past")})
print("C unsure held:", sum(P["C"][r["id"]]["unsure"] for r in held))
for n in "CD":
    m = {"D": "doing", "M": "means", "R": "remembers", "Q": "asks", "P": "reports", "I": "imagines", "X": "refuses"}
    ok = sum((P[n][r["id"]]["purpose"] in (r["gold"]["purpose"], m[r["gold"]["purpose"]])) for r in held)
    print(n, "purpose right", ok, "/", len(held))
for n in "ABCD":
    s = score(n, "held")
    print(f"\n-- {n} FALSE (first 14)")
    for r in s["_false"][:14]:
        print(f"  #{r['id']} {P[n][r['id']]['acts']} {r['text'][:170]}")
    print(f"-- {n} MISSED (ids) ", [(r["id"], r["gold"]["act"][0]) for r in s["_missed"]])
