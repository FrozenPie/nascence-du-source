import json, re, random, sys, collections, datetime
sys.stdout.reconfigure(encoding="utf-8")
D = "C:/Nascence/data/"
OUT = "C:/Users/USER/AppData/Local/Temp/claude/s/821543814325/scratchpad/r3_sample.txt"
WEAK = re.compile(r"\b(perhaps|maybe|might|could|would like to|i wonder|someday|one day)\b", re.I)
PATS = collections.OrderedDict([
    ("tomorrow I", r"\btomorrow,? i\b"),
    ("tomorrow (any)", r"\btomorrow\b"),
    ("later I will/'ll", r"\blater,? i(?: will|'ll| shall)\b"),
    ("when the X .. I will/'ll/shall", r"\bwhen (?:the|my) \w+[^.!?]{0,80}?\bi(?: will|'ll| shall)\b"),
    ("once I", r"\bonce i\b"),
    ("after I", r"\bafter i\b"),
    ("next time I", r"\bnext time,? i\b"),
    ("in the morning I", r"\bin the morning,? i\b"),
    ("someday I", r"\bsomeday,? i\b"),
    ("one day I will", r"\bone day,? i(?: will|'ll| shall)\b"),
    ("I must remember to", r"\bi must remember to\b"),
    ("I should remember to", r"\bi should remember to\b"),
    ("I mean to", r"\bi mean to\b"),
    ("I intend to", r"\bi intend to\b"),
    ("I will/shall ... later/soon/tonight/at dawn", r"\bi(?: will|'ll| shall)\b[^.!?]{0,80}?\b(?:later|soon|tonight|at dawn|at dusk|when the)\b"),
    ("before I leave/sleep/go", r"\bbefore i (?:leave|sleep|go|rest)\b"),
])
PATS = {k: re.compile(v, re.I) for k, v in PATS.items()}
CORE = [k for k in PATS if k != "tomorrow (any)"]

def day(ts): return datetime.datetime.fromtimestamp(ts).strftime("%Y-%m-%d")

def load(fn):
    rows = []
    with open(D + fn, encoding="utf-8", errors="replace") as f:
        for l in f:
            try: rows.append(json.loads(l))
            except Exception: pass
    return rows

# ---- 1. decision trace
ht = load("hands_trace.jsonl")
print("hands_trace rows", len(ht), day(ht[0]["ts"]), "->", day(ht[-1]["ts"]))
wd = [r for r in ht if "dispatch" in r]
print(" rows with dispatch field", len(wd), "first", day(wd[0]["ts"]) if wd else None,
      "| nonempty", sum(1 for r in wd if r["dispatch"]))
ver = collections.Counter(); weakfam = collections.Counter(); weakrows = []
for r in wd:
    for d in r["dispatch"] or []:
        v = d.get("decision", "")
        v2 = re.sub(r":.*", ":x", v)
        ver[v2] += 1
        if v == "DROP-weak-intent":
            weakfam[d.get("family")] += 1; weakrows.append((r, d))
tot = sum(ver.values())
print(" total verdict rows", tot)
for k, v in ver.most_common(): print(f"   {k:28s}{v:7d} {100*v/tot:5.1f}%")
print(" DROP-weak-intent by family:", weakfam.most_common(12))
print(" thoughts with >=1 weak drop:", len({id(r) for r, _ in weakrows}))
random.seed(6404)
for r, d in random.sample(weakrows, min(8, len(weakrows))):
    sents = [s for s in re.split(r"(?<=[.!?;])\s+", r.get("thought", "") + " " + r.get("intention", "")) if WEAK.search(s)]
    print(f"   [{d.get('family')}/{d.get('object')}] {(sents[0] if sents else '?')[:150]}")
# weak-drop thoughts where nothing else fired
alone = sum(1 for r in {id(r): r for r, _ in weakrows}.values() if not any(d.get("decision") in ("FIRE",) or d.get("decision", "").startswith("STAGE") for d in r["dispatch"]))
print(" weak-drop thoughts with no FIRE/STAGE in same cycle:", alone)

# ---- 2. patterns
def census(rows, name, textf):
    n = len(rows); print(f"\n{name}: {n} thoughts, {day(rows[0]['ts'])} -> {day(rows[-1]['ts'])}, days={len({day(r['ts']) for r in rows})}")
    hit = []
    for k, p in PATS.items():
        c = sum(1 for r in rows if p.search(textf(r)))
        print(f"   {k:44s}{c:6d}  {1000*c/n:6.2f}/1k")
    for r in rows:
        t = textf(r)
        ks = [k for k in CORE if PATS[k].search(t)]
        if ks: hit.append((r, ks))
    print(f"   ANY core pattern: {len(hit)}  {1000*len(hit)/n:.2f}/1k ; distinct texts {len({textf(r) for r,_ in hit})}")
    return hit

ml = [r for r in load("monologue_log.jsonl") if r.get("thought")]
tf_m = lambda r: (r.get("thought") or "") + " || " + (r.get("intention") or "")
census(ml, "monologue_log.jsonl", tf_m)
ht2 = [r for r in ht if r.get("thought")]
tf_h = lambda r: (r.get("thought") or "") + " || " + (r.get("intention") or "")
hit = census(ht2, "hands_trace.jsonl (thought+intention)", tf_h)
hd = [x for x in hit if "dispatch" in x[0]]
print(" hits in dispatch-era rows:", len(hd))

# ---- 3. sample 60 from hands_trace hits (dedupe by text), dispatch-era preferred
seen = set(); pool = []
for r, ks in (hd if len(hd) >= 60 else hit):
    t = tf_h(r)
    if t in seen: continue
    seen.add(t); pool.append((r, ks))
random.seed(6404)
samp = random.sample(pool, min(60, len(pool)))
with open(OUT, "w", encoding="utf-8") as f:
    for i, (r, ks) in enumerate(samp):
        disp = "; ".join(f"{d.get('family')}:{d.get('decision')}:{d.get('object')}" for d in (r.get("dispatch") or [])) or ("-none-" if "dispatch" in r else "-no field-")
        f.write(f"#{i} {day(r['ts'])} loc={r.get('location')} pats={ks}\n T: {r.get('thought')}\n I: {r.get('intention')}\n act={r.get('act_kind')}/{r.get('act_object')} acted={r.get('acted')} DISP: {disp}\n\n")
print("sample written", len(samp), "pool", len(pool), OUT)
