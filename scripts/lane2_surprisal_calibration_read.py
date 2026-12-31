"""Read-only calibration read of lane2's shadow surprisal_prior against later held/broke verdicts (J-5272, J-5587).

Usage: python scripts/lane2_surprisal_calibration_read.py [path/to/lane2_shadow.jsonl]
A later tick row carrying prior_verdict is joined to the earlier tick by judged_expect text and judged_age_s.
The "new since" split is at the F-6451 read (2026-12-07).
"""
import json,collections,random,sys,datetime as dt
rows=[json.loads(l) for l in open(sys.argv[1] if len(sys.argv)>1 else 'data/lane2_shadow.jsonl',encoding='utf-8') if l.strip()]
by=collections.defaultdict(list)
for r in rows:
    if r.get('expect_next'): by[r['expect_next']].append(r)
pairs={}; diffs=[]
for L in rows:
    if L.get('prior_verdict') not in ('held','broke') or not L.get('judged_expect') or L.get('judged_age_s') is None: continue
    t=L['ts']-L['judged_age_s']
    c=[E for E in by.get(L['judged_expect'],[]) if E['ts']<L['ts']]
    if not c: continue
    E=min(c,key=lambda E:abs(E['ts']-t))
    if abs(E['ts']-t)>180 or not E.get('surprisal_prior') or E['surprisal_prior'].get('p_held') is None: continue
    if id(E) not in pairs: pairs[id(E)]=(E,int(L['prior_verdict']=='held')); diffs.append(abs(E['ts']-t))
P=sorted(pairs.values(),key=lambda x:x[0]['ts'])
def auc(d):
    a=[s for s,y in d if y]; b=[s for s,y in d if not y]
    if not a or not b: return float('nan')
    return sum((x>z)+0.5*(x==z) for x in a for z in b)/(len(a)*len(b))
def day(t): return dt.datetime.fromtimestamp(t).strftime('%m-%d')
def rep(name,S):
    if not S: print(name,'n=0'); return
    d=[(E['surprisal_prior']['p_held'],y) for E,y in S]
    base=sum(y for _,y in d)/len(d)
    cl=collections.defaultdict(list)
    for E,y in S: cl[E['expect_next']].append((E['surprisal_prior']['p_held'],y))
    k=list(cl); random.seed(1); bs=[]
    for _ in range(1000):
        v=auc([p for c in random.choices(k,k=len(k)) for p in cl[c]])
        if v==v: bs.append(v)
    bs.sort()
    br=sum((p-y)**2 for p,y in d)/len(d); b0=sum((base-y)**2 for _,y in d)/len(d)
    ci=(round(bs[int(.025*len(bs))],3),round(bs[int(.975*len(bs))],3)) if bs else None
    print(f"{name}: n={len(d)} uniq={len(k)} held={base:.3f} AUC={auc(d):.3f} CI(text-cluster)={ci} Brier={br:.3f} base_Brier={b0:.3f} {day(S[0][0]['ts'])}..{day(S[-1][0]['ts'])}")
    for lo,hi in ((0,.2),(.2,.6),(.6,.9),(.9,1.01)):
        x=[(p,y) for p,y in d if lo<=p<hi]
        if x: print(f"   bin {lo}-{hi}: n={len(x)} mean_p={sum(p for p,_ in x)/len(x):.2f} held={sum(y for _,y in x)/len(x):.3f}")
cut=dt.datetime(2026,12,7,0,35,tzinfo=dt.timezone.utc).timestamp()
print('prior rows',sum(1 for r in rows if r.get('surprisal_prior')),'max match diff s',round(max(diffs,default=0),1))
rep('all',P)
rep('new since F-6451',[x for x in P if x[0]['ts']>cut])
rep('up to F-6451',[x for x in P if x[0]['ts']<=cut])
for f in ('trivial_prediction','heard_steady_sound'):
    on=[x for x in P if x[0].get(f)]; off=[x for x in P if not x[0].get(f)]
    print(f,'fired on',len(on),'held',round(sum(y for _,y in on)/len(on),3) if on else None)
    rep('unflagged by '+f,off)
