"""J-6501: read-only comparison of three live-time measures, per window, per day and per open live-hours gate.

  rows        rows of data/sleep_pressure_log.jsonl x 65 s (the job queue's definition, job_gate.py)
  buckets     distinct 65 s buckets holding a row, x 65 s
  boot        lifetimes from nascence.log boot lines (scripts/du_lifetimes.py)
  log-active  consecutive nascence.log lines no more than 600 s apart, summed (the check on the others)

Usage: python scripts/live_time_compare.py OUT.json     (NASCENCE_ROOT picks the tree whose data/ is read)
Reads data/ and docs/job_queue.jsonl only; writes only OUT.json. Log times are taken as NZDT (UTC+13), so rows
before 2026-09-27 are skipped. Review: docs/reviews/live_time_measure_J-6501_2026-12-25.md."""
import os, sys, json, bisect, time, calendar, re
sys.path.insert(0, 'C:/Users/USER/.claude/skills/job-queue')
import job_gate as jg
from pathlib import Path
ROOT = Path(os.environ.get('NASCENCE_ROOT') or Path(__file__).resolve().parent.parent); jg.ROOT = ROOT
OUT = sys.argv[1]
hb = jg._heartbeat_ts()
# log line times (NZDT = UTC+13 for everything after 2026-09-27)
lt = []
pat = re.compile(r'^(\d{4})-(\d\d)-(\d\d) (\d\d):(\d\d):(\d\d),')
with open(ROOT / 'data' / 'nascence.log', encoding='utf-8', errors='replace') as f:
    for ln in f:
        if not ln.startswith('2026-1') and not ln.startswith('2026-09-2') and not ln.startswith('2026-09-30'):
            continue
        m = pat.match(ln)
        if m:
            y, mo, d, h, mi, s = map(int, m.groups())
            lt.append(calendar.timegm((y, mo, d, h, mi, s)) - 13 * 3600)
lt.sort()
CAP = 600.0
cum = [0.0]
for a, b in zip(lt, lt[1:]):
    g = b - a
    cum.append(cum[-1] + (g if g <= CAP else 0.0))
def log_hours(t0, t1):
    i = bisect.bisect_left(lt, t0); j = bisect.bisect_left(lt, t1) - 1
    if j <= i: return 0.0
    return (cum[j] - cum[i]) / 3600.0
def rows_h(t0, t1):
    return (bisect.bisect_left(hb, t1) - bisect.bisect_left(hb, t0)) * 65 / 3600.0
def bucket_h(t0, t1):
    i = bisect.bisect_left(hb, t0); j = bisect.bisect_left(hb, t1)
    return len({int(x // 65) for x in hb[i:j]}) * 65 / 3600.0
def span_h(t0, t1, cap=300.0):
    i = bisect.bisect_left(hb, t0); j = bisect.bisect_left(hb, t1)
    return sum(min(b - a, cap) if (b - a) <= cap else 0 for a, b in zip(hb[i:j], hb[i + 1:j])) / 3600.0
sys.path.insert(0, str(Path(__file__).resolve().parent))
import du_lifetimes as dl
life = dl.load(log_path=ROOT / 'data' / 'nascence.log')['lifetimes']
def boot_h(t0, t1):
    return sum(max(0.0, min(l['end'], t1) - max(l['start'], t0)) for l in life) / 3600.0
now = lt[-1]
res = {'now': now, 'windows': {}, 'gates': [], 'days': []}
for nm, d in (('7d', 7), ('14d', 14), ('30d', 30), ('60d', 60)):
    t0 = now - d * 86400
    res['windows'][nm] = dict(rows=round(rows_h(t0, now), 1), buckets=round(bucket_h(t0, now), 1), hb_span=round(span_h(t0, now), 1),
                              log=round(log_hours(t0, now), 1), boot=round(boot_h(t0, now), 1))
for k in range(30, 0, -1):
    t0 = now - k * 86400; t1 = t0 + 86400
    res['days'].append((time.strftime('%m-%d', time.gmtime(t0 + 13 * 3600)), round(rows_h(t0, t1), 1), round(bucket_h(t0, t1), 1), round(log_hours(t0, t1), 1), round(boot_h(t0, t1), 1)))
jobs = {}
for ln in open(ROOT / 'docs' / 'job_queue.jsonl', encoding='utf-8'):
    try: r = json.loads(ln)
    except Exception: continue
    if r.get('id'): jobs[r['id']] = r
for r in jobs.values():
    g = r.get('gate')
    if r.get('status') not in ('open', 'in_progress') or not isinstance(g, dict) or g.get('kind') != 'live_hours':
        continue
    since = g.get('since_ts'); note = ''
    try:
        if g.get('after_commit') and not g.get('boot_after'):
            g2, note = jg.resolve_after_commit(g)
            if g2 is not None: g2, note = jg._resolve_boot_after(g2)
            since = g2['since_ts'] if g2 else None
        elif g.get('boot_after'):
            g2, note = jg._resolve_boot_after(g)
            since = g2['since_ts'] if g2 else None
    except Exception as e:
        since = None; note = repr(e)[:60]
    if since is None:
        res['gates'].append(dict(id=r['id'], need=g['hours'], anchor=None, note=note)); continue
    res['gates'].append(dict(id=r['id'], need=g['hours'], anchor=time.strftime('%m-%d', time.gmtime(since + 13 * 3600)),
                             rows=round(rows_h(since, now + 1), 1), buckets=round(bucket_h(since, now + 1), 1),
                             log=round(log_hours(since, now + 1), 1), boot=round(boot_h(since, now + 1), 1)))
json.dump(res, open(OUT, 'w'), indent=1)
print('windows', json.dumps(res['windows']))
print('gates', len(res['gates']))
for x in sorted(res['gates'], key=lambda x: x['id']):
    if x.get('anchor') is None: print(x['id'], 'unanchored', x['note']); continue
    met = lambda v: 'MET' if v >= x['need'] else '-'
    print(x['id'], x['anchor'], 'need', x['need'], 'rows', x['rows'], met(x['rows']), 'buckets', x['buckets'], met(x['buckets']), 'log', x['log'], met(x['log']), 'boot', x['boot'], 'rows/log', round(x['rows'] / x['log'], 2) if x['log'] else None)
print('day rows buckets log boot'); 
for d in res['days']: print(*d)
