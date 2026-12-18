import json,random,time,re,sys,collections
sys.stdout=open(sys.argv[1],'w',encoding='utf-8')
R=[json.loads(l) for l in open('data/logs/follow_line_shadow.jsonl',encoding='utf-8') if l.strip()]
since=time.mktime((2026,12,7,0,0,0,0,0,-1))
calls=[]; total=0; q_type=collections.Counter()
for r in R:
    if r.get('kind')!='would_return' or r['ts']<since: continue
    j=r.get('judged') or {}; c=r.get('cargo') or {}; ag=c.get('against') or {}
    parts=j.get('c_parts') or ([{'c':j.get('c'),'how':j.get('c_how'),'grounds':list(range(1,len(c.get('grounds') or [])+1))}] if j.get('c') not in (None,'skipped') else [])
    said=[p for p in ag.get('parts',[]) if p.get('text')] if ag.get('parts') else ([ag] if ag.get('text') else [])
    for i,p in enumerate(parts):
        total+=1
        if p['c']!='yes': continue
        obj=said[i] if i<len(said) else {}
        calls.append((r,p,obj,len(said)==len(parts)))
print('TOTAL',total,'yes',len(calls))
random.seed(6304)
for n,(r,p,obj,al) in enumerate(random.sample(calls,30),1):
    c=r['cargo']; g=c.get('grounds') or []
    print(f"\n=== S{n:02d} q_id={r['q_id']} ts={r['ts']} aligned={al} how={p.get('how')}")
    print('CLAIM:',r['q'])
    print('OBJ:',obj.get('text'),'| scope:',obj.get('scope'),'| cites',obj.get('cites'))
    for k in (obj.get('cites') or [])[:3]:
        if 0<k<=len(g): print(f'  [{k}]', g[k-1].get('text','').replace('\n',' '))
