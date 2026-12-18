import json, sys, random, collections
sys.stdout.reconfigure(encoding="utf-8")
path = sys.argv[1]
rows = [json.loads(l) for l in open(path, encoding="utf-8")]
ARMS = ["a", "b1", "b2", "c", "d", "e"]
MW = {"move", "world"}
def m_all(x): return bool(x["parsed"]) and (x["kind"] or "none") != "none"
def m_mw(x): return bool(x["parsed"]) and x["kind"] in MW
def m_ask(x): return bool(x["ask_q"].strip())
def m_int(x): return bool(x["intention"].strip())
METRICS = [("act_all", m_all), ("move+world", m_mw), ("ask", m_ask), ("intention", m_int)]
by = collections.defaultdict(list)
for x in rows: by[x["arm"]].append(x)
print("calls per arm:", {a: len(by[a]) for a in ARMS}, " parse ok:", {a: round(sum(x["parsed"] for x in by[a]) / max(1, len(by[a])), 3) for a in ARMS})
print("\nrate per arm (%)")
print("metric       " + "".join(f"{a:>8}" for a in ARMS))
for name, f in METRICS:
    print(f"{name:<13}" + "".join(f"{100 * sum(map(f, by[a])) / max(1, len(by[a])):8.1f}" for a in ARMS))
kinds = {a: collections.Counter((x["kind"] or "none") for x in by[a]) for a in ARMS}
print("\nkind counts:"); [print(" ", a, dict(kinds[a])) for a in ARMS]
# paired by prompt: per-prompt rate over reps, difference vs arm a, bootstrap over prompts
pis = sorted({x["pi"] for x in rows})
def per_prompt(arm, f):
    d = collections.defaultdict(list)
    for x in by[arm]: d[x["pi"]].append(f(x))
    return {p: sum(v) / len(v) for p, v in d.items()}
rng = random.Random(1)
print("\npaired difference vs arm a (percentage points), 95% bootstrap CI over prompts")
for name, f in METRICS[:2] + METRICS[2:3]:
    base = per_prompt("a", f)
    for arm in ARMS[1:]:
        o = per_prompt(arm, f); ps = [p for p in pis if p in base and p in o]
        diffs = [o[p] - base[p] for p in ps]
        bs = sorted(sum(rng.choice(diffs) for _ in diffs) / len(diffs) for _ in range(4000))
        print(f"  {name:<11} {arm:>2} - a: {100 * sum(diffs) / len(diffs):+6.1f}  [{100 * bs[100]:+.1f}, {100 * bs[3900]:+.1f}]  (n prompts {len(ps)})")
print("\nexample non-none acts (a / b2 / e):")
for arm in ("a", "b2", "e"):
    ex = [x for x in by[arm] if m_all(x)][:4]
    for x in ex: print(f"  {arm}: {x['kind']} | {x['object']}")
