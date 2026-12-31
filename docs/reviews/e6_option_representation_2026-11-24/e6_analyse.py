import json, sys, random, collections
sys.stdout.reconfigure(encoding="utf-8")
rows = [json.loads(l) for l in open(sys.argv[1], encoding="utf-8")]
ARMS = ["a", "k3", "kw"]; MW = {"move", "world"}; HANDS = {"draw", "code", "wrist"}
by = collections.defaultdict(list)
for x in rows: by[x["arm"]].append(x)
ARMS = [a for a in ARMS if by[a]]
rng = random.Random(3)
fs = {"any act": lambda x: bool(x["parsed"]) and (x["kind"] or "none") not in ("none", "wait"),
      "move+world": lambda x: x["kind"] in MW,
      "hands (draw/code/wrist)": lambda x: x["kind"] in HANDS,
      "wait": lambda x: x["kind"] == "wait",
      "ask": lambda x: bool(x["ask_q"].strip())}
def pp(arm, f):
    d = collections.defaultdict(list)
    for x in by[arm]: d[x["pi"]].append(f(x))
    return {p: sum(v) / len(v) for p, v in d.items()}
def ci(v):
    bs = sorted(100 * sum(rng.choice(v) for _ in v) / len(v) for _ in range(4000)); return 100 * sum(v) / len(v), bs[100], bs[3900]
print("calls/arm", {a: len(by[a]) for a in ARMS}, "parsed", {a: round(sum(x["parsed"] for x in by[a]) / max(1, len(by[a])), 3) for a in ARMS})
for name, f in fs.items():
    print(f"\n== {name}")
    base = pp("a", f)
    for arm in ARMS:
        o = pp(arm, f); pt, lo, hi = ci(list(o.values())); line = f"  {arm:>3}: {pt:5.1f}% [{lo:.1f},{hi:.1f}]"
        if arm != "a":
            d, dl, dh = ci([o[p] - base[p] for p in o if p in base]); line += f"   vs a: {d:+.1f} [{dl:+.1f},{dh:+.1f}]"
        print(line)
print("\nkind mix:")
for a in ARMS: print(" ", a, dict(collections.Counter((x["kind"] or "none") for x in by[a])))
print("\nk3 hand choices (object, intention):")
for x in by["k3"]:
    if x["kind"] in HANDS: print(" ", x["kind"], "|", (x["object"] or "")[:70], "|", (x["intention"] or "")[:70])
