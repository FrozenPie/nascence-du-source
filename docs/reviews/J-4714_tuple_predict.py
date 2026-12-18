"""J-4714: does the experienced tuple at t predict t+1? Read-only on a scratch copy. See the prereg doc."""
import json, sys, collections, math
import numpy as np
from sklearn.ensemble import HistGradientBoostingClassifier

SRC = sys.argv[1]
rows = {}
for l in open(SRC, encoding='utf-8', errors='replace'):
    l = l.strip().strip('\x00')
    if not l:
        continue
    try:
        r = json.loads(l)
    except Exception:
        continue
    if r.get('source') != 'idle' or 'stamp' in r:
        continue
    rows[r['ts']] = r
ts_sorted = sorted(rows)
R = [rows[t] for t in ts_sorted]
pairs = [(i, i + 1) for i in range(len(R) - 1) if 0 < R[i + 1]['ts'] - R[i]['ts'] <= 300]
ntr = int(len(pairs) * 0.7)
train, test = pairs[:ntr], pairs[ntr:]
print('rows', len(R), 'pairs', len(pairs), 'train', len(train), 'test', len(test))

# tercile edges fitted on train rows
def edges(key):
    v = sorted(R[i]['affect'].get(key, 0.0) or 0.0 for i, _ in train)
    return v[len(v) // 3], v[2 * len(v) // 3]
VE, AE = edges('valence'), edges('arousal')
def terc(x, e):
    x = x or 0.0
    return 0 if x < e[0] else (1 if x < e[1] else 2)

COORDS = ['place', 'standpoint', 'weather', 'light_band', 'warmth', 'fire', 'tide', 'valence', 'arousal', 'sounds']
def coord(r, k):
    p = r.get('place')
    if k == 'fire':
        return str(r.get('fire')) if p == 'study' else 'none'
    if k == 'tide':
        return str(r.get('tide')) if p == 'shore' else 'none'
    if k == 'valence':
        return str(terc((r.get('affect') or {}).get('valence'), VE))
    if k == 'arousal':
        return str(terc((r.get('affect') or {}).get('arousal'), AE))
    if k == 'sounds':
        n = r.get('n_sounds') or 0
        return '0' if n == 0 else ('1-2' if n <= 2 else '3+')
    v = r.get(k)
    return 'none' if v is None else str(v)

hour = lambda r: int((r['ts'] % 86400) // 3600)
E = [{k: coord(r, k) for k in COORDS} for r in R]

# features: one-hot of full tuple at t + hour sin/cos
vocab = {k: sorted({E[i][k] for i, _ in pairs}) for k in COORDS}
def feat(i):
    f = []
    for k in COORDS:
        f.extend(1.0 if E[i][k] == v else 0.0 for v in vocab[k])
    h = hour(R[i]) / 24 * 2 * math.pi
    f += [math.sin(h), math.cos(h)]
    return f
Xtr = np.array([feat(i) for i, _ in train]); Xte = np.array([feat(i) for i, _ in test])
days = np.array([int(R[i]['ts'] // 86400) for i, _ in test])
rng = np.random.default_rng(0)
ud = np.unique(days)
bidx = [np.concatenate([np.where(days == d)[0] for d in rng.choice(ud, len(ud))]) for _ in range(1000)]

res = {}
for k in COORDS:
    ytr = np.array([E[j][k] for _, j in train]); yte = np.array([E[j][k] for _, j in test])
    cur = np.array([E[i][k] for i, _ in test])
    P = cur
    byh = collections.defaultdict(collections.Counter)
    for _, j in train:
        byh[hour(R[j])][E[j][k]] += 1
    glob = collections.Counter(ytr).most_common(1)[0][0]
    C = np.array([byh[hour(R[j])].most_common(1)[0][0] if byh[hour(R[j])] else glob for _, j in test])
    if len(set(ytr)) == 1:
        M = np.array([ytr[0]] * len(test))
    else:
        m = HistGradientBoostingClassifier(max_iter=100, learning_rate=0.1, early_stopping=False, random_state=0).fit(Xtr, ytr)
        M = m.predict(Xte)
    accP, accC, accM = (P == yte).mean(), (C == yte).mean(), (M == yte).mean()
    best = np.maximum((P == yte), (C == yte)).astype(float)  # not used for bar; bar uses max of means
    base = max(accP, accC)
    diff = (M == yte).astype(float)
    sP, sC = (P == yte).astype(float), (C == yte).astype(float)
    bs = []
    for b in bidx:
        bs.append(max(0, 0) + diff[b].mean() - max(sP[b].mean(), sC[b].mean()))
    lo = float(np.percentile(bs, 2.5)); hi = float(np.percentile(bs, 97.5))
    chg = yte != cur
    nchg = int(chg.sum())
    rec = float((M[chg] == yte[chg]).mean()) if nchg else float('nan')
    predchg = M != cur
    prec = float((M[predchg] == yte[predchg]).mean()) if predchg.sum() else float('nan')
    sig = (accM - base >= 0.01) and lo > 0
    res[k] = dict(P=accP, C=accC, M=accM, gain=accM - base, lo=lo, hi=hi, n_change=nchg, change_rate=nchg / len(test),
                  M_recall_on_change=rec, M_pred_change_n=int(predchg.sum()), M_pred_change_prec=prec, signal=bool(sig))
    print(f"{k:11s} P={accP:.4f} C={accC:.4f} M={accM:.4f} gain={100*(accM-base):+.2f}pp CI[{100*lo:+.2f},{100*hi:+.2f}] "
          f"chg={nchg}({100*nchg/len(test):.1f}%) Mrec={rec:.3f} Mpred={int(predchg.sum())} Mprec={prec:.3f} SIG={sig}")

nsig = sum(v['signal'] for v in res.values())
nontriv = [k for k, v in res.items() if v['signal'] and v['P'] < 0.95]
verdict = 'HOLDS' if nsig >= 3 and nontriv else ('PARTIAL' if nsig >= 1 else 'FAILS')
print('n_signal', nsig, 'signal coords with P<0.95:', nontriv, 'VERDICT', verdict)
json.dump(dict(results=res, nsig=nsig, nontrivial=nontriv, verdict=verdict, n_pairs=len(pairs), n_test=len(test)),
          open(sys.argv[2], 'w'), indent=1)
