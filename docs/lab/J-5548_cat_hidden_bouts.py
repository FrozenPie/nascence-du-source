# J-5548: cat rest-bout length by hidden/visible, and the transit part of the presence gauge, split at the 11-18 boot. Read-only.
import json,bisect,collections as C
D='C:/Nascence/data/'
def L(n):
    o=[]
    for l in open(D+n+'.jsonl',encoding='utf-8'):
        try:o.append(json.loads(l))
        except Exception:pass
    return sorted(o,key=lambda r:r.get('ts',0))
g=L('cat_presence_gauge');lp=[r for r in L('cat_loop_ledger') if 'tuple' in r]
F=1794942950
HID={"under_the_bed","cupboard_top","lean_to","wood_shed","hedge_bottom","water_butt_lid","roof","neighbours_wall"}
T=sorted(r['ts'] for n in ('cat_presence_gauge','cat_loop_ledger','cat_reactions','cat_sound_ledger') for r in L(n))
iv=[[T[0],T[0]]]
for t in T:
    if t-iv[-1][1]>1200: iv.append([t,t])
    else: iv[-1][1]=t
st=[x[0] for x in iv]
def live(a,b): return sum(max(0,min(y,b)-max(x,a)) for x,y in iv[max(0,bisect.bisect_right(st,a)-1):bisect.bisect_right(st,b)])
R=('sleeping','dozing')
bouts=[];i=0
while i<len(lp):
    u=lp[i]['tuple']
    if u['activity'] in R:
        j=i+1
        while j<len(lp) and lp[j]['tuple']['activity'] in R and lp[j]['tuple']['location']==u['location']: j+=1
        if j<len(lp):
            n=lp[j]['tuple'];bouts.append((lp[i]['ts'],u['location'] in HID,live(lp[i]['ts'],lp[j]['ts'])/60,'transit' if n['in_transit'] else n['activity']))
        i=j
    else:i+=1
for k,a,b in (('pre',0,F),('post',F,9e9)):
    for h in (False,True):
        x=[r for r in bouts if a<=r[0]<b and r[1]==h]
        d=sorted(r[2] for r in x)
        print(k,'hidden' if h else 'visible','n',len(x),'median %.0f mean %.0f min'%(d[len(d)//2],sum(d)/len(d)),'ended by',{e:round(c/len(x),2) for e,c in C.Counter(r[3] for r in x).most_common(5)})
# transit sightings
G=set("garden garden_wall doorstep hedge_bottom water_butt_lid lean_to roof neighbours_wall".split())
def pl(l): return l if l in('shore','wood') else 'garden' if l in G else 'wood' if l=='wood_shed' else 'study' if l in('indoors','by_the_fire','windowsill','on_the_desk','on_your_lap','under_desk','mantel','under_the_bed','cupboard_top') else None
gt=[r['ts'] for r in g];lp_ts=[r['ts'] for r in lp]
for k,a,b in (('pre',0,F),('post',F,9e9)):
    tot=tr=vis=unk=0
    for x,y in iv:
        t=x
        while t<y:
            i=bisect.bisect_right(lp_ts,t)-1
            if i>=0 and a<=t<b:
                tot+=1
                if lp[i]['tuple']['in_transit']:
                    tr+=1
                    s=i
                    while s>0 and lp[s]['tuple']['in_transit']:s-=1
                    e=i
                    while e<len(lp)-1 and lp[e]['tuple']['in_transit']:e+=1
                    ends={pl(lp[s]['tuple']['location']),pl(lp[e]['tuple']['location'])}
                    q=bisect.bisect_left(gt,t);c=[z for z in g[max(0,q-1):q+1] if abs(z['ts']-t)<3600]
                    if c: vis+=min(c,key=lambda z:abs(z['ts']-t))['his_place'] in ends
                    else: unk+=1
            t+=180
    print(k,'live samples',tot,'transit share %.3f'%(tr/tot),'seen | transit %.2f'%(vis/max(1,tr-unk)),'transit contribution %.3f'%(tr/tot*vis/max(1,tr-unk)))
