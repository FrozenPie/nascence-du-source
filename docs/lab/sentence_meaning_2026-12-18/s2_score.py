"""Counts from s2_pred_{S1,S2}_held.jsonl: old reader C against C2, per half and per act."""
import collections, json, sys
from pathlib import Path
from s2_reader import outcome
HERE = Path(__file__).resolve().parent
sys.stdout.reconfigure(encoding="utf-8")
for src in ("S2", "S1"):
    rows = [json.loads(l) for l in open(HERE / f"s2_pred_{src}_held.jsonl", encoding="utf-8")]
    print(f"== {src} held: {len(rows)} sentences, {sum(bool(r['gold']) for r in rows)} call for a hand")
    for k in ("old", "new"):
        for label, sub in (("all", rows), ("sure", [r for r in rows if not r["doubt"]])):
            c = collections.Counter(outcome(r["gold"], r[k]) for r in sub)
            print(k, label, {x: c[x] for x in ("right", "wrong", "missed", "false")})
    per = collections.defaultdict(collections.Counter)
    for r in rows:
        for k in ("old", "new"):
            o = outcome(r["gold"], r[k])
            # by the hand wanted (first gold); a false act by the hand used
            for a in (r[k] if o == "false" else r["gold"][:1]):
                per[a][f"{k} {o}"] += 1
        for a in r["gold"][:1]:
            per[a]["n"] += 1
    for a, c in sorted(per.items(), key=lambda x: -x[1]["n"]):
        print(f"  {a:10} n={c['n']:2} " + " | ".join(
            k + " " + "/".join(str(c[f"{k} {o}"]) for o in ("right", "wrong", "missed", "false")) for k in ("old", "new")))
    miss = [r for r in rows if not r["gold"]]
    print("unsure:", sum(r["unsure"] for r in rows), "of which a hand was wanted:", sum(r["unsure"] and bool(r["gold"]) for r in rows))
    for r in rows:
        for k in ("new",):
            if outcome(r["gold"], r[k]) in ("false", "wrong"):
                print("  ", outcome(r["gold"], r[k]), r["id"], r["gold"], r[k], r["sentence"][:100])
