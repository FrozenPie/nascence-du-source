"""E4 impetus census, first pass: tag every prompt line (518 sampled idle prompts, 11-16..11-24) into the plan's source categories,
join each to its logged act (data/hands_trace.jsonl, cycle prefix), report (1) tag coverage, (2) act rate with vs without each source,
(3) a lexical attribution of each act to the prompt line its object overlaps. Read-only. Heuristic: text overlap is NOT causal provenance."""
import json, re, sys, random, collections
sys.stdout.reconfigure(encoding="utf-8")
S = [json.loads(l) for l in open(r"C:\Nascence\data\idle_prompt_samples.jsonl", encoding="utf-8")]
H = {}
for l in open(r"C:\Nascence\data\hands_trace.jsonl", encoding="utf-8"):
    r = json.loads(l); H.setdefault(r["cycle"], r)

RULES = [  # (category, regex on the line start) -- first match wins
    ("interlocutor", r"(Travis is here|Right now: Travis|The last thing discussed|WHAT TRAVIS HAS TOLD)"),
    ("directive",    r"(It is your .{0,30}lesson|Already used to open|Your thoughts today|Today's thoughts|You have already begun|Today your|"
                     r"Enough -- you have worn|\s*You have circled|Your mind has circled|Something you said earlier|In your own words, earlier|"
                     r"On your record|From your own record|You had been outside, but it is school)"),
    ("felt",         r"(Your current mood|Right now you are carrying|Something in you is hard|You remember the moment itself|"
                     r"A restlessness|You are growing tired|You are sick of this)"),
    ("structural",   r"(You are MID-THREAD|A question of yours|One of your own questions|This is still open|There is a question of yours|"
                     r"An open question that has been met|Something you wondered earlier|Something you left open|A question lingering)"),
    ("carryover",    r"(Still with you from earlier|WHAT YOU ALREADY KNOW|YOU ANSWERED THIS BEFORE|A MEMORY|A recent dream|The dream is still|"
                     r"Something from the night|(No one has spoken|Since you last spoke|You have not been spoken|Still no one|Since the last words|"
                     r"Your mind has wandered)[^.]{0,80}\.? ?(Even so|These|Unbidden|Your mind|and these|yet)?)"),
    ("world",        r"(Where you are|Uninvited, from the world outside)"),
]
def tag(p):
    for cat, rx in RULES:
        if re.match(rx, p): return cat
    if "Where you are:" in p[:220]: return "world"                  # arrival lines carry the scene
    if len(p) <= 200 and "?" not in p and "'" not in p: return "world"   # ambient sense lines
    return "untagged"

CATS = ["world", "directive", "felt", "structural", "carryover", "interlocutor", "untagged"]
rows = []
for s in S:
    h = H.get(s["cycle"][:24]); kind = (h or {}).get("act_kind") or "none"
    tags = [tag(p) for p in s["parts"]]
    rows.append({"s": s, "kind": kind, "obj": (h or {}).get("act_object") or "", "tags": tags})
n = len(rows)
tc = collections.Counter(t for r in rows for t in r["tags"])
print(f"{n} prompts, {sum(tc.values())} lines; line tags: {dict(tc)}  untagged share {100*tc['untagged']/sum(tc.values()):.1f}%")
acts = [r for r in rows if r["kind"] != "none"]
print(f"acts: {len(acts)}/{n} = {100*len(acts)/n:.1f}%   kinds {dict(collections.Counter(r['kind'] for r in acts))}")

# (2) lift by source presence, bootstrap over prompts
rng = random.Random(5)
def rate(rs): return 100 * sum(r["kind"] != "none" for r in rs) / max(1, len(rs))
print("\nact rate with vs without each source present (all kinds; confounded, direction only):")
for c in CATS:
    w = [r for r in rows if c in r["tags"]]; wo = [r for r in rows if c not in r["tags"]]
    if len(w) < 15 or len(wo) < 15: print(f"  {c:<13} n_with={len(w)} n_without={len(wo)} (too few)"); continue
    d = []
    for _ in range(3000):
        a = [rng.choice(w) for _ in w]; b = [rng.choice(wo) for _ in wo]; d.append(rate(a) - rate(b))
    d.sort()
    print(f"  {c:<13} with {rate(w):5.1f}% (n={len(w):3})  without {rate(wo):5.1f}% (n={len(wo):3})  diff {rate(w)-rate(wo):+5.1f} [{d[75]:+.1f}, {d[2925]:+.1f}]")
mw = lambda rs: 100 * sum(r["kind"] in ("move", "world") for r in rs) / max(1, len(rs))
print("move+world share by source present (n small):", {c: round(mw([r for r in rows if c in r["tags"]]), 1) for c in CATS})

# (3) lexical attribution of each act's object to the prompt line sharing the most content words
STOP = set("the and with from that this into your have what when then than them they will been were their there about over some more like just only".split())
W = lambda t: {w for w in re.findall(r"[a-z]{4,}", t.lower()) if w not in STOP}
attr = collections.Counter(); ex = collections.defaultdict(list)
for r in acts:
    ow = W(r["obj"]); sc = collections.Counter()
    if ow:
        for p, t in zip(r["s"]["parts"], r["tags"]):
            ov = len(ow & W(p))
            if ov: sc[t] = max(sc[t], ov)
    if not sc: a = "unattributable (no prompt line shares a content word)"
    else:
        top = sc.most_common()
        a = top[0][0] if len(top) == 1 or top[0][1] > top[1][1] else "mixed (tie across " + "/".join(t for t, v in top if v == top[0][1]) + ")"
    attr[a] += 1; ex[a].append((r["kind"], r["obj"][:50]))
print("\nattribution of the acts by lexical overlap of act object with prompt lines:")
for a, v in attr.most_common(): print(f"  {v:3}  {100*v/len(acts):4.0f}%  {a}   e.g. {ex[a][:3]}")
by_kind = collections.defaultdict(collections.Counter)
for r in acts:
    ow = W(r["obj"]); hit = {t for p, t in zip(r["s"]["parts"], r["tags"]) if ow & W(p)}
    by_kind[r["kind"]]["has_overlap" if hit else "none"] += 1
print("\nby act kind: overlap with any prompt line:", {k: dict(v) for k, v in by_kind.items()})

# --- directive split: action-bearing vs opener-avoidance; Travis present ---
ACTION = re.compile(r"(lesson|You may take it up|OPEN THE BOOK|Enough -- you have worn|it is school|Chase it, read into it)", re.I)
OPENER = re.compile(r"^(Already used to open|Your thoughts today|Today's thoughts|You have already begun|Today your)")
def has(r, rx): return any(t == "directive" and rx.search(p) for p, t in zip(r["s"]["parts"], r["tags"]))
print("\ndirective split (act rate, all kinds / move+world):")
for name, f in (("action-bearing directive", lambda r: has(r, ACTION)), ("opener-avoidance line", lambda r: has(r, OPENER)),
                ("Travis present/just left", lambda r: any(re.match(r"(Travis is here|Right now: Travis)", p) for p in r["s"]["parts"]))):
    w = [r for r in rows if f(r)]; wo = [r for r in rows if not f(r)]
    d = sorted(rate([rng.choice(w) for _ in w]) - rate([rng.choice(wo) for _ in wo]) for _ in range(3000))
    print(f"  {name:<26} with {rate(w):5.1f}% / {mw(w):4.1f}% (n={len(w):3})  without {rate(wo):5.1f}% / {mw(wo):4.1f}% (n={len(wo):3})  diff {rate(w)-rate(wo):+5.1f} [{d[75]:+.1f}, {d[2925]:+.1f}]")
# within mid-thread only (the sample is 99% mid-thread): carry-line text as the structural source
mt = [r for r in rows if r["s"].get("mid_thread")]; print(f"mid-thread prompts {len(mt)}/{n}, act rate {rate(mt):.1f}%")
