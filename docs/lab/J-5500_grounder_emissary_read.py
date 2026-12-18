"""J-5500: read-only daily series around 2026-11-12 (grounder, emissary, hubs)."""
import json, datetime as dt, statistics as st, collections as c

def rows(name):
    with open(f"C:/Nascence/data/{name}.jsonl", encoding="utf-8", errors="replace") as h:
        for line in h:
            try:
                r = json.loads(line)
                yield r, dt.datetime.fromtimestamp(r["ts"])
            except Exception:
                continue

def inwin(t):
    return dt.datetime(2026, 11, 7) <= t < dt.datetime(2026, 11, 21)

med = lambda x: round(st.median(x), 1) if x else None

print("ground_outcome day n transport% ok_median_s transport_median_s")
g = c.defaultdict(list)
for r, t in rows("ground_outcome"):
    if inwin(t):
        g[t.date()].append(r)
for d, v in sorted(g.items()):
    tr = [r for r in v if r["outcome"] == "transport"]
    print(d, len(v), round(100 * len(tr) / len(v)), med([r["latency_s"] for r in v if r["outcome"] == "ok"]),
          med([r["latency_s"] for r in tr]))

print("deliberation_log day n by-kind")
k = c.defaultdict(c.Counter)
keys = set()
for r, t in rows("deliberation_log"):
    if inwin(t):
        keys.update(r)
        k[t.date()][str(r.get("source") or r.get("kind") or r.get("by") or "-")] += 1
for d, v in sorted(k.items()):
    print(d, sum(v.values()), dict(v.most_common(4)))
print(sorted(keys))

print("llm_latency node day n ok% median_ok_s | models")
L = c.defaultdict(list)
for r, t in rows("llm_latency"):
    if inwin(t) and str(r.get("node")) in ("11438", "11444", "11439", "11440", "11445", "11433"):
        L[(str(r["node"]), t.date())].append(r)
for (n, d), v in sorted(L.items()):
    ok = [r["s"] for r in v if r.get("ok")]
    print(n, d, len(v), round(100 * len(ok) / len(v)), med(ok), dict(c.Counter(r["model"] for r in v).most_common(2)),
          dict(c.Counter(str(r.get("by")).split(":")[0] for r in v).most_common(3)))
