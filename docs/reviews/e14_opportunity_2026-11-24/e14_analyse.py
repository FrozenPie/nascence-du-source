import json, sys, random, collections, re
sys.stdout.reconfigure(encoding="utf-8")
rows = [json.loads(l) for l in open(sys.argv[1], encoding="utf-8")]
ARMS = ["a", "n", "l1", "l3", "q2", "g"]
BASE = {"n": "a", "l1": "a", "l3": "a", "g": "q2", "q2": "a"}
MW = {"move", "world"}
f_all = lambda x: bool(x["parsed"]) and (x["kind"] or "none") != "none"
f_mw = lambda x: bool(x["parsed"]) and x["kind"] in MW
f_ask = lambda x: bool(x["parsed"]) and bool(x["ask_q"].strip())
f_par = lambda x: bool(x["parsed"])
by = collections.defaultdict(list)
for x in rows: by[x["arm"]].append(x)
print("calls/arm", {a: len(by[a]) for a in ARMS})
rng = random.Random(3)

def per_prompt(arm, f, keep=None):
    d = collections.defaultdict(list)
    for x in by[arm]:
        if keep is None or x["pi"] in keep: d[x["pi"]].append(f(x))
    return {p: sum(v) / len(v) for p, v in d.items()}

def ci(vals):
    bs = sorted(100 * sum(rng.choice(vals) for _ in vals) / len(vals) for _ in range(4000))
    return 100 * sum(vals) / len(vals), bs[100], bs[3900]

def paired(arm, base, f, keep=None):
    o, b = per_prompt(arm, f, keep), per_prompt(base, f, keep)
    dd = [o[p] - b[p] for p in o if p in b]
    return ci(dd)

metrics = (("all-kinds", f_all), ("move+world", f_mw), ("ask", f_ask), ("parsed", f_par))
for name, f in metrics:
    print(f"\n== {name}")
    for arm in ARMS:
        pt, lo, hi = ci(list(per_prompt(arm, f).values()))
        line = f"  {arm:>3}: {pt:5.1f}% [{lo:.1f},{hi:.1f}]"
        if arm in BASE and arm != "a":
            d, dl, dh = paired(arm, BASE[arm], f)
            line += f"   vs {BASE[arm]}: {d:+.1f} [{dl:+.1f},{dh:+.1f}]"
        print(line)
print("\nkind mix:")
for a in ARMS: print(" ", a, dict(collections.Counter((x["kind"] or "none") for x in by[a])))

# rule 4: l3 vs l1
print("\nl3 vs l1:")
for name, f in metrics:
    d, dl, dh = paired("l3", "l1", f); print(f"  {name}: {d:+.1f} [{dl:+.1f},{dh:+.1f}]")

# lexical overlap of act objects with loop line (descriptive)
W = re.compile(r"[a-z]{5,}")
for arm in ("l1", "l3", "g"):
    acts = [x for x in by[arm] if f_all(x) and x.get("loop_line")]
    hit = sum(bool(set(W.findall(((x["object"] or "") + " " + (x["intention"] or "")).lower())) & set(W.findall(x["loop_line"].lower()))) for x in acts)
    print(f"{arm}: acts {len(acts)}, object/intention shares a 5+ letter word with its loop line: {hit}")

# by loop-state source, l1 vs a on all-kinds
src = {}
for x in by["l1"]: src[x["pi"]] = x.get("meta_src")
for s in sorted(set(src.values()) - {None}):
    keep = {p for p, v in src.items() if v == s}
    d, dl, dh = paired("l1", "a", f_all, keep)
    print(f"source {s} (n={len(keep)}): l1 vs a all-kinds {d:+.1f} [{dl:+.1f},{dh:+.1f}]")
