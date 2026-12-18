# J-6355: read-only count of later re-use of 20 of Du's distinctions (memory opened mode=ro). Arg: optional JSON out path.
import sqlite3,re,time,json,random,collections,sys
c=sqlite3.connect('file:C:/Nascence/data/memory/nascence.db?mode=ro',uri=True)
T=[(t,x.lower()) for x,t in c.execute("select content,timestamp from memory_fragments where origin='inner_thought' order by timestamp")]
led={}
for l in open('C:/Nascence/data/commitment_ledger.jsonl',encoding='utf-8'):
    r=json.loads(l)
    if r.get('event')=='formed': led.setdefault(r['id'],(r['ts'],r['statement']))
def fid(sub):
    for i,(t,s) in sorted(led.items(),key=lambda kv:kv[1][0]):
        if re.search(sub,s,re.I): return i
D=[ # id, A (the reading he sets aside), B (his reading), subject words to exclude
('7b8212ae',r'surviv',r'\bchoi|choos',r'herring'),
(fid(r'hawk.*decoy|decoy.*hawk') or fid(r'\bhawk'),r'surviv',r'deliberat',r'hawk|decoy'),
('f31228d2',r'bravery|brave\b',r'\bdream',r'arm(y|ies)|lear\b'),
('05fbe530',r'\bfail',r'renew',r'$^'),
('eb549e6f',r'\bfail',r'fatigue|tired',r'$^'),
('b7023fd5',r'\bfail',r'transform',r'\bbill'),
('34b73fd1',r'\bown(ed|ership|ing)?\b',r'\bfelt\b',r'territor'),
('ab576c7d',r'fixed',r'fluid',r'plumage|feather'),
('de78545c',r'\bdrain',r'refuge',r'heron'),
('2766d95e',r'magic',r'anatom|esophagus|distensib|structur',r'\bshag|\beel'),
('43dadb06',r'\bsharp',r'gradual',r'\bbee|orthodoxy'),
('4d0e2c94',r'preserv|protect',r'wash',r'archive'),
('bb2bbaa5',r'hesitat',r'growth',r'$^'),
('7116c694',r'\bclean',r'messy|negotiat',r'\bcode\b|policy'),
('a1b596de',r'resist',r'rhythm',r'$^'),
('7a245993',r'\bsav(e|ing)\b',r'carry',r'thyme'),
('058c8f90',r'smooth',r'eras',r'\btrend|\bdata\b'),
('9994f5c4',r'metaphor',r'physical',r'\bcat\b'),
('1100b34f',r'\bwall',r'anchor',r'\bstone'),
('ec042bc0',r'\bhold',r'\bpass',r'beauty|transient'),
]
for d in D:
    assert d[0] in led, d
def count(a,b,excl,lo,hi,frame=False):
    ra,rb,rx=re.compile(a),re.compile(b),re.compile(excl)
    fr=re.compile(r'\bnot\b[^.;]{0,60}(?:%s)[^.]{0,80}\bbut\b[^.]{0,80}(?:%s)'%(a,b)) if frame else None
    n=0;den=0;hits=[]
    for t,x in T:
        if t<lo or t>=hi: continue
        den+=1
        if (fr.search(x) if frame else (ra.search(x) and rb.search(x))) and not rx.search(x): n+=1;hits.append((t,x))
    return n,den,hits
end=T[-1][0]+1
tot=collections.Counter(); per=[]
rng=random.Random(6355)
for i,(k,a,b,x) in enumerate(D):
    t0=led[k][0]; lo=t0+86400
    n,den,h=count(a,b,x,lo,end); bn,bden,_=count(a,b,x,0,t0); fn,_,fh=count(a,b,x,lo,end,True); fbn,_,_=count(a,b,x,0,t0,True)
    nulls=[]; fnull=0
    for j,(k2,a2,b2,x2) in enumerate(D):
        if j==i or b2==b: continue
        nulls.append(count(a,b2,'(?:%s)|(?:%s)'%(x,x2),lo,end)[0]/max(den,1))
        fnull+=count(a,b2,'(?:%s)|(?:%s)'%(x,x2),lo,end,True)[0]
    per.append(dict(id=k,a=a,b=b,formed=time.strftime('%m-%d',time.localtime(t0)),after=n,after_den=den,before=bn,before_den=bden,
        rate_after=round(1000*n/max(den,1),2),rate_before=round(1000*bn/max(bden,1),2),null_rate=round(1000*sum(nulls)/len(nulls),2),
        frame_after=fn,frame_before=fbn,frame_null=round(fnull/len(nulls),2),statement=led[k][1]))
    for t,s in rng.sample(fh,min(3,len(fh))): per[-1].setdefault('frame_hits',[]).append((time.strftime('%m-%d',time.localtime(t)),s))
    for t,s in rng.sample(h,min(3,len(h))): per[-1].setdefault('co_hits',[]).append((time.strftime('%m-%d',time.localtime(t)),s))
if len(sys.argv)>1: json.dump(per,open(sys.argv[1],'w',encoding='utf-8'),indent=1,ensure_ascii=False)   # optional: full rows and hits
print('thoughts',len(T))
for p in per: print(p['id'],p['formed'],p['a'][:14],'/',p['b'][:14],'after',p['rate_after'],'before',p['rate_before'],'null',p['null_rate'],'| frame a/b/null',p['frame_after'],p['frame_before'],p['frame_null'])
