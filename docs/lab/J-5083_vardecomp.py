import json, random, numpy as np
# Pre-registered bar (written before run): a dim has a per-session baseline if
#  (a) ICC1 (between-session share of variance, sessions = gaps<=3600s, >=10 pts) >= 0.30, AND
#  (b) ICC1 exceeds the 95th pct of a null where the same series is cut into blocks of the same sizes
#      at random cut points ignoring gaps (controls for within-stretch autocorrelation).
rows = []
for l in open('C:/Nascence/data/affect_log.jsonl', encoding='utf-8', errors='replace'):
    try: r = json.loads(l)
    except Exception: continue
    if r.get('ts') is None or 'affect' not in r: continue
    rows.append(r)
rows.sort(key=lambda r: r['ts'])
ts = np.array([r['ts'] for r in rows])
cut = np.where(np.diff(ts) > 3600)[0] + 1
idx = np.split(np.arange(len(ts)), cut)
idx = [i for i in idx if len(i) >= 10]
sizes = [len(i) for i in idx]
print('rows', len(rows), 'sessions>=10', len(idx), 'median size', int(np.median(sizes)), 'covered pts', sum(sizes))

def icc(groups):
    allv = np.concatenate(groups); N = len(allv); k = len(groups)
    gm = allv.mean()
    ssb = sum(len(g) * (g.mean() - gm) ** 2 for g in groups)
    ssw = sum(((g - g.mean()) ** 2).sum() for g in groups)
    msb = ssb / (k - 1); msw = ssw / (N - k)
    n0 = (N - sum(len(g) ** 2 for g in groups) / N) / (k - 1)
    return (msb - msw) / (msb + (n0 - 1) * msw)

random.seed(5083); np.random.seed(5083)
for d in ['joy', 'fear', 'anger', 'trust', 'surprise', 'disgust', 'valence', 'arousal']:
    v = np.array([r['affect'][d] for r in rows], float)
    groups = [v[i] for i in idx]
    if np.concatenate(groups).std() == 0:
        print(d, 'constant'); continue
    obs = icc(groups)
    # null: concatenate covered points in time order, cut into same sized blocks at random order of sizes (ignores gaps)
    cat = np.concatenate(groups)
    nulls = []
    for _ in range(300):
        sz = sizes[:]; random.shuffle(sz)
        # random start offset so cut points differ
        off = random.randrange(0, 30)
        arr = np.roll(cat, -off); p = 0; gs = []
        for s in sz:
            if p + s > len(arr): break
            gs.append(arr[p:p + s]); p += s
        if len(gs) > 2: nulls.append(icc(gs))
    p95 = np.percentile(nulls, 95); nm = np.mean(nulls)
    verdict = 'PASS' if (obs >= 0.30 and obs > p95) else 'fail'
    print(f'{d:9s} ICC1={obs:.3f} null_mean={nm:.3f} null_p95={p95:.3f} {verdict}')
# day-level too: sessions = calendar days
days = np.floor((ts - 12 * 3600) / 86400).astype(int)
print('--- day-level (UTC-ish day) ---')
for d in ['joy', 'trust', 'arousal']:
    v = np.array([r['affect'][d] for r in rows], float)
    gs = [v[days == x] for x in np.unique(days) if (days == x).sum() >= 10]
    print(d, 'days', len(gs), 'ICC1 day', round(icc(gs), 3))
