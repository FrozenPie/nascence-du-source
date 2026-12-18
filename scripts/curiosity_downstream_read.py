import json, re, ast, datetime as dt, collections, statistics as st, sys
sys.stdout.reconfigure(encoding='utf-8')
NZ = dt.timezone(dt.timedelta(hours=13))
T = lambda *a: dt.datetime(*a, tzinfo=NZ).timestamp()
P = [('A pre-no-cut  11-20..11-24 18:15', T(2026,11,20), T(2026,11,24,18,15)),
     ('B whole essays 11-24 18:15..11-25 20:35', T(2026,11,24,18,15), T(2026,11,25,20,35)),
     ('C fixed        11-25 20:35..now', T(2026,11,25,20,35), 9e12)]
def per(ts):
    for i, (_, a, b) in enumerate(P):
        if a <= ts < b: return i
def load(p):
    out = []
    for l in open(p, encoding='utf-8', errors='replace'):
        try: out.append(json.loads(l))
        except Exception: pass
    return out
def aslist(v):
    if isinstance(v, list): return [str(x) for x in v]
    try:
        x = ast.literal_eval(v); return [str(y) for y in x] if isinstance(x, list) else []
    except Exception: return []
tok = lambda s: {w for w in re.findall(r"[a-z]{4,}", s.lower())}
jac = lambda a, b: len(a & b) / max(1, len(a | b))
print('=== CURIOSITY (data/curiosity_log.jsonl)')
cl = load('C:/Nascence/data/curiosity_log.jsonl')
g = collections.defaultdict(list)
for r in cl:
    i = per(r.get('ts', 0))
    if i is not None: g[i].append(aslist(r.get('questions')))
SELF = re.compile(r"\b(i|my|me|myself|du|his own|self)\b", re.I)
for i, (nm, _, _) in enumerate(P):
    runs = g[i]; qs = [q for r in runs for q in r]
    if not runs: print(nm, 'no runs'); continue
    rep = 0; tot = 0
    for a, b in zip(runs, runs[1:]):
        pa = [tok(x) for x in a]
        for q in b:
            tot += 1; rep += any(jac(tok(q), x) >= 0.6 for x in pa)
    first = [r[0] for r in runs if r]
    uniq_first = len({' '.join(sorted(tok(q))) for q in first})
    words = collections.Counter(w for q in qs for w in tok(q))
    print(f"{nm}: runs {len(runs)} empty {sum(1 for r in runs if not r)} q/run {len(qs)/len(runs):.1f} | repeats-prev-run {rep/max(1,tot):.0%} | distinct first-questions {uniq_first}/{len(first)} | first-person {sum(1 for q in qs if SELF.search(q))/max(1,len(qs)):.0%} | top words {[w for w,_ in words.most_common(8)]}")
    for q in first[len(first)//4::max(1, len(first)//4)][:3]: print('     e.g.', q[:150])
print('=== FRONTIER (data/frontier.json), questions born per period by source')
fr = json.load(open('C:/Nascence/data/frontier.json', encoding='utf-8'))['questions']
for i, (nm, _, _) in enumerate(P):
    rs = [q for q in fr if per(q.get('born', 0)) == i]
    hrs = None
    src = collections.Counter(q.get('source') for q in rs)
    print(nm, 'born', len(rs), dict(src.most_common(6)))
    for s in ('curiosity', 'asked'):
        ss = [q for q in rs if q.get('source') == s]
        if not ss: continue
        ln = [q for q in ss if isinstance(q.get('line'), dict)]
        states = collections.Counter((q['line'].get('state')) for q in ln)
        cargo = collections.Counter((q['line'].get('cargo') or {}).get('status') for q in ln)
        sup = collections.Counter(((q['line'].get('stops') or {}).get('why') or {}).get('supports') for q in ln)
        gr = collections.Counter(((q['line'].get('stops') or {}).get('grounds') or {}).get('outcome') for q in ln)
        print(f"   {s}: n {len(ss)} status {dict(collections.Counter(q.get('status') for q in ss))} offered>0 {sum(1 for q in ss if q.get('offers',0)>0)} encounters>1 {sum(1 for q in ss if q.get('encounters',0)>1)} | followed-line {len(ln)} state {dict(states)} grounds {dict(gr)} why {dict(sup)} cargo {dict(cargo)}")
print('=== SELF-RELATE (data/self_relate_shadow.jsonl)')
sr = load('C:/Nascence/data/self_relate_shadow.jsonl')
for i, (nm, _, _) in enumerate(P):
    rs = [r for r in sr if per(r.get('ts', 0)) == i]
    if not rs: print(nm, 'none'); continue
    org = collections.Counter(o for r in rs for o in r.get('origins', []))
    third = sum(1 for r in rs if re.search(r"\b(he|his|him)\b", r.get('relation', ''), re.I) and not re.search(r"\b(I|my)\b", r.get('relation', '')))
    pairs = [jac(tok(a.get('relation','')), tok(b.get('relation',''))) for a, b in zip(rs, rs[1:])]
    print(f"{nm}: n {len(rs)} connects {sum(1 for r in rs if r.get('connects'))} n_world med {st.median(r.get('n_world',0) for r in rs)} origins {dict(org)} | third-person {third} | similarity to previous med {st.median(pairs) if pairs else 0:.2f}")
    for r in rs[-2:]: print('     e.g.', r.get('relation', '')[:230])
