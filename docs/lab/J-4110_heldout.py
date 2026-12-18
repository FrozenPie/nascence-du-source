"""J-4110: held-out check, judge score + w*overlap vs overlap alone. Weight (grid) picked on half A by AUC(good|bad+bord), scored on half B, 200 stratified random splits."""
import sys, random, statistics
sys.path.insert(0,"docs/lab"); sys.stdout.reconfigure(encoding="utf-8")
import importlib; an=importlib.import_module("J-3465_analyse")
L={i["n"]:an.lex(i)[0] for i in an.items}
lab={i["n"]:i["label"] for i in an.items}
def A(sc,ns,neg):
    return an.auc([sc[n] for n in ns if lab[n]=="good" and n in sc],[sc[n] for n in ns if lab[n] in neg and n in sc])
for tag,var,key in [("gemma","V0","ans_raw"),("gemma","V0","shipped"),("falcon","V2","twostep"),("falcon","V1","score03"),("falcon","V0","ans_raw")]:
    S={n:d[key] for n,d in an.scores(tag,var).items() if key in d}
    ns=sorted(S); good=[n for n in ns if lab[n]=="good"]; oth=[n for n in ns if lab[n]!="good"]
    for neg in (("bad",),("bad","borderline")):
        res=[]
        for seed in range(200):
            r=random.Random(seed); r.shuffle(good); r.shuffle(oth)
            ha=good[::2]+oth[::2]; hb=good[1::2]+oth[1::2]
            for a,b in ((ha,hb),(hb,ha)):
                best=max((A({n:S[n]+w*L[n] for n in ns},a,neg) or 0,w) for w in (0,.25,.5,1,2,4,8))
                w=best[1]
                bj=A({n:S[n]+w*L[n] for n in ns},b,neg); bl=A(L,b,neg)
                if bj is not None and bl is not None: res.append((bj,bl,w))
        d=[x-y for x,y,_ in res]
        print(f"{tag}.{var}.{key} neg={'+'.join(neg)} heldout combo={statistics.mean(x for x,_,_ in res):.3f} overlap={statistics.mean(y for _,y,_ in res):.3f} diff={statistics.mean(d):+.3f} frac_combo_better={sum(1 for x in d if x>0)/len(d):.2f} mean_w={statistics.mean(w for *_,w in res):.2f}")
