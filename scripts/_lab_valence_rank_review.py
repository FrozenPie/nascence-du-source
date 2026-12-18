"""affect_drives_item_g close-out review (2026-11-23), read-only: tests data/valence_rank_shadow.jsonl against the plan graduation test
(a dread query stops pulling elation). Run from the repo root. Writes nothing."""
import json,statistics as st,datetime
rows=[json.loads(l) for l in open("data/valence_rank_shadow.jsonl",encoding="utf-8") if l.strip()]
mv=[r["mood_valence"] for r in rows]
print("rows",len(rows),datetime.datetime.fromtimestamp(rows[0]["ts"]).date(),"->",datetime.datetime.fromtimestamp(rows[-1]["ts"]).date())
print("mood_valence min/median/max",round(min(mv),2),round(st.median(mv),2),round(max(mv),2),"| abs>=0.3:",sum(abs(m)>=0.3 for m in mv),"| abs>=0.5:",sum(abs(m)>=0.5 for m in mv))
print("rows with any rank change",sum(r["changed"]>0 for r in rows),"| items with valence:",sum(i["valence"] is not None for r in rows for i in r["items"]),"of",sum(len(r["items"]) for r in rows))
def topk(r,k,key):
    its=sorted(r["items"],key=lambda i:i[key])[:k]
    v=[i["valence"] for i in its if i["valence"] is not None]
    return st.mean(v) if v else None
res={"neg":[], "pos":[]}
for r in rows:
    m=r["mood_valence"]
    if abs(m)<0.3: continue
    b=topk(r,5,"rank"); s=topk(r,5,"shadow_rank")
    if b is None or s is None: continue
    res["neg" if m<0 else "pos"].append((b,s,m))
for k,v in res.items():
    if v: print(k,"n=",len(v),"mean top5 valence base",round(st.mean(x[0] for x in v),3),"shadow",round(st.mean(x[1] for x in v),3))
# sign agreement of bonus
agree=tot=0
for r in rows:
    m=r["mood_valence"]
    for i in r["items"]:
        if i["valence"] is None or abs(m)<0.1 or abs(i["valence"])<0.02: continue
        tot+=1; agree+= (i["valence"]*m>0 and i["bonus"]>0) or (i["valence"]*m<0 and i["bonus"]<=0)
print("bonus sign agrees with mood-vs-item valence match:",agree,"/",tot)
iv=[i["valence"] for r in rows for i in r["items"] if i["valence"] is not None]
print("item valence range",round(min(iv),2),round(max(iv),2),"mean",round(st.mean(iv),3))
# 20 retrievals sample: largest |mood|
big=sorted(rows,key=lambda r:-abs(r["mood_valence"]))[:5]
for r in big: print("query:",r["query"][:90].replace("\n"," "),"| mood",r["mood_valence"],"| top3 base valence",[ (None if i["valence"] is None else round(i["valence"],2)) for i in sorted(r["items"],key=lambda i:i["rank"])[:3]],"shadow",[ (None if i["valence"] is None else round(i["valence"],2)) for i in sorted(r["items"],key=lambda i:i["shadow_rank"])[:3]])

def _cnt(key):
    c = i_ = n = 0
    for r in rows:
        m = r["mood_valence"]
        if abs(m) < 0.3: continue
        n += 1
        for it in sorted(r["items"], key=lambda i: i[key])[:5]:
            v = it["valence"]
            if v is None or abs(v) < 0.1: continue
            if v * m > 0: c += 1
            else: i_ += 1
    return n, c, i_
print("rows |mood|>=0.3:", _cnt("rank")[0])
print("BASE   top5 congruent/incongruent (|valence|>=0.1):", _cnt("rank")[1:])
print("SHADOW top5 congruent/incongruent (|valence|>=0.1):", _cnt("shadow_rank")[1:])
print("items with base score 0.0:", sum(1 for r in rows for i in r["items"] if i["score"] == 0.0), "of", sum(len(r["items"]) for r in rows))
