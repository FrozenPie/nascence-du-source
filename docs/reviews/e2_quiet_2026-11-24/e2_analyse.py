import json, sys, random, collections
sys.stdout.reconfigure(encoding="utf-8")
rows = [json.loads(l) for l in open(sys.argv[1], encoding="utf-8")]
ARMS = ["a", "q1", "q2"]
MW = {"move", "world"}
f_all = lambda x: bool(x["parsed"]) and (x["kind"] or "none") != "none"
f_mw = lambda x: bool(x["parsed"]) and x["kind"] in MW
# pre-registered cutpoints (plan E2 decision rule): all-kinds / move+world
CUTS = {"all": [13.8, 19.4, 31.3, 53.6], "mw": [0.9, 1.6, 3.1, 27.5]}
NAMES = ["ALMOST NOTHING", "REDUCED", "CURRENT-LEVEL", "RAISED", "OLD-REGIME LEVEL"]
def band(v, cuts):
    return sum(v >= c for c in cuts)
by = collections.defaultdict(list)
for x in rows: by[x["arm"]].append(x)
print("calls/arm", {a: len(by[a]) for a in ARMS}, "parse ok", {a: round(sum(x["parsed"] for x in by[a]) / len(by[a]), 3) for a in ARMS})
rng = random.Random(3)
def per_prompt(arm, f):
    d = collections.defaultdict(list)
    for x in by[arm]: d[x["pi"]].append(f(x))
    return {p: sum(v) / len(v) for p, v in d.items()}
for key, f in (("all", f_all), ("mw", f_mw)):
    print(f"\n== {key}: cutpoints {CUTS[key]}")
    base = per_prompt("a", f)
    for arm in ARMS:
        o = per_prompt(arm, f); ps = sorted(o)
        vals = [o[p] for p in ps]
        bs = sorted(100 * sum(rng.choice(vals) for _ in vals) / len(vals) for _ in range(4000))
        lo, hi = bs[100], bs[3900]; pt = 100 * sum(vals) / len(vals)
        b_lo, b_hi = band(lo, CUTS[key]), band(hi, CUTS[key])
        verdict = NAMES[b_lo] if b_lo == b_hi else f"INDETERMINATE ({NAMES[b_lo]} .. {NAMES[b_hi]})"
        line = f"  {arm:>3}: {pt:5.1f}%  CI [{lo:.1f}, {hi:.1f}]  -> {verdict}"
        if arm != "a":
            dd = [o[p] - base[p] for p in ps if p in base]
            db = sorted(100 * sum(rng.choice(dd) for _ in dd) / len(dd) for _ in range(4000))
            line += f"   paired vs a: {100 * sum(dd) / len(dd):+.1f} [{db[100]:+.1f}, {db[3900]:+.1f}]"
        print(line)
print("\nkind mix (count of calls):")
for a in ARMS: print(" ", a, dict(collections.Counter((x["kind"] or "none") for x in by[a])))
print("ask rate %:", {a: round(100 * sum(bool(x["ask_q"].strip()) for x in by[a]) / len(by[a]), 1) for a in ARMS},
      " intention %:", {a: round(100 * sum(bool(x["intention"].strip()) for x in by[a]) / len(by[a]), 1) for a in ARMS})
