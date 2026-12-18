"""J-2618: per-loop cue repetition from coupling_ride cue_hash (read-only). Usage: python scripts/cue_repetition_read.py [shadow.jsonl]"""
import json, sys, collections
p = sys.argv[1] if len(sys.argv) > 1 else 'data/memory_service_shadow.jsonl'
rows = []
for l in open(p, encoding='utf-8', errors='replace'):
    try: d = json.loads(l)
    except Exception: continue
    if d.get('kind') != 'coupling_ride': continue
    v = d.get('value') or {}
    if not isinstance(v, dict) or not v.get('cue_hash'): continue
    rows.append((d['ts'], d.get('stop'), d.get('line'), v['cue_hash']))
rows.sort()
print('rides with cue_hash', len(rows), 'span days', round((rows[-1][0]-rows[0][0])/86400, 1))
by = collections.defaultdict(list)
for ts, stop, line, h in rows: by[stop].append((ts, h))
for stop, lst in sorted(by.items()):
    last = {}; seen24 = 0; seen_ever = 0; ever = set()
    for ts, h in lst:
        if h in last and ts - last[h] <= 86400: seen24 += 1
        if h in ever: seen_ever += 1
        last[h] = ts; ever.add(h)
    n = len(lst); d = len(ever)
    days = (lst[-1][0]-lst[0][0])/86400 or 1
    print(f'{stop:12s} rides={n} distinct={d} exact_repeat={1-d/n:.3f} seen_prev24h={seen24/n:.3f} (n={seen24}) rides/day={n/days:.1f} misses/day={(n-seen24)/days:.1f}')
n = len(rows); last = {}; s = 0
for ts, stop, line, h in rows:
    if h in last and ts-last[h] <= 86400: s += 1
    last[h] = ts
days = (rows[-1][0]-rows[0][0])/86400
print(f'ALL rides={n} seen_prev24h={s/n:.3f} misses/day={(n-s)/days:.1f}')
