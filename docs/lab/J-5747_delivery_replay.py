"""J-5747: technical_positioning_audit Phase 4 level 2, delivery half. Read-only, no model calls, imports nothing
from core. Parameters and measures are pre-registered in J-5747_prereg.md.

Usage: python J-5747_delivery_replay.py [LOG] [FULL_OUTPUT_JSON]
"""
import bisect, collections, json, math, statistics, sys

GAP = 300.0          # a longer gap between log rows is a restart / not live
CAPACITY = 3.0       # token bucket
POLICIES = ('residual', 'none', 'all', 'fixed', 'bucket', 'novelty')


def load(path):
    """(reader-line -> moments, excluded counter). A moment is (live_s, boot, value, fire, first_read)."""
    lines, ex = collections.defaultdict(list), collections.Counter()
    prev, live, boot = None, 0.0, 0
    with open(path, encoding='utf-8', errors='replace') as fh:
        for raw in fh:
            try:
                r = json.loads(raw)
                t = float(r['ts'])
            except Exception:
                ex['unparseable'] += 1
                continue
            if prev is not None:
                if t - prev > GAP:
                    boot += 1
                else:
                    live += max(0.0, t - prev)
            prev = t
            if r.get('kind') not in ('probe', 'ride'):
                continue
            gates = r.get('gates') or {}
            head = (r['kind'], r['stop'], r['line'])
            if not gates:
                ex['no gate | %s %s %s %s' % (head + (r.get('dose'),))] += 1
                continue
            for key, g in gates.items():
                if g.get('residual_dropped'):
                    ex['dropped D-0750 | ' + key] += 1
                elif 'fresh' not in g:
                    ex['pre D-0446 | ' + key] += 1
                else:
                    fire = g.get('residual_fire') is True
                    first = g.get('fresh') is True and g.get('residual_fire') is None
                    lines[head + (key, r.get('dose'))].append(
                        (live, boot, (r.get('value') or {}).get(key), fire, first))
    return lines, ex


def bucket_run(ms, rate):
    out, tokens, last = [], CAPACITY, ms[0][0]
    for i, m in enumerate(ms):
        tokens = min(CAPACITY, tokens + rate * (m[0] - last))
        last = m[0]
        if tokens >= 1.0:
            tokens -= 1.0
            out.append(i)
    return out


def bucket(ms, n):
    if n == 0:
        return []
    lo, hi = 0.0, 10.0
    best = bucket_run(ms, lo)
    for _ in range(50):
        mid = (lo + hi) / 2
        got = bucket_run(ms, mid)
        if abs(len(got) - n) < abs(len(best) - n):
            best = got
        if len(got) < n:
            lo = mid
        else:
            hi = mid
    return best


def novelty(ms):
    out, boot, last = [], None, None
    for i, m in enumerate(ms):
        if m[1] != boot or m[2] != last:
            out.append(i)
            boot, last = m[1], m[2]
    return out


def deliveries(ms):
    res = [i for i, m in enumerate(ms) if m[3]]
    n, total = len(res), len(ms)
    fixed = [int((i + 0.5) * total / n) for i in range(n)]
    return {'residual': res, 'none': [], 'all': list(range(total)), 'fixed': fixed,
            'bucket': bucket(ms, n), 'novelty': novelty(ms)}


def changes(ms):
    """[(index of the change, end index exclusive)] -- the window in which the new value is still current."""
    starts = [i for i in range(1, len(ms)) if ms[i][1] == ms[i - 1][1] and ms[i][2] != ms[i - 1][2]]
    out = []
    for s in starts:
        e = s + 1
        while e < len(ms) and ms[e][1] == ms[s][1] and ms[e][2] == ms[s][2]:
            e += 1
        out.append((s, e))
    return out


def pctl(xs, q):
    return None if not xs else sorted(xs)[min(len(xs) - 1, int(math.ceil(q * len(xs))) - 1)]


def measure(ms, sel, live_s, chg):
    times = [ms[i][0] for i in sel]
    gaps = [b - a for a, b in zip(times, times[1:])]
    burst = None
    if len(gaps) >= 2:
        mu, sd = statistics.fmean(gaps), statistics.pstdev(gaps)
        burst = (sd - mu) / (sd + mu) if sd + mu else None
    peak = max((j - bisect.bisect_right(times, t - 3600.0) + 1 for j, t in enumerate(times)), default=0)
    lags = []
    for s, e in chg:
        j = bisect.bisect_left(sel, s)
        if j < len(sel) and sel[j] < e:
            lags.append(ms[sel[j]][0] - ms[s][0])
    return {'n': len(sel), 'per_live_hour': len(sel) / (live_s / 3600.0) if live_s else None,
            'burstiness': burst, 'peak_hour': peak,
            'change_share': len(lags) / len(chg) if chg else None,
            'lag_med_s': pctl(lags, 0.5), 'lag_p90_s': pctl(lags, 0.9)}


def overlap(tp, na, nb, total):
    """a = first policy, b = second (the reference for precision and recall)."""
    p, q = na / total, nb / total
    union = na + nb - tp
    return {'tp': tp, 'precision': tp / na if na else None, 'recall': tp / nb if nb else None,
            'f1': 2 * tp / (na + nb) if na + nb else None, 'jaccard': tp / union if union else None,
            'base_a': p, 'base_b': q, 'chance_jaccard': p * q / (p + q - p * q) if p + q else None}


def f(x):
    return 'na' if x is None else ('%d' % x if isinstance(x, int) else '%.3f' % x)


def main(path, out_path=None):
    lines, ex = load(path)
    full = {'excluded': dict(ex), 'lines': {}}
    pool = collections.defaultdict(collections.Counter)
    for name, ms in sorted(lines.items()):
        live_s = sum(b[0] - a[0] for a, b in zip(ms, ms[1:]) if b[0] - a[0] <= GAP)
        sets = deliveries(ms)
        chg = changes(ms)
        label = ' | '.join(str(x) for x in name)
        rec = {'moments': len(ms), 'live_hours': live_s / 3600.0, 'changes': len(chg),
               'first_reads_not_delivered': sum(m[4] for m in ms),
               'policies': {p: measure(ms, sets[p], live_s, chg) for p in POLICIES}, 'overlap': {}}
        for i, a in enumerate(POLICIES):
            for b in POLICIES[i + 1:]:
                tp = len(set(sets[a]) & set(sets[b]))
                rec['overlap']['%s vs %s' % (a, b)] = overlap(tp, len(sets[a]), len(sets[b]), len(ms))
                if a == 'residual':
                    pool[b].update(tp=tp, na=len(sets[a]), nb=len(sets[b]), total=len(ms))
        full['lines'][label] = rec
        print('\n## %s  moments=%d live_h=%.1f changes=%d first_reads=%d'
              % (label, rec['moments'], rec['live_hours'], rec['changes'], rec['first_reads_not_delivered']))
        for p in POLICIES:
            m = rec['policies'][p]
            print('  %-8s ' % p + ' '.join('%s=%s' % (k, f(v)) for k, v in m.items()))
        for b in ('fixed', 'bucket', 'novelty', 'all'):
            print('  residual vs %-7s ' % b
                  + ' '.join('%s=%s' % (k, f(v)) for k, v in rec['overlap']['residual vs ' + b].items()))
    full['pooled'] = {b: overlap(c['tp'], c['na'], c['nb'], c['total']) for b, c in pool.items() if c['total']}
    print('\n## pooled, residual against each')
    for b, m in full['pooled'].items():
        print('  %-8s ' % b + ' '.join('%s=%s' % (k, f(v)) for k, v in m.items()))
    print('\n## excluded', json.dumps(full['excluded'], sort_keys=True))
    if out_path:
        with open(out_path, 'w', encoding='utf-8') as fh:
            json.dump(full, fh, indent=1)


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    main(sys.argv[1] if len(sys.argv) > 1 else 'C:/Nascence/data/coupling_rides.jsonl',
         sys.argv[2] if len(sys.argv) > 2 else None)
