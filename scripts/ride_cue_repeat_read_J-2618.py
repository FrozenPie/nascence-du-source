"""J-2618 read-only: per-loop cue_hash repetition from coupling_ride rows (Lens 4 miss ceiling)."""
import json,sys,collections
sys.stdout.reconfigure(encoding='utf-8')
P='data/memory_service_shadow.jsonl'
rows=[]
for l in open(P,encoding='utf-8',errors='replace'):
    try:r=json.loads(l)
    except Exception:continue
    v=r.get('value')
    if r.get('kind')=='coupling_ride' and isinstance(v,dict) and v.get('cue_hash'):
        rows.append((r['ts'],r.get('stop'),r.get('line'),v['cue_hash'],tuple(v.get('slots_filled') or ())))
rows.sort()
def stats(items,label):
    n=len(items);d=len({h for _,h in items})
    last={};seen24=0
    for t,h in items:
        if h in last and t-last[h]<=86400:seen24+=1
        last[h]=t
    print(f"{label:28s} rides={n:6d} distinct={d:6d} repeat={1-d/n if n else 0:.3f} seen24h={seen24/n if n else 0:.3f}")
by=collections.defaultdict(list)
for t,s,l,h,sl in rows:
    by[s].append((t,h))
print("PER STOP (one count per ride row)")
for s,i in sorted(by.items(),key=lambda x:-len(x[1])):stats(i,str(s))
print("ALL");stats([(t,h) for t,_,_,h,_ in rows],'all')
byl=collections.defaultdict(list)
for t,s,l,h,sl in rows:byl[l].append((t,h))
print("PER LINE")
for s,i in sorted(byl.items(),key=lambda x:-len(x[1])):stats(i,str(s))
bs=collections.defaultdict(list)
for t,s,l,h,sl in rows:
    for x in (sl or ('<none>',)):bs[(s,x)].append((t,h))
print("PER STOP x SLOT (multi-slot counted per slot)")
for s,i in sorted(bs.items(),key=lambda x:-len(x[1])):stats(i,str(s))
print("ASK-LEVEL (rows with same stop+hash within 5s collapsed to one ask)")
ask=collections.defaultdict(list);lastk={}
for t,s,l,h,sl in rows:
    k=(s,h)
    if k in lastk and t-lastk[k]<=5:continue
    lastk[k]=t;ask[s].append((t,h))
for s,i in sorted(ask.items(),key=lambda x:-len(x[1])):stats(i,str(s))
allask=sorted(x for i in ask.values() for x in i);stats(allask,'all asks')
import datetime
print("asks/day",len(allask)/30, "follow asks/day",len(ask['follow'])/30)
