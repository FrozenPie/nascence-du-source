"""E5 follow-up: do thoughts that follow a climate-dissonance ignition act more than ordinary idle thoughts?
Read-only. Step 1 collects ignition cycles from data/nascence.log ('[ignition] dominant=' followed by '[CYCLE xxxxxxxx] internal:');
step 2 takes the first hands_trace row within 300 s after each ignition and compares its act rate with all other rows since 10-16,
with a bootstrap CI. NOTE: joining by cycle id is invalid (one cycle id spans many idle thoughts; 98% matched), so time is used.
Run with plain `python` from C:/Nascence."""
import re, json, bisect, random, collections, datetime
T0 = datetime.datetime(2026, 10, 16).timestamp()
ign, prev = [], False
with open("data/nascence.log", encoding="utf-8", errors="replace") as f:
    for line in f:
        if "[ignition] dominant=" in line:
            prev = True; continue
        if prev:
            if re.search(r"\[CYCLE [0-9a-f]{8}\] internal:", line):
                ign.append(datetime.datetime.strptime(line[:19], "%Y-%m-%d %H:%M:%S").timestamp())
            prev = False
ign = sorted(t for t in ign if t >= T0)
H = sorted((json.loads(l) for l in open("data/hands_trace.jsonl", encoding="utf-8") if l.strip()), key=lambda r: r["ts"])
H = [h for h in H if h["ts"] >= T0]; ts = [h["ts"] for h in H]
post = set()
for t in ign:
    i = bisect.bisect_right(ts, t)
    if i < len(ts) and ts[i] - t <= 300: post.add(i)
P = [H[i] for i in sorted(post)]; O = [h for i, h in enumerate(H) if i not in post]
act = lambda r: (r.get("act_kind") or "none") != "none"; mw = lambda r: r.get("act_kind") in ("move", "world")
rate = lambda rs, f: 100 * sum(map(f, rs)) / max(1, len(rs))
rng = random.Random(2)
print(len(ign), "ignitions;", len(P), "with a thought within 300 s")
for name, f in (("any act", act), ("move+world", mw)):
    d = sorted(rate([rng.choice(P) for _ in P], f) - rate([rng.choice(O) for _ in O], f) for _ in range(3000))
    print(f"{name:<11} post {rate(P, f):5.1f}%  others {rate(O, f):5.1f}%  diff {rate(P, f) - rate(O, f):+5.1f} [{d[75]:+.1f}, {d[2925]:+.1f}]")
print(collections.Counter((r.get("act_kind") or "none") for r in P))
