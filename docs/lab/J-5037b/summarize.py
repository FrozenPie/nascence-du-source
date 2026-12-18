import json, math, collections
def wil(k, n, z=1.96):
    if n == 0: return (None, None)
    p = k / n; d = 1 + z*z/n; c = (p + z*z/(2*n))/d; h = z*math.sqrt(p*(1-p)/n + z*z/(4*n*n))/d
    return round(c-h, 2), round(c+h, 2)
rows = [json.loads(l) for l in open('C:/Nascence/docs/lab/J-5037b/ablate_runs.jsonl', encoding='utf-8')]
rows = [r for r in rows if 'cond' in r]
ok = [r for r in rows if r['cause'] in (None, 'empty', 'parse')]
err = len(rows) - len(ok)
print('calls', len(rows), 'transport errors/timeouts', err)
agg = collections.defaultdict(lambda: [0, 0])
for r in ok:
    a = agg[(r['grp'], r['cond'])]; a[1] += 1; a[0] += r['cause'] == 'empty'
conds = sorted({c for _, c in agg}, key=lambda c: (c != 'baseline', c))
print('%-16s %-22s %-22s' % ('cond', 'always-empty set', 'never-empty set'))
for c in conds:
    cells = []
    for g in 'EN':
        k, n = agg.get((g, c), [0, 0]); lo, hi = wil(k, n)
        cells.append('%d/%d=%.2f [%s-%s]' % (k, n, k/n if n else 0, lo, hi))
    print('%-16s %-22s %-22s' % (c, cells[0], cells[1]))
# per-payload flips on E set: payload-level empty fraction vs baseline
pp = collections.defaultdict(lambda: collections.defaultdict(list))
for r in ok:
    if r['grp'] == 'E': pp[r['cond']][r['id']].append(r['cause'] == 'empty')
print('\nE set: payloads whose empty share fell by >=2/3 trials-equivalent vs baseline (mean empty frac)')
for c in conds:
    if c == 'baseline': continue
    flips = 0; tot = 0
    for i, v in pp[c].items():
        b = pp['baseline'].get(i)
        if b and v: tot += 1; flips += (sum(v)/len(v)) <= (sum(b)/len(b)) - 0.5
    print('%-16s flipped_toward_nonempty %d/%d payloads' % (c, flips, tot))
