import sys,time,re,json,itertools;sys.path.insert(0,'.')
from core import spatial
V=["the waves at work","the sea busy","the surf working","the water at its work"]
def norm(l):
    for v in V: l=l.replace(v,"WATER")
    return l
def water_clause(l):
    m=re.search(r"WATER ([^;.]*)",norm(l)); return m.group(1).strip() if m else None
sps=['at_the_tideline','on_the_shingle','at_the_path_foot']
t0=1794800000
res={}
for k in range(200):
    time.time=lambda k=k: t0+k*1800.0
    res[k]={sp:spatial.render('shore',sp)['line'] for sp in sps}
out={}
for a,b in itertools.combinations(sps,2):
    raw=sum(res[k][a]!=res[k][b] for k in res)
    nrm=sum(norm(res[k][a])!=norm(res[k][b]) for k in res)
    wc=sum(water_clause(res[k][a])!=water_clause(res[k][b]) for k in res)
    out[f'{a}|{b}']=dict(n=200,raw_differ=raw/200,normalized_differ=nrm/200,water_dist_sector_differ=wc/200)
# baseline: same standpoint, two renders at the same fixed time (variant noise)
time.time=lambda: t0
base=sum(spatial.render('shore','at_the_tideline')['line']!=spatial.render('shore','at_the_tideline')['line'] for _ in range(200))/200
out['same_standpoint_raw_noise']=base
print(json.dumps(out,indent=1))
# show an example tideline vs shingle where normalized differ and where not
ex=[(k,res[k]['at_the_tideline'],res[k]['on_the_shingle']) for k in res if norm(res[k]['at_the_tideline'])!=norm(res[k]['on_the_shingle'])][:3]
print(ex)
print(len([k for k in res if norm(res[k]['at_the_tideline'])==norm(res[k]['on_the_shingle'])]))
