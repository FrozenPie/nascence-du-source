"""E8 loop competition. Store: data/pursuits_shadow.jsonl (event log of the pursuits register: born/dormant/advance_pending/advanced/restated/
returned/evicted/saturated, 07-08..11-24; CAP=4 active). An 'attention' event = advance_pending (a thought matched pursuit X by embedding
similarity, queued for judging). Active set reconstructed from the log and validated against data/pursuits_active.json. Question: among
coexisting active pursuits, does attention follow recency / prior attention / heat, or is it sticky? Window 08-22..11-24, split pre/post 09-29."""
import sys; sys.path.insert(0, "docs/reviews/e7_e11_historical_2026-11-24")
from common import *
E = [json.loads(l) for l in open("data/pursuits_shadow.jsonl", encoding="utf-8")]
E.sort(key=lambda e: e["ts"])
state, last_touch, att_n, heat, born_ts = {}, {}, collections.Counter(), {}, {}
T0 = datetime.datetime(2026, 8, 22).timestamp()
obs = []                       # (ts, chosen, active_before(list), snapshot dicts)
ret_ids = collections.defaultdict(list)
nact_hist = collections.Counter()
for e in E:
    i, ev, t = e.get("id"), e["event"], e["ts"]
    if ev == "born": state[i] = "active"; last_touch[i] = t; heat[i] = 0.5; born_ts[i] = t
    elif ev == "dormant": state[i] = "dormant"
    elif ev == "evicted": state[i] = "evicted"
    elif ev == "saturated": state[i] = "saturated"
    elif ev == "advance_pending":
        act = [k for k, s in state.items() if s == "active"]
        if i in act and len(act) >= 2 and t >= T0:
            obs.append((t, i, act, {k: (last_touch.get(k, 0), att_n[k], heat.get(k, 0), born_ts.get(k, 0)) for k in act}))
        if t >= T0: nact_hist[len(act)] += 1
        if state.get(i) == "dormant": state[i] = "active"      # revival through a judged/pending match
        att_n[i] += 1; last_touch[i] = t; heat[i] = e.get("heat", heat.get(i, 0))
    elif ev in ("advanced", "restated"): heat[i] = e.get("heat", heat.get(i, 0))
    elif ev == "returned": ret_ids[i].append(t)
rec = collections.Counter(state.values()); P = json.load(open("data/pursuits_active.json", encoding="utf-8"))
snap = collections.Counter(p["status"] for p in P)
print("reconstructed final status:", dict(rec), "| snapshot:", dict(snap))
print("active-set size at attention events (>=08-22):", dict(sorted(nact_hist.items())))
print(f"attention events with >=2 coexisting active incl. chosen: {len(obs)}")
days = np.array([int(o[0] // 86400) for o in obs]); regs = np.array([regime(o[0]) for o in obs])
def hit(o, key, mx=True):
    t, c, act, S = o; vals = {k: S[k][key] for k in act}; best = max(vals.values()) if mx else min(vals.values())
    top = [k for k, v in vals.items() if v == best]
    return (1.0 / len(top)) if c in top else 0.0, 1.0 / len(act) if False else (len(top) / len(act))
def block_ci(vals, day, reps=1000):
    ud = np.unique(day); rng = np.random.default_rng(3); sums = {d: (vals[day == d].sum(), (day == d).sum()) for d in ud}
    out = []
    for _ in range(reps):
        ch = ud[rng.integers(0, len(ud), len(ud))]; s = sum(sums[d][0] for d in ch); n = sum(sums[d][1] for d in ch); out.append(s / n)
    return np.percentile(out, [2.5, 97.5])
for reg in ("pre", "post", "all"):
    sel = [k for k in range(len(obs)) if reg == "all" or regs[k] == reg]
    if not sel: continue
    print(f"\n--- {reg}: n={len(sel)} attention events, days={len(set(days[sel]))}")
    base = np.mean([1.0 / len(obs[k][2]) for k in sel]); print(f"chance (1/n_active) {100*base:.1f}%")
    for name, key, mx in (("most recently touched", 0, True), ("most prior attention", 1, True), ("highest heat", 2, True), ("oldest pursuit", 3, False)):
        h = np.array([hit(obs[k], key, mx)[0] for k in sel]); ex = np.array([hit(obs[k], key, mx)[1] for k in sel])
        lo, hi = block_ci(h - ex + 1.0 / np.array([len(obs[k][2]) for k in sel]) * 0, days[sel]) if False else (None, None)
        diff = h - ex
        lo, hi = block_ci(diff - diff.min(), days[sel]); lo += diff.min(); hi += diff.min()
        print(f"  chosen = {name:<24} {100*h.mean():5.1f}%  expected-by-ties {100*ex.mean():5.1f}%  diff {100*diff.mean():+5.1f} [{100*lo:+.1f},{100*hi:+.1f}] (day-block bootstrap)")
# stickiness: same pursuit as previous attention event (any n_active>=2) 
seq = [(o[0], o[1], len(o[2])) for o in obs]
same = np.array([float(b[1] == a[1]) for a, b in zip(seq, seq[1:]) if b[0] - a[0] < 1800]); exp = np.array([1.0 / b[2] for a, b in zip(seq, seq[1:]) if b[0] - a[0] < 1800])
dd = np.array([int(b[0] // 86400) for a, b in zip(seq, seq[1:]) if b[0] - a[0] < 1800])
print(f"\nstickiness: next attention (<30 min later) goes to the same pursuit {100*same.mean():.1f}% vs 1/n_active {100*exp.mean():.1f}% (n={len(same)})")
# does the chosen pursuit differ by heat share: the lowest-heat pursuit gets attention how often
low = np.mean([float(o[1] == min(o[2], key=lambda k: o[3][k][2])) for o in obs]); print(f"chosen is the coldest of the active set: {100*low:.1f}%")
# act rate join: attention event -> nearest earlier hands_trace row
H = load_hands(); hts = np.array([h["ts"] for h in H]); allpend = [e for e in E if e["event"] == "advance_pending" and e["ts"] >= T0]
j = np.searchsorted(hts, [e["ts"] for e in allpend]) - 1; gap = np.array([e["ts"] for e in allpend]) - hts[j]
print(f"\njoin pending->previous trace row: median gap {np.median(gap):.0f}s, P90 {np.percentile(gap,90):.0f}s, within 120 s: {100*np.mean(gap<120):.0f}%")
att = set(j[(gap >= 0) & (gap < 120)]); act = np.array([h["act_kind"] != "none" for h in H]); mw = np.array([h["act_kind"] in ("move", "world") for h in H])
for reg in ("pre", "post"):
    m = np.array([regime(h["ts"]) == reg and h["ts"] >= T0 for h in H]); a = np.zeros(len(H), bool); a[list(att)] = True
    for nm, arr in (("any act", act), ("move+world", mw)):
        x, y = arr[m & a], arr[m & ~a]
        d = x.mean() - y.mean(); rng = np.random.default_rng(5)
        bs = np.sort([rng.choice(x, len(x)).mean() - rng.choice(y, len(y)).mean() for _ in range(500)])
        print(f"  {reg} {nm}: thoughts matched to a pursuit {100*x.mean():.1f}% (n={len(x)}) vs others {100*y.mean():.1f}% (n={len(y)}) diff {100*d:+.1f} [{100*bs[12]:+.1f},{100*bs[487]:+.1f}]")
# pursuits that coexisted and died: share of attention to the top pursuit per pursuit-day
# --- additions: conditional on a SWITCH, and concentration
print("\nSWITCH events (chosen differs from the previously attended pursuit, prev attended still active, <30 min):")
prev = None; sw = []
for o in obs:
    t, c, act, S = o
    if prev and t - prev[0] < 1800 and prev[1] in act and c != prev[1]: sw.append(o)
    prev = (t, c)
print(f"  n={len(sw)} of {len(obs)} attention events")
for name, key, mx in (("most prior attention", 1, True), ("most recently touched (other than prev)", 0, True)):
    hits, exps = [], []
    for t, c, act, S in sw:
        cand = [k for k in act if k != max(act, key=lambda k: S[k][0])] if key == 0 else act
        vals = {k: S[k][key] for k in cand}; b = max(vals.values()); top = [k for k, v in vals.items() if v == b]
        hits.append((1.0 / len(top)) if c in top else 0.0); exps.append(len(top) / len(cand))
    d = np.array(hits) - np.array(exps); lo, hi = boot_ci(d)
    print(f"  switch target = {name:<40} {100*np.mean(hits):.1f}% vs by-ties {100*np.mean(exps):.1f}% diff {100*d.mean():+.1f} [{100*lo:+.1f},{100*hi:+.1f}] (event bootstrap)")
tot = collections.Counter(o[1] for o in obs); allatt = collections.Counter(e["id"] for e in allpend)
born_after = {e["id"] for e in E if e["event"] == "born" and e["ts"] >= T0}
print(f"pursuits born >=08-22: {len(born_after)}; with zero attention events ever: {sum(1 for i in born_after if allatt[i]==0)}; attention events total {sum(allatt.values())}; top-10 pursuits hold {100*sum(v for _,v in allatt.most_common(10))/sum(allatt.values()):.1f}%")
