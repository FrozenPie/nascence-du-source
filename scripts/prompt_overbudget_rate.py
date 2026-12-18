import re, datetime as dt, collections
P = '%Y-%m-%d %H:%M:%S'
start = dt.datetime(2026, 11, 24, 15, 0)
fix = dt.datetime(2026, 11, 25, 20, 35)
last = None; up = [0.0, 0.0]; ob = [collections.Counter(), collections.Counter()]
fo = [0, 0]; cur = [0, 0]; sr = [0, 0]
with open('C:/Nascence/data/nascence.log', encoding='utf-8', errors='replace') as f:
    for i, l in enumerate(f):
        if i < 946000 or not l.startswith('2026-11-2'): continue
        try: t = dt.datetime.strptime(l[:19], P)
        except Exception: continue
        if t < start: continue
        k = t >= fix
        if last and (t - last).total_seconds() < 300: up[k] += (t - last).total_seconds()
        last = t
        if 'PROMPT OVER BUDGET' in l:
            m = re.search(r'caller ([^)]+)\)', l); ob[k][m.group(1) if m else '?'] += 1
        ll = l.lower()
        if '11441' in l and ('failover' in ll or 'transport' in ll or 'falling back' in ll): fo[k] += 1
for k, nm in ((0, 'BEFORE fix boot'), (1, 'AFTER fix boot')):
    h = up[k] / 3600
    print(nm, 'uptime h', round(h, 1), 'over-budget', sum(ob[k].values()), 'per 10h', round(sum(ob[k].values()) / h * 10, 1), '| :11441 failover-ish lines', fo[k], 'per 10h', round(fo[k] / h * 10, 1))
    for c, n in ob[k].most_common(): print('    ', n, c)
