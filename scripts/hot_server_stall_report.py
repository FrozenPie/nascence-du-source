"""J-6494: read-only report. Stalls of the hot llama-server around a call: the gap between a request being posted with
the slot idle and get_available, between get_available and launch (prompt cache), and between the total-time line and
the release. Tasks are joined to data/llm_latency.jsonl by their token counts and timings, which also gives the wall
clock; machine load comes from the tick-cost lines of data/nascence.log.

    python scripts/hot_server_stall_report.py [DATA_DIR] [--sampler DIR]

--sampler DIR (J-6588): after the summary, print the scripts/hot_stall_sampler.py rows around every release or pick
gap over 5 s that falls inside the sampled window.

Prints a summary; writes nothing. No model or server is contacted."""
import bisect, json, os, re, sys, time
from collections import Counter, defaultdict
from statistics import median
SAMPLER = None
if "--sampler" in sys.argv:
    _i = sys.argv.index("--sampler"); SAMPLER = sys.argv[_i + 1]; del sys.argv[_i:_i + 2]
D = (sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")).rstrip("/\\") + "/"
TS = re.compile(r"^(\d+)\.(\d\d)\.(\d\d\d)\.(\d\d\d) (\w) (\w+)\s+(\S+?):? (.*)$")
def rel(m): return int(m[1]) * 60 + int(m[2]) + int(m[3]) / 1e3 + int(m[4]) / 1e6

def parse_server():
    segs, cur, t = [], None, None
    last = -1.0
    seg = []
    with open(D + "server_hot_llama.err.log", encoding="utf-8", errors="replace") as f:
        for ln, line in enumerate(f, 1):
            m = TS.match(line)
            if not m:
                continue
            x = rel(m)
            if "llama_server: initializing" in line or x < last - 120:
                if seg: segs.append(seg)
                seg, cur = [], None
            last = x
            kind, rest = m[7], m[8]
            if kind.startswith("get_availabl"):
                cur = {"ga": x, "sel": "LCP" if "LCP" in rest else "LRU", "alloc": [], "ln": ln}
                fk = re.search(r"f_keep = ([\d.]+)", rest)
                cur["f_keep"] = float(fk[1]) if fk else None
            elif kind == "alloc" and cur is not None and "la" not in cur:
                s = re.search(r"size = ([\d.]+) MiB", rest)
                if s: cur["alloc"].append(float(s[1]))
            elif kind.startswith("launch_slot") and cur is not None:
                cur["la"] = x
                cur["task"] = int(re.search(r"task (\d+)", rest)[1])
            elif kind == "print_timing" and cur is not None:
                if "prompt eval time" in rest:
                    g = re.search(r"=\s+([\d.]+) ms /\s+(\d+) tokens", rest); cur["pe_ms"], cur["pe"] = float(g[1]), int(g[2])
                elif "total time" in rest:
                    cur["tt"] = x
                elif "eval time" in rest:
                    g = re.search(r"=\s+([\d.]+) ms /\s+(\d+) tokens", rest); cur["ec_ms"], cur["ec"] = float(g[1]), int(g[2])
                elif "graphs reused" in rest:
                    cur["gr"] = x
            elif kind == "release" and cur is not None and "la" in cur:
                cur["rl"] = x
                seg.append(cur); cur = None
    if seg: segs.append(seg)
    return segs

def load_lat():
    hot, other = [], []
    with open(D + "llm_latency.jsonl", encoding="utf-8", errors="replace") as f:
        for line in f:
            try: r = json.loads(line)
            except Exception: continue
            try:
                ts, s = float(r["ts"]), float(r["s"])
            except Exception: continue
            wq = float(r.get("wq") or 0)
            if str(r.get("node")) == "11433":
                if r.get("ec_s") is not None and r.get("pe_s") is not None and "ec" in r:
                    hot.append((ts, s, wq, r.get("pe"), r["ec"], r["pe_s"], r["ec_s"], r.get("by", ""), r.get("ok")))
            else:
                other.append((ts - s + wq, ts, str(r.get("node")), r.get("model", "")))
    return hot, other

def load_ticks():
    out = []
    pat = re.compile(r"^(\d{4}-\d\d-\d\d \d\d:\d\d:\d\d),\d+ .*tick-cost\].*ram available (\d+) MB, disk read ([\d.]+) MB/s, write ([\d.]+) MB/s")
    with open(D + "nascence.log", encoding="utf-8", errors="replace") as f:
        for line in f:
            if "tick-cost" not in line or "machine:" not in line: continue
            m = pat.match(line)
            if m:
                out.append((time.mktime(time.strptime(m[1], "%Y-%m-%d %H:%M:%S")), int(m[2]), float(m[3]), float(m[4])))
    return out

def pct(xs, q):
    xs = sorted(xs)
    return xs[min(len(xs) - 1, int(q * len(xs)))] if xs else float("nan")

segs = parse_server()
hot, other = load_lat()
ticks = load_ticks()
print("server segments:", len(segs), "tasks:", sum(len(s) for s in segs), "| timed hot latency rows:", len(hot), "| other-server rows:", len(other), "| machine ticks:", len(ticks))
idx = defaultdict(list)
for h in hot:
    idx[(h[4], round(h[6] * 1000))].append(h)        # (ec, ec ms)
for v in idx.values(): v.sort()

tasks = []
for si, seg in enumerate(segs):
    cand = []
    for t in seg:
        if "ec_ms" not in t or "tt" not in t: continue
        hits = []
        for d in (0, -1, 1):
            for h in idx.get((t["ec"], round(t["ec_ms"]) + d), ()):
                if h[3] == t["pe"] and abs(h[5] * 1000 - t["pe_ms"]) < 1.5 and abs(h[6] * 1000 - t["ec_ms"]) < 1.5:
                    hits.append(h)
        t["hits"] = hits
        if len(hits) == 1:
            cand.append(hits[0][0] - t["tt"])
    if len(cand) < 20:
        for t in seg: t["seg"], t["off"] = si, None
        continue
    off = pct(cand, 0.10)
    for t in seg:
        t["seg"], t["off"] = si, off
        hs = [h for h in t.get("hits", ()) if -2 < (h[0] - off) - t["tt"] < 400]
        t["row"] = min(hs, key=lambda h: abs((h[0] - off) - t["tt"])) if hs else None
    print(f"  seg {si}: {len(seg)} tasks, {len(cand)} uniquely joined, wall start {time.strftime('%m-%d %H:%M', time.localtime(off))}, spread of (client end - total-time line) p10 {pct(cand,.1)-off:.2f} p50 {pct(cand,.5)-off:.2f} p90 {pct(cand,.9)-off:.2f}")

rows = []
for seg in segs:
    prev = None
    for t in seg:
        if t.get("off") is None or "tt" not in t:
            prev = t; continue
        r = {"seg": t["seg"], "task": t["task"], "ln": t["ln"], "sel": t["sel"], "alloc_n": len(t["alloc"]), "alloc_mb": sum(t["alloc"]),
             "load": t["la"] - t["ga"], "proc": (t["tt"] - t["la"]) - (t["pe_ms"] + t["ec_ms"]) / 1e3, "rel": t["rl"] - t["tt"],
             "wall_tt": t["tt"] + t["off"], "wall_ga": t["ga"] + t["off"], "wall_rl": t["rl"] + t["off"],
             "tps": t["ec"] / (t["ec_ms"] / 1e3) if t["ec_ms"] > 0 and t["ec"] >= 10 else None, "pe": t["pe"], "ec": t["ec"],
             "ids": (t["task"] - prev["task"]) if prev and "task" in prev else None,
             "idle_before": (t["ga"] - prev["rl"]) if prev and "rl" in prev else None}
        h = t.get("row")
        if h:
            post = h[0] - h[1] + h[2] - t["off"]
            prl = prev["rl"] if prev and "rl" in prev else -1e18
            r["pick"] = t["ga"] - max(post, prl)            # slot idle and my request posted, not yet picked
            r["queued"] = max(0.0, prl - post)
            r["waiting_at_release"] = post < prl
            r["end_vs_tt"] = (h[0] - t["off"]) - t["tt"]
            r["end_vs_rl"] = (h[0] - t["off"]) - t["rl"]
            r["by"] = h[7]
        rows.append(r); prev = t
n = len(rows); j = [r for r in rows if "pick" in r]
print(f"tasks with timing lines: {n}; joined to a latency row: {len(j)}")

def desc(name, xs, th=5.0):
    xs = [x for x in xs if x is not None]
    if not xs:
        print(f"  {name}: n 0")
        return
    print(f"  {name}: n {len(xs)}, sum {sum(xs):.0f} s, p50 {pct(xs,.5):.2f}, p95 {pct(xs,.95):.2f}, p99 {pct(xs,.99):.2f}, max {max(xs):.1f}; over {th:g} s: {sum(1 for x in xs if x > th)} ({100*sum(1 for x in xs if x > th)/len(xs):.2f}%), their sum {sum(x for x in xs if x > th):.0f} s")
print("gaps, all tasks:")
desc("total-time line -> release", [r["rel"] for r in rows])
desc("get_available -> launch (cache save/load)", [r["load"] for r in rows])
desc("launch -> total-time, minus prefill and generation", [r["proc"] for r in rows])
print("gaps, joined tasks:")
desc("request posted and slot idle -> get_available", [r["pick"] for r in j])
desc("  of which request was already waiting at the release", [r["pick"] for r in j if r["waiting_at_release"]])
desc("  of which request arrived at an idle server", [r["pick"] for r in j if not r["waiting_at_release"]])
desc("queued behind another call (legitimate)", [r["queued"] for r in j])
st = [r for r in j if r["rel"] > 5]
if st:
    print(f"does the client get its answer before the stall? joined tasks with release gap > 5 s: {len(st)}; client end minus total-time line p50 {pct([r['end_vs_tt'] for r in st],.5):.2f} s, client end minus release p50 {pct([r['end_vs_rl'] for r in st],.5):.2f} s; "
          f"client end within 1 s of release: {sum(1 for r in st if abs(r['end_vs_rl']) < 1)}, within 1 s of total-time: {sum(1 for r in st if abs(r['end_vs_tt']) < 1)}")

# correlations
tk = [t[0] for t in ticks]
def tick_at(w):
    i = bisect.bisect_left(tk, w)
    best = None
    for k in (i - 1, i):
        if 0 <= k < len(ticks) and abs(tk[k] - w) <= 120 and (best is None or abs(tk[k] - w) < abs(best[0] - w)):
            best = ticks[k]
    return best
other.sort()
ostart = [o[0] for o in other]
def inflight(w0, w1):
    """ports with a call overlapping [w0, w1]"""
    i = bisect.bisect_right(ostart, w1)
    return {other[k][2] for k in range(max(0, i - 400), i) if other[k][1] >= w0}
ports = Counter(o[2] for o in other)
def profile(label, grp, t0key, t1key):
    if not grp: return
    tt = [tick_at(r[t0key]) for r in grp]; tt = [x for x in tt if x]
    fl = Counter()
    for r in grp:
        for p in inflight(r[t0key], r[t1key]): fl[p] += 1
    lru = sum(1 for r in grp if r["sel"] == "LRU")
    tps = [r["tps"] for r in grp if r["tps"]]
    s = f"  {label}: n {len(grp)}; slot picked by LRU {100*lru/len(grp):.0f}%; evicted entries per task {sum(r['alloc_n'] for r in grp)/len(grp):.2f}, evicted MiB p50 {pct([r['alloc_mb'] for r in grp],.5):.0f}; gen speed p50 {pct(tps,.5):.1f} t/s"
    if tt:
        s += f"; machine (n {len(tt)}): ram avail p50 {pct([x[1] for x in tt],.5):.0f} MB p10 {pct([x[1] for x in tt],.1):.0f}, disk read p50 {pct([x[2] for x in tt],.5):.1f} p90 {pct([x[2] for x in tt],.9):.1f} MB/s, write p50 {pct([x[3] for x in tt],.5):.1f} p90 {pct([x[3] for x in tt],.9):.1f} MB/s"
    s += "; other-server call in flight: " + ", ".join(f":{p} {100*fl[p]/len(grp):.0f}%" for p, _ in ports.most_common(6))
    print(s)
print("release gap (total-time -> release), profile at the gap:")
profile("gap > 5 s ", [r for r in rows if r["rel"] > 5], "wall_tt", "wall_rl")
profile("gap 1-5 s ", [r for r in rows if 1 < r["rel"] <= 5], "wall_tt", "wall_rl")
profile("gap < 0.2 s", [r for r in rows if r["rel"] < 0.2], "wall_tt", "wall_rl")
print("pick gap (request posted, slot idle -> get_available), profile:")
for r in j: r["wall_p0"] = r["wall_ga"] - r["pick"]
profile("gap > 5 s ", [r for r in j if r["pick"] > 5], "wall_p0", "wall_ga")
profile("gap < 0.2 s", [r for r in j if r["pick"] < 0.2], "wall_p0", "wall_ga")
# release gap by what the NEXT task evicts / by this task's size
print("release gap by tokens in the slot at release (pe + ec processed this call):")
for lo, hi in ((0, 200), (200, 1000), (1000, 3000), (3000, 99999)):
    g = [r["rel"] for r in rows if lo <= r["pe"] + r["ec"] < hi]
    if g: print(f"  processed {lo}-{hi} tokens: n {len(g)}, p50 {pct(g,.5):.2f}, p95 {pct(g,.95):.2f}, over 5 s {100*sum(1 for x in g if x>5)/len(g):.2f}%")
print("release gap by generated tokens:")
for lo, hi in ((0, 30), (30, 100), (100, 200), (200, 99999)):
    g = [r["rel"] for r in rows if lo <= r["ec"] < hi]
    if g: print(f"  ec {lo}-{hi}: n {len(g)}, p50 {pct(g,.5):.2f}, p95 {pct(g,.95):.2f}, over 5 s {100*sum(1 for x in g if x>5)/len(g):.2f}%")
# by day
byday = defaultdict(lambda: [0, 0, 0.0])
for r in rows:
    d = time.strftime("%m-%d", time.localtime(r["wall_tt"]))
    byday[d][0] += 1; byday[d][1] += r["rel"] > 5; byday[d][2] += r["rel"] if r["rel"] > 5 else 0
print("release gap > 5 s by day:", "; ".join(f"{d} {v[1]}/{v[0]} ({v[2]:.0f} s)" for d, v in sorted(byday.items())))
# task ids used between consecutive tasks vs time
ids = [(r["ids"], r["idle_before"] + 0) for r in rows if r["ids"] is not None and r["idle_before"] is not None and r["ids"] > 0]
print(f"task ids used between one launch and the next: p50 {pct([i for i,_ in ids],.5)}, p95 {pct([i for i,_ in ids],.95)}, max {max(i for i,_ in ids)}")
big = sorted(rows, key=lambda r: -r["rel"])[:8]
print("largest release gaps:")
for r in big:
    tkk = tick_at(r["wall_tt"])
    print(f"  {time.strftime('%m-%d %H:%M:%S', time.localtime(r['wall_tt']))} task {r['task']} line {r['ln']}: release gap {r['rel']:.1f} s, gen {r['tps'] and round(r['tps'],1)} t/s, pe {r['pe']} ec {r['ec']}, by {r.get('by','?')[:40]}, machine {tkk[1:] if tkk else None}")

if SAMPLER:
    import glob
    samples = []
    for p in sorted(glob.glob(os.path.join(SAMPLER, "sampler-*.jsonl"))):
        with open(p, encoding="utf-8", errors="replace") as f:
            for line in f:
                try: samples.append(json.loads(line))
                except Exception: pass
    samples.sort(key=lambda s: s["t"])
    st_t = [s["t"] for s in samples]
    gaps = [(r["wall_tt"], r["wall_rl"], "release", r) for r in rows if r["rel"] > 5]
    gaps += [(r["wall_ga"] - r["pick"], r["wall_ga"], "pick", r) for r in rows if r.get("pick", 0) > 5]
    inside = [g for g in gaps if st_t and st_t[0] <= g[0] and g[1] <= st_t[-1]]
    print(f"sampler rows: {len(samples)}; gaps over 5 s: {len(gaps)}, inside the sampled window: {len(inside)}")
    for a0, a1, kind, r in sorted(inside, key=lambda g: g[0]):
        print(f"{kind} gap {a1 - a0:.1f} s at {time.strftime('%m-%d %H:%M:%S', time.localtime(a0))} task {r['task']} by {r.get('by', '?')}")
        for s in samples[max(0, bisect.bisect_left(st_t, a0 - 3)):bisect.bisect_right(st_t, a1 + 3)]:
            print("    " + json.dumps(s))
