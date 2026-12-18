"""Widen the act-verb sets after hand reading (first run's sets missed climb/step/tend/fetch/draft). Rewrites verdicts."""
import json,collections
extra=dict(move="climb step return slip wander leave make cross descend set get",fire="tend keep build rake",move_dest="slip trudge pull stand climb step",
  letterbox="carry fetch open",letter_travis="draft compose pen",read_book="continue turn return",cat_tend="scratch kneel settle reach",
  another_book="pull open turn",g_collect="fetch bring")
R=[json.loads(l) for l in open('replay.jsonl',encoding='utf-8')]
for x in R:
    if x['veto']=='no_my_clause':
        hit=[c for c in x['clauses'] if c['verb'] in extra.get(x['place'],'').split()]
        if hit:
            x['veto']='keep' if any(not c['neg'] and c['mod'] in('doing','means') for c in hit) else ('negated' if hit[0]['neg'] else hit[0]['mod'])
open('replay.jsonl','w',encoding='utf-8').write(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in R))
by=collections.defaultdict(collections.Counter)
for x in R: by[x['place']][x['veto']]+=1
json.dump(by,open('veto_counts.json','w'),indent=1)
T={}
for l in open('C:/Nascence/data/hands_trace.jsonl',encoding='utf-8',errors='replace'):
    try: r=json.loads(l)
    except ValueError: continue
    T[r['ts']]=r
def fam(p): return p[2:] if p.startswith('g_') else {'move':'move','cat_tend':'cat','fire':'fire','look':'look'}.get(p)
tot=collections.Counter()
for x in R:
    f=fam(x['place']); r=T.get(x['ts'])
    if f and r and any(h.get('hand')==f for h in r.get('hands') or []):
        k='garden' if x['place'].startswith('g_') else x['place']
        tot[(k,'veto' if x['veto']!='keep' else 'keep')]+=1
for k,c in by.items(): print(k,sum(c.values()),sum(n for a,n in c.items() if a!='keep'),end='; ')
print(); print(dict(tot))
