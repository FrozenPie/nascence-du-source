import os, glob

D = r'C:\Nascence\docs'
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'estate_results.md')
W = []


def pct(xs, q):
    xs = sorted(xs)
    return xs[min(len(xs) - 1, int(q * len(xs)))] if xs else 0


allf = []
W.append('## Estate size (measured %s)' % __import__('time').strftime('%Y-%m-%d %H:%M'))
W.append('| directory | *.md files | median chars | p90 chars | max chars | total chars | files > 100k chars | files > 40k chars |')
W.append('|---|---|---|---|---|---|---|---|')
for sub in ['plans', 'staged', 'plan_history', 'session_handoffs', 'reviews', 'guidelines']:
    xs = []
    for p in glob.glob(os.path.join(D, sub, '*.md')):
        try:
            n = len(open(p, encoding='utf-8', errors='replace').read())
        except OSError:
            continue
        xs.append(n)
        if sub in ('plans', 'staged'):
            allf.append((n, sub + '/' + os.path.basename(p)))
    if xs:
        W.append('| docs/%s | %d | %d | %d | %d | %d | %d | %d |' % (sub, len(xs), pct(xs, .5), pct(xs, .9), max(xs), sum(xs), sum(x > 100000 for x in xs), sum(x > 40000 for x in xs)))
p = os.path.join(D, 'ROADMAP.md')
if os.path.exists(p):
    W.append('\n- docs/ROADMAP.md: %d chars' % len(open(p, encoding='utf-8', errors='replace').read()))
xs = [a for a, _ in allf]
W.append('- plans + staged combined: n=%d median=%d p90=%d max=%d total=%d chars' % (len(xs), pct(xs, .5), pct(xs, .9), max(xs), sum(xs)))
W.append('\n### 15 largest plan/staged docs (measured)\n| file | chars |\n|---|---|')
for n, f in sorted(allf, reverse=True)[:15]:
    W.append('| %s | %d |' % (f, n))
W.append('\n### .jsonl ledgers in docs/ (measured)\n| ledger | lines | bytes | mean bytes/line |\n|---|---|---|---|')
for p in sorted(glob.glob(os.path.join(D, '*.jsonl')), key=os.path.getsize, reverse=True):
    n = 0
    with open(p, 'rb') as f:
        for _ in f:
            n += 1
    s = os.path.getsize(p)
    W.append('| %s | %d | %d | %d |' % (os.path.basename(p), n, s, s / max(1, n)))
open(OUT, 'w', encoding='utf-8').write('\n'.join(W))
print('ok', len(W))
