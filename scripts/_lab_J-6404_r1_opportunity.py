import json,collections,ast,bisect,statistics as st
D="C:/Nascence/data/"
# hand table by AST (no import of core)
src=open("C:/Nascence/core/actions.py",encoding="utf-8").read()
tree=ast.parse(src)
names={"_S":("study",),"_G":("garden",),"_SH":("shore",),"ANYWHERE":("any",),"_ALL":("study","garden","shore","wood"),"ALL_LOCATIONS":("study","garden","shore","wood")}
def val(n):
    if isinstance(n,ast.Name): return names.get(n.id)
    try: return ast.literal_eval(n)
    except Exception: return None
where={};hint={}
for n in ast.walk(tree):
    if isinstance(n,ast.Call) and getattr(n.func,"id","")=="Action" and n.args:
        fam=val(n.args[0]); kw={k.arg:k.value for k in n.keywords}
        if not isinstance(fam,str) or "binds" not in kw: continue
        w=val(kw["exec_where"]) if "exec_where" in kw else ("any",)
        if fam not in where: where[fam]=w; hint[fam]=val(kw.get("place_hint")) if "place_hint" in kw else ""
print("families parsed",len(where),"restricted",sum(1 for w in where.values() if w and "any" not in w))
# location history
T=[];L=[]
for l in open(D+"hands_trace.jsonl",encoding="utf-8"):
    try:r=json.loads(l)
    except Exception: continue
    if r.get("location"): T.append(r["ts"]);L.append(r["location"])
o=sorted(range(len(T)),key=T.__getitem__);T=[T[i] for i in o];L=[L[i] for i in o]
LOC0=T[0]
# episodes
rows=[json.loads(l) for l in open(D+"intentions_log.jsonl",encoding="utf-8") if l.strip()]
open_={};eps=[]
for r in rows:
    k=r["key"];e=r["event"]
    if e=="staged":
        if k in open_: open_[k]["restaged"]+=1; open_[k]["last"]=r["ts"]
        else: open_[k]=dict(key=k,t0=r["ts"],last=r["ts"],reason=r.get("reason",""),ren=0,restaged=0)
    elif e=="renewed":
        if k in open_: open_[k]["ren"]+=1; open_[k]["last"]=r["ts"]
    else:
        if k in open_:
            x=open_.pop(k); x["end"]=r["ts"]; x["out"]=e; eps.append(x)
pl=[x for x in eps if x["reason"].startswith("place:")]
print("place episodes closed",len(pl),collections.Counter(x["out"] for x in pl),"still open place",sum(1 for x in open_.values() if x["reason"].startswith("place:")))
lag=[x["end"]-x["last"] for x in pl if x["out"]=="lapsed"]
print("lapse minus last renewal h: median %.1f p10 %.1f p90 %.1f"%(st.median(lag)/3600,sorted(lag)[len(lag)//10]/3600,sorted(lag)[len(lag)*9//10]/3600))
mism=collections.Counter()
def analyse(x):
    fam=x["key"].split("|")[0]; w=where.get(fam)
    if not w or "any" in w:
        # fall back: hint -> where of any family with same hint
        h=x["reason"][6:]; c=[where[f] for f in where if hint.get(f)==h and "any" not in where[f]]
        if not c: return None,"no-table"
        w=c[0]; mism["family now any/absent, used hint"]+=1
    elif hint.get(fam) and x["reason"][6:]!=hint[fam]: mism["hint text differs from current table"]+=1
    if x["t0"]<LOC0: return None,"before-location"
    i=bisect.bisect_right(T,x["t0"]);j=bisect.bisect_right(T,x["end"])
    if j-i==0: return None,"no-rows"
    at=L[i-1] if i>0 and x["t0"]-T[i-1]<300 else None
    visits=0;first=None;cyc=0;prev=False;vdur=[];vs=None
    for q in range(i,j):
        inn=L[q] in w
        if inn:
            cyc+=1
            if not prev: visits+=1;vs=T[q]
            if first is None: first=T[q]
        elif prev: vdur.append(T[q-1]-vs)
        prev=inn
    return dict(fam=fam,w=w,rows=j-i,at_start=at,start_in=(at in w) if at else None,visits=visits,first=first,cyc=cyc,open_h=(x["end"]-x["t0"])/3600,ren=x["ren"]),None
def med(a): return st.median(a) if a else float("nan")
def rep(name,xs):
    if not xs: return
    v=[a for a in xs if a["visits"]>0]
    print("%-12s n=%3d visited=%3d (%4.0f%%) | med visits(all) %.0f, among visited %.0f | med cycles in place among visited %.0f | med min staged->first visit %.0f | med open h %.1f | renewed>=1 %d"%(
      name,len(xs),len(v),100*len(v)/len(xs),med([a["visits"] for a in xs]),med([a["visits"] for a in v]),med([a["cyc"] for a in v]),med([(a["first"]-a["t0"])/60 for a in v]),med([a["open_h"] for a in xs]),sum(a["ren"]>0 for a in xs)))
for out in ("lapsed","done"):
    A=[];skip=collections.Counter()
    for x in pl:
        if x["out"]!=out: continue
        a,why=analyse(x)
        if a: a["t0"]=x["t0"];a["end"]=x["end"];A.append(a)
        else: skip[why]+=1
    print("\n==",out,"evaluable",len(A),"excluded",dict(skip))
    print("staged while trace says already in allowed place:",sum(1 for a in A if a["start_in"]),"| no trace row within 5 min before staging:",sum(1 for a in A if a["at_start"] is None))
    rep("ALL",A)
    fc=collections.Counter(a["fam"] for a in A)
    for fam,_ in fc.most_common(6 if out=="lapsed" else 4): rep(fam+str(where.get(fam)),[a for a in A if a["fam"]==fam])
    if out=="lapsed":
        v=[a for a in A if a["visits"]>0]
        print("visited lapsed: first visit within 1h of staging %d, within 8h %d; rows-in-window median %d"%(sum((a["first"]-a["t0"])<3600 for a in v),sum((a["first"]-a["t0"])<28800 for a in v),med([a["rows"] for a in A])))
        print("visited within 8h of staging OR of any... (simple) ; items with >=5 cycles in place:",sum(a["cyc"]>=5 for a in A))
    else:
        v=[a for a in A if a["first"]]
        d=[(a["end"]-a["first"])/60 for a in v]
        print("done: with an allowed-place row before done %d of %d; min first-arrival->done: median %.1f p25 %.1f p75 %.1f; done within 2 min of arrival %d; no allowed-place row before done %d"%(len(v),len(A),med(d),sorted(d)[len(d)//4],sorted(d)[len(d)*3//4],sum(x<=2 for x in d),len(A)-len(v)))
        print("done: median cycles in place before done",med([a["cyc"] for a in v]),"median visits",med([a["visits"] for a in v]))
print("\nmismatch notes",dict(mism))
