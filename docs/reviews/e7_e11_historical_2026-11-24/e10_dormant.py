"""E10 dormant recovery. Stores: (a) data/pursuits_shadow.jsonl (pursuit dormant/returned/advance_pending/reawaken_candidate events);
(b) data/frontier.json (25,870 questions) + data/logs/frontier_revival.jsonl; (c) data/hands_trace.jsonl thought text vs faded frontier question tokens.
'Seeded' = the system re-presented it (a 'returned' return_seed event); 'organic' = first revival evidence with no 'returned' in between. Lexical/embedding
match is NOT causal provenance. Read-only."""
import sys; sys.path.insert(0, "docs/reviews/e7_e11_historical_2026-11-24")
from common import *
E = [json.loads(l) for l in open("data/pursuits_shadow.jsonl", encoding="utf-8")]; E.sort(key=lambda e: e["ts"])
by = collections.defaultdict(list)
for e in E:
    if "id" in e: by[e["id"]].append(e)
T0 = datetime.datetime(2026, 8, 22).timestamp()
ep = []                                    # dormant episodes: (dormant_ts, revival_ts, kind, gap_h, event)
for i, evs in by.items():
    st = None; seed = False
    for e in evs:
        if e["event"] == "dormant": st = e["ts"]; seed = False; continue
        if st is None: continue
        if e["event"] == "returned": seed = True
        if e["event"] in ("advance_pending", "advanced", "restated"):
            ep.append((st, e["ts"], "seeded" if seed else "organic", (e["ts"] - st) / 3600.0, e["event"])); st = None
    if st is not None: ep.append((st, None, "never", None, None))
ep = [x for x in ep if x[0] >= T0]
print(f"(a) dormant episodes since 08-22: {len(ep)}; revived at all: {sum(1 for x in ep if x[1])}")
for reg in ("pre", "post", "all"):
    X = [x for x in ep if reg == "all" or regime(x[0]) == reg]; nv = [x for x in X if x[1]]
    print(f" {reg}: episodes {len(X)}; revived {len(nv)} ({100*len(nv)/max(1,len(X)):.1f}%)")
    for lo, hi, nm in ((0, 1, "<1h (pipeline lag)"), (1, 24, "1-24h"), (24, 168, "1-7d"), (168, 1e9, ">7d")):
        z = [x for x in nv if lo <= x[3] < hi]; s = sum(1 for x in z if x[2] == "seeded")
        print(f"   dormant {nm:<20} dormant->active via queued pending, n={len(z):4d}: seeded by a return_seed line {s:4d}, organic {len(z)-s:4d}")
RC = [e for e in E if e["event"] == "reawaken_candidate" and e["ts"] >= T0]
ret_t = collections.defaultdict(list)
for e in E:
    if e["event"] == "returned": ret_t[e["id"]].append(e["ts"])
rc_seed = [e for e in RC if any(0 <= e["ts"] - t <= 6 * 3600 for t in ret_t.get(e["id"], []))]
dh = np.array([e["dormant_hours"] for e in RC])
ever_dorm = len({x for x in by if any(e["event"] == "dormant" for e in by[x])})
print(f"\n reawaken_candidate rows (a thought matched a dormant pursuit's centroid; shadow): {len(RC)} on {len({e['id'] for e in RC})} distinct pursuits (of {ever_dorm} that ever went dormant)")
print(f"   dormant_hours median {np.median(dh):.0f}, share >=24h {100*np.mean(dh>=24):.0f}%, >=168h {100*np.mean(dh>=168):.0f}%; within 6h after a 'returned' line for the same pursuit: {len(rc_seed)} ({100*len(rc_seed)/len(RC):.0f}%)")
H = load_hands()
for reg in ("pre", "post"):
    z = [e for e in RC if regime(e["ts"]) == reg]
    if not z: print(f"   {reg}: 0 rows (shadow logging began 09-08)"); continue
    nth = sum(1 for h in H if regime(h["ts"]) == reg and h["ts"] >= min(e["ts"] for e in RC))
    print(f"   {reg}: {len(z)} rows, {len({e['id'] for e in z})} pursuits, would_birth {100*np.mean([e['would_birth'] for e in z]):.0f}%, match_sim median {np.median([e['match_sim'] for e in z]):.2f}, share of thoughts since logging began {100*len(z)/nth:.2f}%")
Q = json.load(open("data/frontier.json", encoding="utf-8"))["questions"]
st = collections.Counter(q["status"] for q in Q); print(f"\n(b) frontier: {len(Q)} questions {dict(st)}")
rv = [json.loads(l) for l in open("data/logs/frontier_revival.jsonl", encoding="utf-8")]
fs = np.array([r["faded_for_s"] for r in rv]) / 86400
print(f" revival log rows {len(rv)} ({datetime.datetime.fromtimestamp(rv[0]['ts']):%m-%d %H:%M}..{datetime.datetime.fromtimestamp(rv[-1]['ts']):%m-%d %H:%M}), paths {dict(collections.Counter(r['path'] for r in rv))}, distinct ids {len({r['id'] for r in rv})}")
print(f"   faded_for days: median {np.median(fs):.1f}, >=7d {100*np.mean(fs>=7):.0f}%, >=21d {100*np.mean(fs>=21):.0f}%; pool size {rv[0]['pool']}..{rv[-1]['pool']}")
span_d = (rv[-1]["ts"] - rv[0]["ts"]) / 86400
print(f"   revivals/day {len(rv)/span_d:.1f} over {span_d:.1f} days; revival hazard per faded question per day approx {100*len(rv)/span_d/np.mean([r['pool'] for r in rv]):.4f}%")
gaps = []
for q in Q:
    prev = q["born"]
    for t in sorted(v["ts"] for v in q.get("variants") or [] if isinstance(v, dict) and v.get("ts")): gaps.append((t - prev, q["source"])); prev = t
g = np.array([x[0] for x in gaps]) / 86400
print(f" variant re-encounters {len(g)}: gap since previous encounter median {np.median(g)*24:.1f} h; >=7d {int((g>=7).sum())} ({100*np.mean(g>=7):.1f}%), >=21d {int((g>=21).sum())}")
print(f"   faded questions with encounters>1: {sum(1 for q in Q if q['status']=='faded' and q['encounters']>1)} of {st['faded']}; long-gap (>=21d) re-encounter by source: {dict(collections.Counter(s for d, s in gaps if d >= 21*86400))}")
TL = [toks(h["thought"]) for h in H]; N = len(H); voc, idf = build_vocab(TL); ts = np.array([h["ts"] for h in H])
rows = [sorted({voc[t] for t in tl if t in voc}) for tl in TL]
B = sparse.csr_matrix((np.ones(sum(map(len, rows))), np.fromiter((c for r in rows for c in r), int), np.cumsum([0] + list(map(len, rows)))), shape=(N, len(voc)))
def qset(q): return {voc[t] for t in toks(q["q"]) if t in voc}
cand = [q for q in Q if q["status"] == "faded" and q["source"] in ("asked", "intention", "curiosity", "consequence")
        and T0 <= q["born"] <= datetime.datetime(2026, 10, 15).timestamp() and len(qset(q)) >= 3 and q["encounters"] == 1]
rng = random.Random(11); rng.shuffle(cand); cand = cand[:2500]
def mc(qs, start):
    j0 = int(np.searchsorted(ts, start))
    if j0 >= N: return np.nan
    qv = sparse.csr_matrix((idf[list(qs)], (list(qs), [0] * len(qs))), shape=(len(voc), 1))
    return ((B[j0:] @ qv).toarray().ravel() / idf[list(qs)].sum()).max()
ob, ct = [], []
for q in cand:
    start = q["last_seen"] + 7 * 86400
    c = rng.choice(cand)
    ob.append(mc(qset(q), start)); ct.append(mc(qset(c), start))
ob, ct = np.array(ob), np.array(ct); m = ~np.isnan(ob) & ~np.isnan(ct)
print(f"\n(c) lexical return: {m.sum()} faded never-re-encountered questions (asked/intention/curiosity/consequence, born 08-22..10-15); best single thought >=7 d after last_seen holding >=X of the question's IDF-weighted tokens:")
for th in (.5, .75):
    d = (ob[m] >= th).astype(float) - (ct[m] >= th).astype(float); lo, hi = boot_ci(d)
    print(f"   cov>={th}: question {100*(ob[m]>=th).mean():.1f}% vs a random other question, same window {100*(ct[m]>=th).mean():.1f}%  diff {100*d.mean():+.1f} [{100*lo:+.1f},{100*hi:+.1f}]")
