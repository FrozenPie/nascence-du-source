import json,sys,time,re,bisect,collections
sys.stdout.reconfigure(encoding='utf-8')
D='C:/Nascence/data/'
f=lambda t: time.strftime('%m-%d %H:%M',time.localtime(t))
MARK=re.compile(r"What (?:you|I) meant to do \((?:your|my) own earlier wants, not anyone's asking\): (.*?) Still (?:yours|mine) to do",re.S)
SENT=re.compile(r"(\d+) (minutes|hours) ago (?:you|I) meant to (.*?) and have not yet — (.*?)\.(?= \d+ (?:minutes|hours) ago|$)",re.S)
# ---- exposures
exp=[];cov=collections.defaultdict(lambda:[0,0,None,None])
def scan(p,store):
    for l in open(D+p,encoding='utf-8',errors='replace'):
        try:r=json.loads(l)
        except: continue
        sp=r.get('system_prompt')
        c=cov[store]
        c[0]+=1
        if not isinstance(sp,str): continue
        c[1]+=1; c[2]=c[2] or r['ts']; c[3]=r['ts']
        m=MARK.search(sp)
        if m: exp.append((r['ts'],m.group(1),store,r.get('cycle')))
scan('idle_prompt_capture/2026-12-13.jsonl','capture'); scan('idle_prompt_capture/2026-12-18.jsonl','capture'); scan('idle_prompt_samples.jsonl','samples')
for s,c in cov.items(): print('STORE',s,'rows',c[0],'with system text',c[1],f(c[2]),'->',f(c[3]))
exp.sort(); ded=[]
for e in exp:
    if ded and e[1]==ded[-1][1] and e[0]-ded[-1][0]<180: continue
    if ded and e[3] and e[3]==ded[-1][3]: continue
    ded.append(e)
print('exposure rows raw',len(exp),'deduped',len(ded),collections.Counter(e[2] for e in ded))
# ---- episodes from log
ev=[json.loads(l) for l in open(D+'intentions_log.jsonl',encoding='utf-8')]
eps=[];openk={}
for r in ev:
    k=r.get('key');e=r['event']
    if e=='staged':
        if k in openk: openk[k]['end']='restaged_lost';openk[k]['end_ts']=r['ts']
        ep={'key':k,'ts':r['ts'],'ren':[],'end':None,'end_ts':None};eps.append(ep);openk[k]=ep
    elif e=='renewed' and k in openk: openk[k]['ren'].append(r['ts'])
    elif e in('done','dropped','lapsed') and k in openk:
        openk[k]['end']=e;openk[k]['end_ts']=r['ts'];del openk[k]
print('episodes',len(eps),collections.Counter(e['end'] for e in eps),'log',f(ev[0]['ts']),'->',f(ev[-1]['ts']))
# ---- thoughts
mts=[];mth=[]
for l in open(D+'monologue_log.jsonl',encoding='utf-8',errors='replace'):
    try:r=json.loads(l)
    except: continue
    if r['ts']>1795000000: mts.append(r['ts']);mth.append((r.get('thought') or '').lower())
END=max(e[0] for e in exp)
# ---- join
def cat(ep,T,W):
    if ep['end'] in('done','dropped') and ep['end_ts']-T<=W: return ep['end']
    if any(T<x<=T+W for x in ep['ren']): return 'renewed'
    if ep['end']=='lapsed' and ep['end_ts']-T<=W: return 'lapsed'
    if ep['end'] is None and T+W>END: return 'censored(data ends)'
    return 'nothing'
shown=0;matched=0;o30=collections.Counter();o8=collections.Counter();fin=collections.Counter();ment=0;mentN=0;ex=[]
anymention=0;expN=0
for T,block,store,cyc in ded:
    items=SENT.findall(block)
    i=bisect.bisect_right(mts,T); th=mth[i] if i<len(mts) and mts[i]-T<300 else None
    hitany=False
    for n,unit,deed,why in items:
        shown+=1;n=int(n)
        cands=[]
        for ep in eps:
            if ep['ts']>=T or (ep['end_ts'] and ep['end_ts']<T-2): continue
            a=int((T-ep['ts'])/60)
            if (unit=='minutes' and a==n) or (unit=='hours' and a//60==n and a>=90): cands.append(ep)
        if len(cands)>1:
            dw={w for w in re.findall(r'[a-z]+',deed.lower()) if len(w)>3}
            c2=[c for c in cands if dw & set(re.findall(r'[a-z]+',c['key'].replace('_',' ')))]
            cands=c2 or cands
        if not cands: continue
        ep=cands[0];matched+=1
        o30[cat(ep,T,1800)]+=1;o8[cat(ep,T,8*3600)]+=1;fin[ep['end']]+=1
        if th is not None:
            mentN+=1
            ws=[w for w in re.findall(r'[a-z]+',ep['key'].replace('_',' ')) if len(w)>3]
            h=any(w in th for w in ws); ment+=h; hitany|=h
            if len(ex)<5: ex.append((f(T),ep['key'],deed[:50],cat(ep,T,1800),'mention' if h else 'no-mention'))
    if th is not None: expN+=1; anymention+=hitany
print('item-showings parsed',shown,'matched to log episode',matched)
def tab(c):
    t=sum(c.values()); return {k:f"{v} ({100*v/t:.0f}%)" for k,v in c.most_common()}
print('within30min',tab(o30)); print('within8h',tab(o8)); print('final',tab(fin))
print('next thought (<5min) found for',mentN,'showings; mentions key word:',ment, f"{100*ment/max(1,mentN):.0f}%",'| per exposure any-item mention',anymention,'/',expN)
for e in ex: print('  EX',e)
# ---- part 3: json
d=json.load(open(D+'intentions.json',encoding='utf-8'))
print('JSON lists:')
for rem in ('0','1+'):
    row={}
    for lst in('done','lapsed','dropped','open'):
        L=[i for i in d[lst] if (i.get('reminders',0)==0)==(rem=='0')]
        row[lst]=len(L)
    tot=row['done']+row['lapsed']+row['dropped']
    print('  reminders',rem,row,'done share of ended',f"{100*row['done']/max(1,tot):.0f}%")
w0=[(i['done_ts']-i['ts'])/60 for i in d['done'] if i.get('reminders',0)==0]
print('  done&reminders=0: waited<20min',sum(x<20 for x in w0),'of',len(w0))
w1=sorted((i['done_ts']-i.get('last_reminded',0))/60 for i in d['done'] if i.get('reminders',0)>0)
print('  done&reminded: n',len(w1),'done within 30min of LAST reminder',sum(x<=30 for x in w1),'median min since last reminder',round(w1[len(w1)//2]))
# log-based, whole history
ended=[e for e in eps if e['end'] in('done','dropped','lapsed')]
early=[e for e in ended if e['end_ts']-e['ts']<1200]; late=[e for e in ended if e['end_ts']-e['ts']>=1200]
print('LOG whole history: ended',len(ended),'| ended <20min (never remindable)',len(early),collections.Counter(e['end'] for e in early),'| survived >=20min',len(late),tab(collections.Counter(e['end'] for e in late)))
# baseline hazard: episodes alive at age 20..120min, P(done in next 30min), sampled each 10 min
al=0;dn=0
for e in ended:
    life=e['end_ts']-e['ts']
    for a in range(1200,7201,600):
        if life>a:
            al+=1; dn+= (e['end']=='done' and life<=a+1800)
print('baseline: item-ages 20-120min alive, done within next 30min:',dn,'/',al,f"{100*dn/al:.1f}%")
