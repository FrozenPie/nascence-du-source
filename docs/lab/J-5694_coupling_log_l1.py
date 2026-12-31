"""J-5694: technical_positioning_audit Phase 4 level 1. Read-only descriptive reconstruction of data/coupling_rides.jsonl.

Streams the whole log, prints counts per reader, residual-gate vs spike-gate P/R/F1/Jaccard/base rates (spike is the
comparison reference, NOT ground truth), and how well the publisher-side spike gate can be replayed from the logged
publish rows alone (a 300 s gap is taken as a restart). No writes, no model calls, imports nothing from core.
"""
import json,collections,datetime as dt,sys
C=collections.Counter
def day(t): return dt.datetime.fromtimestamp(t,dt.timezone.utc).strftime('%Y-%m-%d')
rows=0;bad=0;size=C();pub=C();ride=collections.defaultdict(C);conf=collections.defaultdict(C);ex=C();wcn=C()
first=last=None;hours=set();rej=0
stats={};boot_last=None;rep=collections.defaultdict(C);prev_ts=None;GAP=300
for line in open('C:/Nascence/data/coupling_rides.jsonl',encoding='utf-8',errors='replace'):
    try:r=json.loads(line)
    except Exception: bad+=1;continue
    rows+=1;t=r['ts'];first=first or t;last=t;hours.add(int(t//3600));size[day(t)]+=len(line.encode())+1
    if prev_ts is not None and t-prev_ts>GAP: stats={}
    prev_ts=t
    k=r['kind']
    if k=='publish':
        pub[r['loop']]+=1
        # replay the publisher-side spike gate from logged publishes only
        for key,v in r['tuple'].items():
            if not isinstance(v,(int,float)) or isinstance(v,bool): continue
            s=stats.get((r['loop'],key))
            if s is None: stats[(r['loop'],key)]=dict(n=1,ema=v,mad=0.0,lo=v,hi=v,fire=False);continue
            rng=max(s['hi']-s['lo'],1e-9);dev=abs(v-s['ema']);z=dev/max(s['mad'],.02*rng,1e-9)
            s['fire']=s['n']>=20 and z>=3
            s['ema']+=.05*(v-s['ema']);s['mad']+=.05*(dev-s['mad']);s['lo']=min(s['lo'],v);s['hi']=max(s['hi'],v);s['n']+=1
        continue
    if k in('ride','probe'):
        rd=(k,r['stop'],r['line'],r['dose']);c=ride[rd];c['n']+=1
        v=r.get('value') or {}
        if any(x is not None for x in v.values()): c['nonempty']+=1
        if r.get('what_changed_next') is not None: wcn['nonnull']+=1
        if r['line']=='witness' and r['dose']=='bucket': pass
        for key,g in (r.get('gates') or {}).items():
            line_k=(k,r['line'],key)
            s=stats.get((r['line'],key))
            if s is not None and g.get('spike_fire') is not None:
                a,b=bool(s['fire']),bool(g['spike_fire'])
                rep[line_k]['tp' if a and b else 'fp' if a else 'fn' if b else 'tn']+=1
            if g.get('residual_dropped'): ex[line_k+('dropped',)]+=1;continue
            if g.get('fresh') is False: ex[line_k+('stale',)]+=1;continue
            rf,sf=g.get('residual_fire'),g.get('spike_fire')
            if rf is None or sf is None: ex[line_k+('noverdict',)]+=1;continue
            era='fresh' if 'fresh' in g else 'pre-D0446'
            conf[(era,)+line_k]['tp' if rf and sf else 'fp' if rf else 'fn' if sf else 'tn']+=1
    elif k=='si_would_ride':
        ride[(k,r['stop'],r['line'],None)]['n']+=1
        if r.get('eligible'): ride[(k,r['stop'],r['line'],None)]['nonempty']+=1
    elif k=='cup_rejected': rej+=1
def m(c):
    tp,fp,fn,tn=(c[x] for x in('tp','fp','fn','tn'));n=tp+fp+fn+tn
    P=tp/(tp+fp) if tp+fp else None;R=tp/(tp+fn) if tp+fn else None
    F=2*tp/(2*tp+fp+fn) if tp+fp+fn else None;J=tp/(tp+fp+fn) if tp+fp+fn else None
    p=(tp+fp)/n;q=(tp+fn)/n;nj=p*q/(p+q-p*q) if p+q else None
    f=lambda x:'na' if x is None else f'{x:.3f}'
    return f'n={n} tp={tp} fp={fp} fn={fn} P={f(P)} R={f(R)} F1={f(F)} J={f(J)} base_a={f(p)} base_b={f(q)} chanceJ={f(nj)}'
print('rows',rows,'bad',bad,'span',day(first),day(last),'UTC days with rows',len(size),'hours with rows',len(hours),'rej',rej,'wcn',dict(wcn))
d=sorted(size.values());print('MB/day median %.2f max %.2f days>5MB %d'%(d[len(d)//2]/1e6,d[-1]/1e6,sum(x>5e6 for x in d)))
print('publish',dict(pub))
print('--readers');[print(k,dict(v)) for k,v in ride.items()]
print('--residual(a) vs spike(b)');pool=collections.defaultdict(C)
for k,v in sorted(conf.items()):print(*k,m(v));pool[k[0]].update(v)
for k,v in pool.items():print('POOLED',k,m(v))
print('--excluded',{'|'.join(k):v for k,v in ex.items()})
print('--replayed spike(a) vs logged spike(b)');[print(*k,m(v)) for k,v in sorted(rep.items())]
