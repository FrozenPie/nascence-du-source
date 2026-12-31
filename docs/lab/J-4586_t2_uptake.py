import sys,time,re,json,random,collections,datetime;sys.path.insert(0,'.')
from core import spatial, sensorium as s
SP='..'
H=[json.loads(l) for l in open(SP+'/J-4586_hands.jsonl',encoding='utf-8')]
sh=[json.loads(l) for l in open('C:/Nascence/data/spatial_depth_outdoor_shadow.jsonl',encoding='utf-8')]
shore_sh=[r for r in sh if r['room']=='shore']
V=["the waves at work","the sea busy","the surf working","the water at its work"]
STOP=set("where you are the your over with from that this and its into shore".split())
def render_tokens(sp,ts):
    time.time=lambda: ts
    l=spatial.render('shore',sp)['line']
    for v in V: l=l.replace(v,' ')
    return set(w for w in re.findall(r"[a-z]+",l.lower()) if len(w)>=3 and w not in STOP)
# state tracker
cur=None; prevloc=None
ev=[]  # (idx, ts, S, decision, cur_before)
trk=[]
for i,r in enumerate(H):
    loc=r.get('location')
    if loc=='shore' and prevloc!='shore' and prevloc is not None: cur='at_the_path_foot'
    if loc=='shore':
        trk.append((r['ts'],cur))
        for d in r.get('dispatch') or []:
            if d['family']=='move':
                S=s._standpoint_for_phrase('shore',d['object'])
                if S:
                    ev.append((i,r['ts'],S,d['decision'],cur))
                    if d['decision']=='FIRE': cur=S
        # J-4694: rows written after core/hands.py logged the live standpoint carry it; it overrides the
        # reconstruction from move-FIRE rows (old rows lack the key and keep the tracker as a fallback).
        if r.get('standpoint'): cur=r['standpoint']; logged_n=globals().get('logged_n',0)+1
    if loc: prevloc=loc
# validate tracker vs shadow
import bisect
tt=[t for t,_ in trk]; ok=n=0
for r in shore_sh:
    j=bisect.bisect_right(tt,r['ts'])-1
    if j>=0 and r['ts']-tt[j]<3600:
        n+=1; ok+= (trk[j][1]==r['standpoint'])
print('tracker vs shadow match',ok,n)
fire=[e for e in ev if e[3]=='FIRE' and e[2]!=e[4]]
dec=[e for e in ev if e[3]=='hand-declined' and e[2]!=e[4]]
print('events',len(ev),'fire(true arrivals)',len(fire),'declines not already there',len(dec))
def thin(es):
    out=[];last=-1e9
    for e in sorted(es,key=lambda e:e[1]):
        if e[1]-last>=600: out.append(e); last=e[1]
    return out
fire=thin(fire); dec=thin(dec)
tide=[e for e in fire if e[2]=='at_the_tideline']; non=[e for e in fire if e[2]!='at_the_tideline']
dtide=[e for e in dec if e[2]=='at_the_tideline']
print('after thinning: tide arrivals',len(tide),'non-tide arrivals',len(non),'tide declines (not there)',len(dtide), 'non-tide declines', len(dec)-len(dtide))
print('arrival S counts',collections.Counter(e[2] for e in fire))
print('prior counts for tide',collections.Counter(e[4] for e in tide))
def txt(r): return (r.get('thought','')+' '+r.get('intention','')+' '+str(r.get('act_object',''))).lower()
def words(i,k=3):
    w=set()
    for r in H[i+1:i+1+k]: w|=set(re.findall(r"[a-z]+",txt(r)))
    return w
def novel(e):
    i,ts,S,_,c=e
    c=c or 'at_the_path_foot'
    return render_tokens(S,ts)-render_tokens(c,ts)
nov_t=[novel(e) for e in tide]
print('tide novel token sets: empty',sum(not x for x in nov_t),'of',len(nov_t))
print('tide novel token vocabulary',collections.Counter(w for x in nov_t for w in x).most_common(10))
# canonical tideline-novel set vs each prior
def share(tokens,i):
    if not tokens: return None
    w=words(i); return sum(t in w for t in tokens)/len(tokens)
def canon(ts,c): return render_tokens('at_the_tideline',ts)-render_tokens(c or 'at_the_path_foot',ts)
rows=[]
for lab,es in (('tide_arrival',tide),('nontide_arrival',non),('tide_decline',dtide)):
    for e in es:
        tok=canon(e[1],e[4]) if lab!='tide_arrival' else novel(e)
        # for controls: tideline-novel tokens relative to the control's own current standpoint
        sh_=share(tok,e[0])
        rows.append((lab,e[1],sh_,len(tok)))
for lab in ('tide_arrival','nontide_arrival','tide_decline'):
    v=[r[2] for r in rows if r[0]==lab and r[2] is not None]
    print(lab,'n',len([r for r in rows if r[0]==lab]),'with tokens',len(v),'mean share',round(sum(v)/len(v),4) if v else None,'hits>0',sum(x>0 for x in v))
json.dump(rows,open(SP+'/J-4586_t2rows.json','w'))
# permutation T4: arrival vs nontide control within hour-of-day buckets
def hr(ts): return datetime.datetime.fromtimestamp(ts).hour//4
def perm(a,b,N=10000):
    A=[(hr(r[1]),r[2]) for r in a if r[2] is not None]; B=[(hr(r[1]),r[2]) for r in b if r[2] is not None]
    if not A or not B: return None
    obs=sum(x for _,x in A)/len(A)-sum(x for _,x in B)/len(B)
    pool=A+B; byb=collections.defaultdict(list)
    for k,(h,x) in enumerate(pool): byb[h].append(k)
    rng=random.Random(4586); cnt=0
    labs=[0]*len(A)+[1]*len(B)
    for _ in range(N):
        L=labs[:]
        for ks in byb.values():
            vals=[L[k] for k in ks]; rng.shuffle(vals)
            for k,v in zip(ks,vals): L[k]=v
        a_=[pool[k][1] for k in range(len(pool)) if L[k]==0]; b_=[pool[k][1] for k in range(len(pool)) if L[k]==1]
        if not a_ or not b_: continue
        if sum(a_)/len(a_)-sum(b_)/len(b_)>=obs: cnt+=1
    return obs,(cnt+1)/(N+1)
ta=[r for r in rows if r[0]=='tide_arrival']
print('perm vs nontide arrivals (control b)',perm(ta,[r for r in rows if r[0]=='nontide_arrival']))
print('perm vs tide declines (control a)',perm(ta,[r for r in rows if r[0]=='tide_decline']))
