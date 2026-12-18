"""J-6127: cause mix, round agreement, and the hinted arm reweighted to the live retried/not mix. No model call."""
import collections, json, random, statistics
from pathlib import Path
RUNS = Path(__file__).resolve().parent.parent / 'J-6127_data' / 'runs.jsonl'
rows = {(r['round'], r['ts'], r['arm']): r for r in map(json.loads, RUNS.open(encoding='utf-8'))
        if 'arm' in r and r['cause'] != 'http'}
cause = collections.Counter((r['grp'], r['live_retried'], r['arm'], str(r['cause'])) for r in rows.values())
for k in sorted(cause, key=str):
    print(k, cause[k])
for arm in ('without', 'with'):
    g = [r['gen_s'] for r in rows.values() if r['arm'] == arm]
    print(arm, 'gen_s median', statistics.median(g))
agree = collections.Counter()
for (rd, ts, arm), r in rows.items():
    if rd == 0 and (1, ts, arm) in rows:
        agree[(r['cause'] == 'empty') == (rows[(1, ts, arm)]['cause'] == 'empty')] += 1
print('rounds agree on empty', dict(agree))
strata = collections.defaultdict(lambda: collections.defaultdict(dict))   # live_retried -> ts -> (rd, arm)
for (rd, ts, arm), r in rows.items():
    if r['grp'] == 'H':
        strata[r['live_retried']][ts][(rd, arm)] = r['cause']
for w in (194 / 1053, 0.34):   # share of retried: tick rows only (the sampled pool) / F-7120 all hinted asks
    for label, hit in (('empty', lambda c: c == 'empty'), ('lost', lambda c: c is not None)):
        def est(pick):
            tot = {'without': 0.0, 'with': 0.0}
            for s, wt in ((True, w), (False, 1 - w)):
                for arm in tot:
                    xs = [hit(c) for d in pick[s] for (rd, a), c in d.items() if a == arm]
                    tot[arm] += wt * sum(xs) / len(xs)
            return tot
        base = {s: list(d.values()) for s, d in strata.items()}
        rng, boots = random.Random(1), []
        for _ in range(4000):
            e = est({s: rng.choices(d, k=len(d)) for s, d in base.items()})
            boots.append(e['with'] - e['without'])
        boots.sort()
        e = est(base)
        print('w=%.2f %s without %.3f with %.3f diff %+.3f [%+.3f, %+.3f]'
              % (w, label, e['without'], e['with'], e['with'] - e['without'], boots[99], boots[3899]))
