import json, statistics as st, collections, datetime, sys
S='C:/Users/USER/AppData/Local/Temp/claude/677b9276978c0f5e/c83e1bc5-0977-4113-b7b2-c478ed4ee3ec/scratchpad/'
NZ=datetime.timezone(datetime.timedelta(hours=13))
def ts(*a): return datetime.datetime(*a,tzinfo=NZ).timestamp()
def med(v): return st.median(v) if v else float('nan')
rows=[json.loads(l) for l in open(S+'J-5135_stage.jsonl',encoding='utf-8') if l.strip()]
t0=min(r['t_arrive'] for r in rows)-10
hot=[]
for l in open(S+'J-5135_lat.jsonl',encoding='utf-8'):
    try:c=json.loads(l)
    except Exception: continue
    if c.get('ts',0)>=t0 and str(c.get('node'))=='11433': hot.append(c)
C1=ts(2026,11,20,12,17); C2=ts(2026,11,24,16,2)
def g(r): return 'pre' if r['t_arrive']<C1 else ('mid' if r['t_arrive']<C2 else 'late')
print('rows',len(rows),collections.Counter(g(r) for r in rows))
out=[]
for r in rows:
    r['g']=g(r)
    for s in r['stages']:
        if s['s'] not in ('reflection','critic','executive','recall','buffer','perception'): continue
        a,b=s['a'],s['b']
        node={'reflection':'ReflectionNode','critic':'CriticNode','executive':'ExecutiveNode','recall':'RecallNode','buffer':'EpisodicBufferNode','perception':'PerceptionNode'}[s['s']]
        own=[c for c in hot if node in str(c['by']) and c['ts']-c['s']>=a-0.5 and c['ts']<=b+0.5]
        oth=[c for c in hot if node not in str(c['by']) and min(b,c['ts'])-max(a,c['ts']-c['s'])>0]
        othov=sum(min(b,c['ts'])-max(a,c['ts']-c['s']) for c in oth)
        out.append(dict(g=r['g'],cyc=r['cycle'][:8],t=r['t_arrive'],st=s['s'],wall=b-a,own=own,oth=oth,othov=othov))
for stg in ('reflection','critic','executive','recall','buffer','perception'):
    print('\n==',stg)
    for grp in ('pre','mid','late'):
        v=[o for o in out if o['st']==stg and o['g']==grp]
        if not v: continue
        cs=[c for o in v for c in o['own'] if 'pe_s' in c]
        ncall=[len(o['own']) for o in v]
        # per stage: slowest own call
        slow=[max(o['own'],key=lambda c:c['s']) for o in v if o['own']]
        slowc=[c for c in slow if 'pe_s' in c]
        print(' %-4s n=%2d wall med %5.1f | own calls/stage %s | models %s'%(grp,len(v),med([o['wall'] for o in v]),dict(collections.Counter(ncall)),dict(collections.Counter(c.get('model') for o in v for c in o['own']))))
        if cs:
            print('      per call(n=%d): pe med %5d max %5d | ec med %4d | pe_s %5.2f ec_s %5.2f compute %5.2f call_s %5.2f lost %5.2f | prefill tok/s %5.0f gen tok/s %5.1f'%(len(cs),med([c['pe'] for c in cs]),max(c['pe'] for c in cs),med([c['ec'] for c in cs]),med([c['pe_s'] for c in cs]),med([c['ec_s'] for c in cs]),med([c['pe_s']+c['ec_s'] for c in cs]),med([c['s'] for c in cs]),med([c['s']-c['pe_s']-c['ec_s'] for c in cs]),med([c['pe']/c['pe_s'] for c in cs if c['pe_s']>0.05]),med([c['ec']/c['ec_s'] for c in cs if c['ec_s']>0])))
        if slowc:
            print('      slowest call per stage: compute med %5.2f call_s med %5.2f lost med %5.2f'%(med([c['pe_s']+c['ec_s'] for c in slowc]),med([c['s'] for c in slowc]),med([c['s']-c['pe_s']-c['ec_s'] for c in slowc])))
        print('      other hot calls overlapping stage: stages with any %d/%d, overlap s med %5.1f mean %5.1f; who: %s'%(sum(1 for o in v if o['oth']),len(v),med([o['othov'] for o in v]),st.mean([o['othov'] for o in v]),collections.Counter(str(c['by']).split(':')[0][-28:] for o in v for c in o['oth']).most_common(6)))
print('\nper-cycle detail (reflection, critic):')
for o in out:
    if o['st'] in ('reflection','critic'):
        cs=o['own']
        print(' %s %s %-4s %-10s wall %5.1f own %s oth_ov %5.1f [%s]'%(datetime.datetime.fromtimestamp(o['t'],NZ).strftime('%m-%d %H:%M'),o['cyc'],o['g'],o['st'],o['wall'],['pe%d ec%d c%.1f s%.1f'%(c.get('pe',-1),c.get('ec',-1),c.get('pe_s',0)+c.get('ec_s',0),c['s']) for c in cs],o['othov'],','.join(sorted({str(c['by']).split('.')[-1][:22] for c in o['oth']}))))
