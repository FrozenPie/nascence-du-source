import json,collections as C,bisect,datetime as dt
D='C:/Nascence/data/'
def L(n):
    out=[]
    for l in open(D+n+'.jsonl',encoding='utf-8'):
        try: out.append(json.loads(l))
        except Exception: pass
    return sorted(out,key=lambda r:r.get('ts',0))
d=lambda t:dt.datetime.fromtimestamp(t).strftime('%m-%d %H:%M')
g=L('cat_presence_gauge');lp=[r for r in L('cat_loop_ledger') if 'tuple' in r];sk=L('cat_seek_ledger');rx=L('cat_reactions');hu=L('cat_hunt_ledger');so=L('cat_sound_ledger')
s1=[r['ts'] for r in sk if r.get('step')==1];s2=[r['ts'] for r in sk if r.get('step')==2]
print('seek last step1',d(max(s1)),'first step2',d(min(s2)))
F=1794942950; print('flip used',d(F))
VIS={"study":{"by_the_fire","windowsill","on_the_desk","on_your_lap","doorstep","indoors","under_desk","mantel"},"garden":{"garden","garden_wall","doorstep"},"shore":{"shore"},"wood":{"wood"}}
HID={"under_the_bed","cupboard_top","lean_to","wood_shed","hedge_bottom","water_butt_lid","roof","neighbours_wall"}
print('== gauge hourly point samples (waking)')
S={}
for nm,rs in (('pre',[r for r in g if r['ts']<F]),('post',[r for r in g if r['ts']>=F])):
    n=len(rs);pl=C.Counter(r['his_place'] for r in rs)
    co={p:sum(r['her_location'] in VIS.get(p,()) for r in rs if r['his_place']==p)/c for p,c in pl.items()}
    S[nm]=(n,pl,co)
    tot=sum(r['her_location'] in VIS.get(r['his_place'],()) for r in rs)/n
    ds=sum(r['her_location']=='doorstep' for r in rs)/n
    dsco=sum(r['her_location']=='doorstep' and r['his_place'] in('study','garden') for r in rs)/n
    hid=sum(r['her_location'] in HID for r in rs)/n
    nd=[r for r in rs if r['her_location']!='doorstep']
    print(nm,'n',n,'co %.3f hidden %.3f doorstep %.3f doorstep-co %.3f co-excl-doorstep %.3f'%(tot,hid,ds,dsco,sum(r['her_location'] in VIS.get(r['his_place'],()) for r in nd)/len(nd)),
      'place',{p:round(c/n,2) for p,c in pl.items()},'co|place',{p:round(v,2) for p,v in co.items()},'transit',sum(r['her_location']=='in_transit' for r in rs))
n,pl,co=S['pre'];n2,pl2,co2=S['post']
print('post cond at pre place mix %.3f; pre cond at post mix %.3f'%(sum(pl[p]/n*co2.get(p,0) for p in pl),sum(pl2[p]/n2*co.get(p,0) for p in pl2)))
for nm,k in (('fraction_24h','pre'),):
    for a,b,t in ((0,F,'pre'),(F,9e9,'post')):
        rs=[r for r in g if a<=r['ts']<b];print(t,'rows',len(rs),'mean f24 %.3f'%(sum(r['fraction_24h'] for r in rs)/len(rs)))
# weekly
w=C.defaultdict(list)
for r in g: w[int((r['ts']-F)//(7*86400))].append(r)
for k in sorted(w):
    rs=w[k];n=len(rs)
    print(' wk',k,d(rs[0]['ts']),n,'co %.2f door %.2f hid %.2f'%(sum(r['her_location'] in VIS.get(r['his_place'],()) for r in rs)/n,sum(r['her_location']=='doorstep' for r in rs)/n,sum(r['her_location'] in HID for r in rs)/n))
# live intervals
T=sorted(r['ts'] for x in (g,lp,rx,so) for r in x)
iv=[[T[0],T[0]]]
for t in T:
    if t-iv[-1][1]>1200: iv.append([t,t])
    else: iv[-1][1]=t
lt=[r['ts'] for r in lp]
acc={'pre':C.Counter(),'post':C.Counter()};tot=C.Counter();feedh=C.Counter()
for a,b in iv:
    t=a
    while t<b:
        i=bisect.bisect_right(lt,t)-1
        if i>=0:
            u=lp[i]['tuple'];k='pre' if t<F else 'post';A=acc[k];tot[k]+=1
            loc,act,h=u['location'],u['activity'],u['hunger']
            A['transit']+=bool(u.get('in_transit')); A['door']+=loc=='doorstep'
            if act in('sleeping','dozing'): A['rest']+=1; A['rest_hid']+=loc in HID; A['rest_study_vis']+= loc in VIS['study']
            A['hid']+=loc in HID; A['demand']+=act=='demanding_food'; A['h07']+=h>=0.7; A['h1']+=h>=1.0
            if h>=0.7: A['hh_demand']+=act=='demanding_food'; A['hh_hid']+=loc in HID
            else: A['lo_hid']+=loc in HID
        t+=180
for k in acc:
    A=acc[k];n=tot[k]
    print(k,'live_h %.0f'%(n/20),{x:round(v/n,3) for x,v in A.items()},'hidden share of rest %.2f'%(A['rest_hid']/A['rest']),'demand|h>=.7 %.2f hid|h>=.7 %.2f hid|h<.7 %.2f'%(A['hh_demand']/max(1,A['h07']),A['hh_hid']/max(1,A['h07']),A['lo_hid']/max(1,n-A['h07'])))
# fresh rest picks
for k,a,b in (('pre',0,F),('post',F,9e9)):
    rs=[r for r in lp if a<=r['ts']<b and r['tuple']['activity'] in('sleeping','dozing')]
    pick=[r for r in rs if not r.get('from') or r['from'].get('activity') not in('sleeping','dozing')]
    print(k,'rest picks',len(pick),'hidden %.2f'%(sum(r['tuple']['location'] in HID for r in pick)/len(pick)),'from demanding',sum((r.get('from') or {}).get('activity')=='demanding_food' for r in pick))
print('== hunger/feeds')
for k,a,b in (('pre',lp[0]['ts'],F),('post',F,9e9),('last7d',lp[-1]['ts']-7*86400,9e9)):
    h=[r for r in hu if a<=r['ts']<b]; ld=sum(max(0,min(y,b)-max(x,a)) for x,y in iv)/86400
    # meals visible as hunger drops
    dr=[(p['tuple']['hunger']-q['tuple']['hunger'],q) for p,q in zip(lp,lp[1:]) if a<=q['ts']<b and p['tuple']['hunger']-q['tuple']['hunger']>0.1]
    print(k,'live_days %.1f hunts %d catches %d meals(drops) %d total_drop %.2f per_live_day %.2f'%(ld,len(h),sum(r['caught'] for r in h),len(dr),sum(x for x,_ in dr),sum(x for x,_ in dr)/ld if ld else 0),C.Counter(r['species'] for r in h if r['caught']))
    print('   catches at',[d(r['ts']) for r in h if r['caught']][-6:],'drops',[(d(q['ts']),round(x,2),q['tuple']['activity']) for x,q in dr][-8:])
print('== gate')
live_h=sum(y-x for x,y in iv)/3600
for k,a,b in (('all',0,9e9),('post',F,9e9),('last7d',lp[-1]['ts']-7*86400,9e9)):
    rs=[r for r in rx if r['cue']=='gate_latch' and a<=r['ts']<b];re=[r for r in rs if r['kind']=='reaction']
    lh=sum(max(0,min(y,b)-max(x,a)) for x,y in iv)/3600
    hrs=C.Counter(int(r['ts']//3600) for r in re)
    gaps=sorted(y['ts']-x['ts'] for x,y in zip(re,re[1:]))
    print(k,'live_h %.0f reactions %d (%.2f/h) ignored'%(lh,len(re),len(re)/lh),dict(C.Counter(r.get('why') for r in rs if r['kind']=='ignored')),'hours>1',sum(v>1 for v in hrs.values()),'max',max(hrs.values()),'median gap min %.0f'%(gaps[len(gaps)//2]/60),'resp',dict(C.Counter(r.get('response') for r in re)),'his_place',dict(C.Counter(r['his_place'] for r in re)),'walked',sum(bool(r.get('walked')) for r in re),'already at wall/gate',sum((r.get('before') or {}).get('loc')=='garden_wall' for r in re if isinstance(r.get('before'),dict)))
print(json.dumps([r for r in rx if r['cue']=='gate_latch' and r['kind']=='reaction'][-1])[:600])
print('== non-overlapping 24h gauge sums')
for k,a,b in (('pre',0,F),('post',F,9e9),('post_to_12-01',F,F+14*86400),('post_last',F+14*86400,9e9)):
    last=0;w=c=0
    for r in g:
        if a+86400<=r['ts']<b and r['ts']-last>=90000: w+=r['waking_24h'];c+=r['colocated_24h'];last=r['ts']
    rs=[r for r in g if a<=r['ts']<b]
    pt=sum(r['her_location'] in VIS.get(r['his_place'],()) for r in rs)/len(rs)
    tr=sum(r['her_location']=='in_transit' for r in rs)/len(rs)
    print(k,'waking',w,'frac %.3f'%(c/w),'point_no_transit %.3f in_transit %.3f'%(pt,tr))
print('== transit legs')
for k,a,b in (('pre',lp[0]['ts'],F),('post',F,9e9)):
    ld=sum(max(0,min(y,b)-max(x,a)) for x,y in iv)/86400
    rs=[r for r in lp if a<=r['ts']<b and r['tuple'].get('in_transit') and not (r.get('from') or {}).get('location')=='in_transit']
    print(k,'legs/live day %.1f'%(len(rs)/ld),dict(C.Counter(r['tuple']['activity'] for r in rs).most_common(6)),'from',dict(C.Counter((r.get('from') or {}).get('activity') for r in rs).most_common(6)))
a=1795163391
print('== live days since last paid tin',sum(max(0,y-max(x,a)) for x,y in iv)/86400, 'since flip live days', sum(max(0,y-max(x,F)) for x,y in iv)/86400)
