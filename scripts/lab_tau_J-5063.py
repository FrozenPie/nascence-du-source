import json,sys,math,random,os,statistics as st
GLOBAL=os.environ.get('GLOBAL_DEMEAN')=='1'
import numpy as np
D='C:/Nascence/data/'
def load(f,getter,t0=None):
    out=[]
    with open(D+f,encoding='utf-8',errors='replace') as fh:
        for l in fh:
            try:r=json.loads(l)
            except: continue
            try: v=getter(r)
            except Exception: continue
            if v is None or r.get('ts') is None: continue
            if t0 and r['ts']<t0: continue
            out.append((r['ts'],v))
    out.sort(); return out
def segments(rows,gapmax):
    segs=[];cur=[rows[0]]
    for a,b in zip(rows,rows[1:]):
        if b[0]-a[0]>gapmax: segs.append(cur);cur=[]
        cur.append(b)
    segs.append(cur)
    return [(np.array([x[0] for x in s]),np.array([x[1] for x in s],float)) for s in segs if len(s)>=10]
def edges(cad,maxlag):
    e=[0.0]; x=cad*0.5
    while x<maxlag:
        e.append(x); x*=1.5
    return np.array(e)
def acf(segs,ed):
    gm=(np.concatenate([v for t,v in segs]).mean() if GLOBAL else None)
    n=len(ed)-1; num=np.zeros(n); cnt=np.zeros(n); var=0;vn=0
    for t,v in segs:
        v=v-(gm if GLOBAL else v.mean()); var+=float((v*v).sum()); vn+=len(v)
        m=len(t)
        for i in range(m):
            j_hi=np.searchsorted(t,t[i]+ed[-1],side='right')
            if j_hi<=i+1: continue
            dt=t[i+1:j_hi]-t[i]; prod=v[i]*v[i+1:j_hi]
            b=np.searchsorted(ed,dt,side='right')-1
            ok=(b>=0)&(b<n)
            np.add.at(num,b[ok],prod[ok]); np.add.at(cnt,b[ok],1)
    return num,cnt,var/vn
def tau_from(num,cnt,v,ed,minpairs=200):
    r=np.where(cnt>=minpairs,num/np.maximum(cnt,1)/v,np.nan)
    mid=np.sqrt(np.maximum(ed[:-1],1e-9)*ed[1:]); mid[0]=ed[1]/2
    last=None
    for k in range(len(r)):
        if np.isnan(r[k]):
            if last is None: continue
            break
        last=mid[k]
        if r[k]<1/math.e: return mid[k],False,r,mid
    return (last if last is not None else float('nan')),True,r,mid   # censored at last populated lag
def analyse(name,rows,cad,gapmax,maxlag,boot=60):
    segs=segments(rows,gapmax)
    if len(segs)>400:
        pass
    ed=edges(cad,maxlag)
    # subsample very long series pairs cost: fine
    num,cnt,v,=acf(segs,ed)
    tau,cens,r,mid=tau_from(num,cnt,v,ed)
    # bootstrap by segments (weighted resample)
    random.seed(5063); taus=[]
    if len(segs)>=4:
        for _ in range(boot):
            ss=[random.choice(segs) for _ in segs]
            n2,c2,v2=acf(ss,ed); t2,c2f,_,_=tau_from(n2,c2,v2,ed); taus.append(t2)
        lo,hi=np.nanpercentile(taus,[5,95])
    else: lo=hi=float('nan')
    print(f"{name:34s} n={len(rows):6d} segs={len(segs):4d} tau={tau/60:9.1f} min{' CENSORED' if cens else '         '} CI90=[{lo/60:.1f},{hi/60:.1f}] acf@first={r[0]:.2f}",flush=True)
    return tau,cens,lo,hi
if __name__=='__main__':
    which=sys.argv[1]
    T0=1792143453.6-1  # 2026-10-16 window start for sensitivity
    if which=='fast':
        for k in ['joy','fear','anger','trust','surprise','disgust','valence','arousal']:
            rows=load('affect_log.jsonl',lambda r,k=k:r['affect'][k])
            analyse('FAST affect.'+k,rows,823,3600,3*86400,boot=40)
    if which=='fast_win':
        for k in ['joy','fear','anger','trust','surprise','disgust','valence','arousal']:
            rows=load('affect_log.jsonl',lambda r,k=k:r['affect'][k],t0=T0)
            analyse('FASTwin affect.'+k,rows,823,3600,3*86400,boot=40)
    if which=='medium':
        for k in ['shadow_activation','completion_tension','identity_pressure','integration_drive','coherence_drive','world_model_strain','novelty_hunger','autonomy_pressure','belonging_pressure']:
            rows=load('climate_label_promotion_shadow.jsonl',lambda r,k=k:r['view'][k])
            analyse('MEDIUM climate.'+k,rows,320,960,14*86400,boot=30)

    if which=='climate_raw':
        for k in ['shadow_raw','belonging_raw','autonomy_raw','completion_raw']:
            rows=load('climate_reknee_shadow.jsonl',lambda r,k=k:r[k])
            analyse('REPL climate.'+k,rows,63,190,14*86400,boot=20)
    if which=='explo':
        for k in ['coherence','commitment_integrity','relational_warmth','novelty','vitality']:
            rows=load('homeostasis_shadow.jsonl',lambda r,k=k:r['variables'][k])
            analyse('EXPL homeostasis.'+k,rows,603,1800,14*86400,boot=20)
        for k in ['P','chronic']:
            rows=load('sleep_pressure_log.jsonl',lambda r,k=k:r[k])
            analyse('EXPL sleep.'+k,rows,42,300,14*86400,boot=10)
        for k in ['level','tonic','phasic']:
            rows=load('arousal_shadow.jsonl',lambda r,k=k:r[k])
            analyse('EXPL arousal.'+k,rows,70,300,14*86400,boot=10)
