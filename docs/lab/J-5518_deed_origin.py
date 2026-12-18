# J-5518: read-only. Run from C:/Nascence/data (PYTHONIOENCODING=utf-8). Joins idle_prompt_samples to hands_trace; changes nothing.
import json,collections,re,bisect,time
H=[json.loads(l) for l in open('hands_trace.jsonl',encoding='utf-8') if l.strip()]
S=[json.loads(l) for l in open('idle_prompt_samples.jsonl',encoding='utf-8')]
H.sort(key=lambda r:r['ts']); ts=[h['ts'] for h in H]
t0=S[0]['ts']
W=[h for h in H if h['ts']>=t0]
def deed(h): return bool(h.get('acted') or h.get('hands') or h.get('dispatch'))
print('window rows',len(W),'with deed',sum(map(deed,W)),'act_kind',collections.Counter(h.get('act_kind') for h in W).most_common(9))
print('acted',collections.Counter(a for h in W for a in (h.get('acted') or [])).most_common(15))
J=[]
for s in S:
    i=bisect.bisect_left(ts,s['ts'])
    for h in H[i:i+3]:
        if h['ts']-s['ts']<180 and s['cycle'].startswith(h['cycle']): J.append((s,h));break
per=[(s,h) for s,h in J if 'every_n' in s['trigger']]
print('joined',len(J),'periodic',len(per),'periodic deeds',sum(deed(h) for s,h in per))

STOP=set('the a an my of to in on at and or it its this that with for from into out up down i me is are be one own some your'.split())
def words(t): return [w for w in re.findall(r'[a-z]{3,}',(t or '').lower()) if w not in STOP]
c=collections.Counter(); rows=[]
for s,h in J:
    if not deed(h): continue
    body='\n'.join(s['parts']).lower()
    fam=(h.get('acted') or [None])[0] or h.get('act_kind')
    ow=words(h.get('act_object'))
    if not ow: cls='no_object'
    else:
        hit=[w for w in ow if re.search(r'\b'+w[:5],body)]
        cls='object_in_prompt' if len(hit)==len(ow) else ('partly' if hit else 'not_in_prompt')
    per_='every_n' in s['trigger']
    if per_: c[(('observe/look' if fam in('observe','look') else 'other'),cls)]+=1
    if fam not in('observe','look'):
        where=[p[:45].replace('\n',' ') for p in s['parts'] if any(re.search(r'\b'+w[:5],p.lower()) for w in ow)]
        rows.append((time.strftime('%m-%d %H:%M',time.localtime(h['ts'])),fam,h.get('act_object'),cls,where[:3],h.get('intention','')[:90]))
print(c)
print(len(rows))
for r in rows: print(r)

print('--- NULL')
import random
random.seed(5518)
D=[(s,h) for s,h in J if h.get('acted') and words(h.get('act_object'))]
def full(body,h): return all(re.search(r'\b'+w[:5],body) for w in words(h['act_object']))
B=['\n'.join(s['parts']).lower() for s,_ in J]
for name,sel in (('look',lambda f:f in('observe','look')),('other',lambda f:f not in('observe','look'))):
    d=[(s,h) for s,h in D if sel(h['acted'][0])]
    real=sum(full('\n'.join(s['parts']).lower(),h) for s,h in d)
    null=sum(full(random.choice(B),h) for s,h in d for _ in range(200))/200
    print(name,len(d),'real',real,'shuffled',round(null,1))
a=[h for h in W if h.get('acted')]
print('rows',len(W),'acted',len(a),'non-look',sum(1 for h in a if set(h['acted'])-{'observe','look'}))
bj=[(s,h) for s,h in J if re.search(r'bored|stale|same ground|circling|gone round|something else entirely|different direction','\n'.join(s['parts']),re.I)]
print('prompts w boredom-like wording',len(bj),'of',len(J),'acted',sum(bool(h.get('acted')) for s,h in bj))
