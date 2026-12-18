import json,glob,math,collections,sys
def wilson(k,n,z=1.96):
    if n==0: return (0,0)
    p=k/n; d=1+z*z/n; c=p+z*z/(2*n); a=z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))
    return ((c-a)/d,(c+a)/d)
runs={}
for f in sorted(glob.glob('run_*.jsonl')):
    rows=[json.loads(l) for l in open(f)]
    meta=[r for r in rows if 'meta' in r]; res=[r for r in rows if 'cause' in r]
    runs[f[4:-6]]=(meta,res)
print('run | start | n | empty | parse | timeout/http | empty rate [95% CI] | P-stratum | H-stratum | median gen_s')
per=collections.defaultdict(dict)
for k,(meta,res) in runs.items():
    n=len(res); c=collections.Counter(r['cause'] for r in res)
    valid=[r for r in res if r['cause'] in(None,'empty','parse')]
    e=sum(r['cause']=='empty' for r in valid); lo,hi=wilson(e,len(valid))
    def st(s):
        v=[r for r in valid if r['stratum']==s]; ee=sum(r['cause']=='empty' for r in v); l,h=wilson(ee,len(v)); return f'{ee}/{len(v)}={ee/max(1,len(v)):.2f} [{l:.2f},{h:.2f}]'
    gs=sorted(r['gen_s'] for r in res)
    st0=meta[0]['status'] if meta else {}
    print(f"{k} | {meta[0]['wall'] if meta else '?'} | {n} | {c['empty']} | {c['parse']} | {c['timeout']+c['http']} | {e}/{len(valid)}={e/max(1,len(valid)):.3f} [{lo:.2f},{hi:.2f}] | P {st('P')} | H {st('H')} | {gs[len(gs)//2] if gs else None}")
    for r in res: per[r['id']][k]=r['cause']
# per-payload consistency
ids=[i for i in per if len(per[i])>=2]
allempty=sum(all(v=='empty' for v in per[i].values()) for i in ids); noneempty=sum(all(v is None for v in per[i].values()) for i in ids)
print('payloads in >=2 runs',len(ids),'always empty',allempty,'never empty',noneempty,'mixed',len(ids)-allempty-noneempty)
