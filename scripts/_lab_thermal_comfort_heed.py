"""thermal_causality close-out (2026-11-23): read-only. (1) are lamp/candle lighting acts separate from fire-lighting acts in data/hands_trace.jsonl;
(2) comfort_calls heed rate = a matching act within 30 min of each row in data/comfort_calls.jsonl. Writes nothing."""
import json,re,collections,bisect,datetime
def ts(v):
    if isinstance(v,(int,float)): return float(v)
    try: return datetime.datetime.fromisoformat(str(v)).timestamp()
    except Exception: return None
calls=[json.loads(l) for l in open("data/comfort_calls.jsonl",encoding="utf-8") if l.strip()]
acts=[]
for l in open("data/hands_trace.jsonl",encoding="utf-8",errors="replace"):
    try: x=json.loads(l)
    except: continue
    t=ts(x.get("ts"))
    if t is None or not x.get("acted"): continue
    acts.append((t,str(x.get("act_kind")),str(x.get("act_object")).lower(),x.get("location")))
acts.sort(); T=[a[0] for a in acts]
# hand-lit fire counts: strict vs with lamp
fire=[a for a in acts if re.search(r"\blight\b.*\bfire\b|\blight the grate|\blight the hearth",a[2])]
lamp=[a for a in acts if re.search(r"\blamp|candle",a[2]) and "light" in a[2]]
print("calls",len(calls),"acted rows",len(acts),"| light-the-fire acts",len(fire),"| light-the-lamp/candle acts",len(lamp))
print("fire acts that mention lamp/candle:",sum(1 for a in fire if re.search("lamp|candle",a[2])))
def heed(c):
    t0=c["ts"]; i=bisect.bisect_left(T,t0); j=bisect.bisect_right(T,t0+1800)
    w=acts[i:j]; m=c["moment"]
    if m in("cold_study","low_fire"): return any(re.search(r"\b(light|feed|stoke)\b.*fire|\bfire\b",a[2]) and a[1]=="world" for a in w)
    if m=="cold_nowood": return any(re.search(r"wood|gather|deadfall|drift",a[2]) for a in w)
    return any(a[1]=="move" and re.search(r"study|cottage|indoors|inside|hearth|fire",a[2]) for a in w)
by=collections.defaultdict(lambda:[0,0])
for c in calls:
    h=heed(c); by[c["moment"]][0]+=1; by[c["moment"]][1]+=h
tot=sum(v[0] for v in by.values()); th=sum(v[1] for v in by.values())
print("span",datetime.datetime.fromtimestamp(calls[0]["ts"]).date(),"->",datetime.datetime.fromtimestamp(calls[-1]["ts"]).date())
print("heeded",th,"/",tot,f"{th/tot:.1%}")
for m,(n,h) in sorted(by.items(),key=lambda kv:-kv[1][0]): print(f"  {m:14s} {h}/{n} {h/n:.0%}")
# trace coverage vs calls
print("hands_trace last act", datetime.datetime.fromtimestamp(T[-1]).date())
