"""J-5037: daily Lane 2 first-call empty rate (data/lane2_shadow.jsonl) vs two load proxies:
 (a) Du-side calls to the OTHER Ramses hubs that day (data/llm_latency.jsonl nodes 11436/11438/11441/11445; 11438 is a judge hub on Ramses)
 (b) data/_lab dirs created that day, and job-queue jobs done that day (local NZ date).
Only days from 2026-10-04 (the J-1709 'empty' label exists) with >=40 attempts are scored."""
import json, datetime, collections, os, re, glob, statistics
def local(ts): return datetime.datetime.fromtimestamp(ts).strftime('%Y-%m-%d')
D=collections.defaultdict(lambda:[0,0])
for l in open('C:/Nascence/data/lane2_shadow.jsonl',encoding='utf-8'):
    r=json.loads(l); k=r.get('kind')
    if k not in('tick','skip'): continue
    if k=='skip' and r.get('skip')!='no-output': continue
    c=r.get('cause')
    if k=='skip' and c in('http','exception'): continue
    d=local(r['ts']); D[d][1]+=1
    if (r.get('retried') is True) or (k=='skip' and c=='empty'): D[d][0]+=1
ram=collections.defaultdict(collections.Counter); l2=collections.defaultdict(list)
for l in open('C:/Nascence/data/llm_latency.jsonl',encoding='utf-8'):
    try: r=json.loads(l)
    except Exception: continue
    n=str(r.get('node')); d=local(r['ts'])
    if n=='11444': l2[d].append(r.get('s') or 0)
    elif n in('11436','11438','11441','11445'): ram[d][n]+=1
lab=collections.Counter()
for p in glob.glob('C:/Nascence/data/_lab/*'):
    m=re.match(r'(\d{4})(\d\d)(\d\d)_',os.path.basename(p))
    if m: lab[f'{m.group(1)}-{m.group(2)}-{m.group(3)}']+=1
jobs=collections.Counter()
for l in open('C:/Nascence/docs/job_queue.jsonl',encoding='utf-8'):
    r=json.loads(l)
    if r.get('status')=='done' and r.get('done_at'):
        t=datetime.datetime.fromisoformat(r['done_at']).astimezone()   # to local
        jobs[t.strftime('%Y-%m-%d')]+=1
out=[]
for d in sorted(D):
    e,n=D[d]
    if d<'2026-10-04' or n<40: continue
    out.append({'day':d,'first_empty':e,'attempts':n,'rate':round(e/n,3),'other_ramses_calls':sum(ram[d].values()),
                'lane2_med_s':round(statistics.median(l2[d]),2) if l2[d] else None,'lab_dirs':lab.get(d,0),'jobs_done':jobs.get(d,0)})
json.dump(out,open('C:/Nascence/docs/lab/J-5037/daily_rate.json','w'),indent=1)
def rank(a):
    s=sorted(range(len(a)),key=lambda i:a[i]); r=[0]*len(a); i=0
    while i<len(s):
        j=i
        while j+1<len(s) and a[s[j+1]]==a[s[i]]: j+=1
        for k in range(i,j+1): r[s[k]]=(i+j)/2
        i=j+1
    return r
def corr(a,b):
    ma,mb=statistics.mean(a),statistics.mean(b)
    num=sum((i-ma)*(j-mb) for i,j in zip(a,b)); den=(sum((i-ma)**2 for i in a)*sum((j-mb)**2 for j in b))**.5
    return num/den if den else float('nan')
x=[o['rate'] for o in out]
print('n days',len(out),'rate range',min(x),max(x))
for k in('other_ramses_calls','lab_dirs','jobs_done'):
    v=[o[k] for o in out]; print(k,'pearson %.2f spearman %.2f'%(corr(x,v),corr(rank(x),rank(v))))
v=[o['lane2_med_s'] for o in out if o['lane2_med_s'] is not None]; xx=[o['rate'] for o in out if o['lane2_med_s'] is not None]
print('lane2_med_s pearson %.2f spearman %.2f'%(corr(xx,v),corr(rank(xx),rank(v))))
# split by era: tertiles of rate
for o in out: print(o)
