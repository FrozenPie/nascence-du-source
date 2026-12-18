"""E9 independent action opportunity. Stores: data/hands_trace.jsonl (70,262 idle thoughts 08-22..11-24: thought, intention, act_kind, acted, dispatch, hands)
and data/idle_prompt_samples.jsonl (518 sampled full prompts 11-16..11-24, post regime only). Stage funnel per regime:
 thought voices an intent+action cue (regex, lexical) -> model 'intention' field filled -> act field != none -> hand dispatched (FIRE) -> hand answered.
Directive-free = sampled prompt with no 'directive' or 'interlocutor' line (E4 tag rules). 'Cue' is a lexical proxy for 'recognised an act was possible',
not proof. Read-only."""
import sys; sys.path.insert(0, "docs/reviews/e7_e11_historical_2026-11-24")
from common import *
H = load_hands()
VERB = r"(go|walk|look|read|write|draw|search|ask|find|check|open|follow|climb|see|listen|step|visit|trace|count|touch|return|pick|gather|sketch|fetch|take|bring|reach|press|watch|test|try|copy|note|record|speak|call)"
CUE = re.compile(r"\b(i (want|need|ought|should|must|wish|could|might|will|would like|am going|have) to|i'll|i'd like to|let me|let us|perhaps i (should|could)|i could|i should|i will|i must)\s+(\w+\s+){0,2}" + VERB + r"\b", re.I)
ALT = re.compile(r"\b(or i could|or perhaps|instead|alternatively|either [^.]{0,40} or|rather than)\b", re.I)
def stages(h):
    d = h.get("dispatch") or []
    return dict(cue=bool(CUE.search(h["thought"])), alt=bool(ALT.search(h["thought"])), intent=bool(h.get("intention")), act=h["act_kind"] != "none",
                fire=any(x.get("decision") == "FIRE" for x in d), declined=any(x.get("decision") == "hand-declined" for x in d),
                answered=bool(h.get("hands")), moved=h["act_kind"] in ("move", "world"))
def pct(a, n): return f"{100*a/max(1,n):5.1f}%"
R = {r: [(h, stages(h)) for h in H if regime(h["ts"]) == r] for r in ("pre", "post")}
for r, rows in R.items():
    n = len(rows); c = lambda f: sum(1 for h, s in rows if f(s))
    print(f"\n=== {r}: {n} thoughts ({datetime.datetime.fromtimestamp(rows[0][0]['ts']):%m-%d}..{datetime.datetime.fromtimestamp(rows[-1][0]['ts']):%m-%d})")
    print(f" cue {pct(c(lambda s:s['cue']),n)} | intention field {pct(c(lambda s:s['intent']),n)} | act!=none {pct(c(lambda s:s['act']),n)} | move+world {pct(c(lambda s:s['moved']),n)} | FIRE {pct(c(lambda s:s['fire']),n)} | hand-declined {pct(c(lambda s:s['declined']),n)} | hand answered {pct(c(lambda s:s['answered']),n)}")
    cue = [(h, s) for h, s in rows if s["cue"]]; nc = len(cue)
    print(f" among CUE thoughts (n={nc}): act {pct(sum(s['act'] for h,s in cue),nc)} | intention {pct(sum(s['intent'] for h,s in cue),nc)} | FIRE {pct(sum(s['fire'] for h,s in cue),nc)} | declined {pct(sum(s['declined'] for h,s in cue),nc)} | alternatives-wording {pct(sum(s['alt'] for h,s in cue),nc)} | move+world {pct(sum(s['moved'] for h,s in cue),nc)}")
    nonc = [(h, s) for h, s in rows if not s["cue"]]; nn = len(nonc)
    print(f" among NO-CUE thoughts (n={nn}): act {pct(sum(s['act'] for h,s in nonc),nn)} | FIRE {pct(sum(s['fire'] for h,s in nonc),nn)}")
    x = np.array([s["act"] for h, s in cue], float); y = np.array([s["act"] for h, s in nonc], float); lo, hi = (None, None)
    rng = np.random.default_rng(1); bs = np.sort([rng.choice(x, len(x)).mean() - rng.choice(y, len(y)).mean() for _ in range(500)])
    print(f" act rate cue minus no-cue {100*(x.mean()-y.mean()):+.1f} pts [{100*bs[12]:+.1f},{100*bs[487]:+.1f}]")
    dis = collections.Counter(); 
    for h, s in rows:
        for d in (h.get("dispatch") or []): dis[d.get("decision", "?").split(":")[0]] += 1
    tot = sum(dis.values()); print(" dispatch decisions:", {k: f"{v} ({100*v/tot:.0f}%)" for k, v in dis.most_common(6)})
    ca = [(h, s) for h, s in cue if not s["act"]]
    print(f" CUE but act==none: {len(ca)} ({pct(len(ca),nc)} of cue); of these hand acted anyway (acted non-empty): {pct(sum(1 for h,s in ca if h['acted']),len(ca))}; no-act-no-hand {pct(sum(1 for h,s in ca if not h['acted']),len(ca))}")
    ac = [(h, s) for h, s in rows if s["act"] and not s["cue"]]
    print(f" ACT but no cue in the thought text: {len(ac)} = {pct(len(ac),sum(1 for h,s in rows if s['act']))} of all acts")
# --- directive-free prompts (post regime only)
RULES = [("interlocutor", r"(Travis is here|Right now: Travis|The last thing discussed|WHAT TRAVIS HAS TOLD)"),
         ("directive", r"(It is your .{0,30}lesson|Already used to open|Your thoughts today|Today's thoughts|You have already begun|Today your|Enough -- you have worn|\s*You have circled|Your mind has circled|Something you said earlier|In your own words, earlier|On your record|From your own record|You had been outside, but it is school)")]
S = [json.loads(l) for l in open("data/idle_prompt_samples.jsonl", encoding="utf-8")]
byc = collections.defaultdict(list)
for h in H: byc[h["cycle"][:24]].append(h)
J = []
for s in S:
    cands = [h for h in byc.get(s["cycle"][:24], []) if h["ts"] >= s["ts"]]
    if not cands: continue
    h = min(cands, key=lambda h: h["ts"])
    if h["ts"] - s["ts"] > 300: continue
    tags = {t for p in s["parts"] for t, rx in RULES if re.match(rx, p)}
    J.append((s, h, tags))
print(f"\n=== sampled prompts joined to a trace row (same cycle, first row within 300 s after prompt): {len(J)} of {len(S)}")
for name, f in (("directive-free (no directive/interlocutor line)", lambda t: not t), ("has directive or interlocutor line", lambda t: bool(t))):
    G = [(s, h) for s, h, t in J if f(t)]; st = [stages(h) for s, h in G]; n = len(G)
    print(f" {name}: n={n}: cue {pct(sum(x['cue'] for x in st),n)} | intention {pct(sum(x['intent'] for x in st),n)} | act {pct(sum(x['act'] for x in st),n)} | move+world {pct(sum(x['moved'] for x in st),n)} | FIRE {pct(sum(x['fire'] for x in st),n)} | declined {pct(sum(x['declined'] for x in st),n)}")
    cq = [x for x in st if x["cue"]]; print(f"    of cue thoughts (n={len(cq)}): act {pct(sum(x['act'] for x in cq),len(cq))}, FIRE {pct(sum(x['fire'] for x in cq),len(cq))}")
