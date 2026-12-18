import numpy as np, time, struct, sys
rng=np.random.default_rng(1)
NREC, NLINK = 500_000, 5_000_000
src=rng.integers(0,NREC,NLINK,dtype=np.uint32); dst=rng.integers(0,NREC,NLINK,dtype=np.uint32)
typ=rng.integers(0,40,NLINK,dtype=np.uint8); vis=rng.random(NLINK)<0.7
t=time.perf_counter(); order=np.argsort(src,kind='stable'); s_dst=dst[order]; s_typ=typ[order]; s_vis=vis[order]
off=np.zeros(NREC+1,dtype=np.int64); np.cumsum(np.bincount(src,minlength=NREC),out=off[1:]); build=time.perf_counter()-t
qs=rng.integers(0,NREC,20000)
t=time.perf_counter(); n=0
for q in qs:
    a,b=off[q],off[q+1]; m=s_vis[a:b]&(s_typ[a:b]==7); n+=int(m.sum())
look=(time.perf_counter()-t)/len(qs)
# two-hop from one record, vectorised
t=time.perf_counter()
for q in qs[:2000]:
    n1=s_dst[off[q]:off[q+1]]; st=off[n1]; en=off[n1+1]
    n2=np.concatenate([s_dst[a:b] for a,b in zip(st,en)]) if len(n1) else n1
hop2=(time.perf_counter()-t)/2000
# pure-python per-record decode rate
buf=b''.join(struct.pack('<IIBf',i,i+1,3,0.5) for i in range(200000))
t=time.perf_counter(); c=0
for i in range(0,len(buf),13):
    a,b,ty,w=struct.unpack_from('<IIBf',buf,i); c+=ty
py=200000/(time.perf_counter()-t)
t=time.perf_counter(); arr=np.frombuffer(buf,dtype=np.dtype([('a','<u4'),('b','<u4'),('t','u1'),('w','<f4')])); c2=int(arr['t'].sum()); npr=200000/(time.perf_counter()-t)
# append rate: framed write
import zlib,os
t=time.perf_counter()
with open('tail.bin','wb') as f:
    for i in range(100000):
        p=struct.pack('<IIBf',i,i+1,3,0.5); f.write(struct.pack('<HI',len(p),zlib.crc32(p))+p)
wr=100000/(time.perf_counter()-t); os.remove('tail.bin')
print(f"build index for 5M links: {build:.2f}s | filtered links-on-record lookup: {look*1e6:.1f} us | two-hop: {hop2*1e6:.0f} us")
print(f"decode per record, python loop: {py:,.0f}/s | numpy bulk: {npr:,.0f}/s | framed appends (buffered): {wr:,.0f}/s")
print(f"link arrays in RAM: {(s_dst.nbytes+s_typ.nbytes+s_vis.nbytes+off.nbytes)/1e6:.0f} MB")
