"""E11 cross-process emergence (lexical lineage test only). Stores: data/pursuits_shadow.jsonl ('born' rows = a new unresolved subject; 'advanced' = judged
progress on a subject) and data/pursuits_active.json (snapshot with each pursuit's full question/about/standing/matched thoughts, 1,100 pursuits).
For each birth B (08-22..11-24) with a DIFFERENT pursuit A judged 'advanced' in the previous 60 min: IDF-weighted share of B's question tokens that appear in
A's text, vs the same share for the other pursuits active at that moment (reconstructed), paired per birth. A shared word is NOT causal lineage: continuity of
context alone produces overlap. No store records a parent subject for a pursuit; see the lineage-field census at the end."""
import sys; sys.path.insert(0, "docs/reviews/e7_e11_historical_2026-11-24")
from common import *
E = [json.loads(l) for l in open("data/pursuits_shadow.jsonl", encoding="utf-8")]; E.sort(key=lambda e: e["ts"])
P = {p["id"]: p for p in json.load(open("data/pursuits_active.json", encoding="utf-8"))}
H = load_hands(); TL = [toks(h["thought"]) for h in H]; voc, idf = build_vocab(TL); ivoc = {i: t for t, i in voc.items()}
def tset(txt): return {voc[t] for t in toks(txt) if t in voc}
def ptext(p):
    th = p.get("thoughts") or []
    return " ".join([p.get("question", ""), p.get("about", ""), p.get("standing", "")] + [x if isinstance(x, str) else str(x) for x in th])
PT = {i: tset(ptext(p)) for i, p in P.items()}
T0 = datetime.datetime(2026, 8, 22).timestamp()
state, last_adv = {}, {}
rows = []
for e in E:
    i, ev, t = e.get("id"), e["event"], e["ts"]
    if ev == "born":
        qs = tset(P[i]["question"]) if i in P else set()
        act = [k for k, s in state.items() if s == "active"]
        recent = sorted([(last_adv[k], k) for k in act if k in last_adv and 0 < t - last_adv[k] <= 3600 and k != i], reverse=True)
        if t >= T0 and len(qs) >= 3 and recent and i in P:
            A = recent[0][1]; others = [k for k in act if k != A and k in PT]
            if A in PT and others: rows.append((t, i, A, qs, others))
        state[i] = "active"
    elif ev == "dormant": state[i] = "dormant"
    elif ev in ("evicted", "saturated"): state[i] = ev
    elif ev == "advance_pending" and state.get(i) == "dormant": state[i] = "active"
    elif ev == "advanced": last_adv[i] = t
def share(qs, txt): return sum(idf[x] for x in qs & txt) / sum(idf[x] for x in qs)
births = sum(1 for e in E if e["event"] == "born" and e["ts"] >= T0)
print(f"births since 08-22: {births}; with >=3 vocab tokens in question, a different pursuit judged-advanced in prior 60 min, and >=1 other active pursuit with text: {len(rows)}")
for reg in ("pre", "post", "all"):
    R = [r for r in rows if reg == "all" or regime(r[0]) == reg]
    if len(R) < 20: print(reg, "n", len(R), "too few"); continue
    a = np.array([share(r[3], PT[r[2]]) for r in R]); o = np.array([np.mean([share(r[3], PT[k]) for k in r[4]]) for r in R])
    d = a - o; lo, hi = boot_ci(d)
    print(f" {reg}: n={len(R)}  share of B's question tokens found in recently-advanced A's text {100*a.mean():.1f}% vs other active pursuits {100*o.mean():.1f}%  paired diff {100*d.mean():+.1f} pts [{100*lo:+.1f},{100*hi:+.1f}]; births with ZERO overlap with A: {100*np.mean(a==0):.0f}% (others {100*np.mean(o==0):.0f}%)")
# lineage fields available
Q = json.load(open("data/frontier.json", encoding="utf-8"))["questions"]
CL = [json.loads(l) for l in open("data/curiosity_log.jsonl", encoding="utf-8")]
print(f"\nlineage fields: pursuits 'born' rows with a parent/source subject id: 0 by schema (fields: {sorted({k for e in E if e['event']=='born' for k in e})}); "
      f"frontier questions with asked_by {sum(1 for q in Q if q.get('asked_by'))}/{len(Q)} (names train/cycle, not a subject); curiosity_log rows with parent_id {sum(1 for c in CL if c.get('parent_id'))}/{len(CL)} (same-process chain)")
