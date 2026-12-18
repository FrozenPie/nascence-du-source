import csv, zlib, lzma, difflib, sys, statistics
csv.field_size_limit(10**9)
P = sys.argv[1]
rows = list(csv.DictReader(open(P, encoding='utf-8'), delimiter='\t'))
def clen(b): return len(zlib.compress(b, 9))
def llen(b): return len(lzma.compress(b, format=lzma.FORMAT_RAW, filters=[{"id": lzma.FILTER_LZMA2, "preset": 9}]))
def feats(a, b):
    A, B = a.encode(), b.encode()
    ca, cb, cab = clen(A), clen(B), clen(A + B)
    ncd_z = (cab - min(ca, cb)) / max(ca, cb)
    la, lb, lab = llen(A), llen(B), llen(A + B)
    ncd_l = (lab - min(la, lb)) / max(la, lb)
    # delta: compress the longer given the shorter as dictionary (a stored-delta size)
    s, l = (A, B) if len(A) <= len(B) else (B, A)
    c = zlib.compressobj(9, zdict=s[-32768:]); d = len(c.compress(l) + c.flush())
    delta = d / max(1, clen(l))
    # Trinary literal: XOR at offset 0, padded; zero fraction
    n = max(len(A), len(B)); a2, b2 = A.ljust(n, b'\0'), B.ljust(n, b'\0')
    xz = sum(1 for x, y in zip(a2, b2) if x == y) / n
    sm = difflib.SequenceMatcher(None, a, b, autojunk=False).ratio()
    return {'cosine': float(r['cosine']), 'ncd_zlib(-)': -ncd_z, 'ncd_lzma(-)': -ncd_l,
            'delta_ratio(-)': -delta, 'xor_zero_frac': xz, 'difflib_ratio': sm}
def auc(pos, neg):
    w = t = 0
    for p in pos:
        for q in neg:
            t += 1; w += 1 if p > q else 0.5 if p == q else 0
    return w / t if t else float('nan')
data = []
for r in rows:
    f = feats(r['text_a'], r['text_b']); f['y'] = r['label'] == 'same thought restated'
    f['exact'] = r['exact'] == '1'; f['cos'] = float(r['cosine']); data.append(f)
def report(name, sub):
    pos = [d for d in sub if d['y']]; neg = [d for d in sub if not d['y']]
    print(f"\n{name}: n={len(sub)} same={len(pos)} not={len(neg)}")
    if not pos or not neg: print('  (one class empty)'); return
    for k in ['cosine', 'ncd_zlib(-)', 'ncd_lzma(-)', 'delta_ratio(-)', 'xor_zero_frac', 'difflib_ratio']:
        print(f"  AUC {k:16s} {auc([d[k] for d in pos],[d[k] for d in neg]):.3f}")
report('ALL labelled', data)
report('exact-rule MISSES only', [d for d in data if not d['exact']])
report('cosine 0.80-0.95 (ambiguous zone)', [d for d in data if 0.80 <= d['cos'] < 0.95])
report('cosine 0.85-0.95 and not exact', [d for d in data if 0.85 <= d['cos'] < 0.95 and not d['exact']])

import random
random.seed(7)
def boot(sub, k1, k2, B=1000):
    diffs = []
    for _ in range(B):
        s = [random.choice(sub) for _ in sub]
        pos = [d for d in s if d['y']]; neg = [d for d in s if not d['y']]
        if not pos or not neg: continue
        diffs.append(auc([d[k1] for d in pos],[d[k1] for d in neg]) - auc([d[k2] for d in pos],[d[k2] for d in neg]))
    diffs.sort(); return diffs[int(.025*len(diffs))], diffs[int(.975*len(diffs))]
sub = [d for d in data if not d['exact']]
print('\nBootstrap 95pct CI of AUC difference, exact-rule misses (n=' + str(len(sub)) + '):')
for k in ['ncd_zlib(-)', 'delta_ratio(-)', 'difflib_ratio']:
    lo, hi = boot(sub, k, 'cosine'); print(f"  {k:16s} minus cosine: [{lo:+.3f}, {hi:+.3f}]")
lo, hi = boot(sub, 'ncd_zlib(-)', 'difflib_ratio'); print(f"  ncd_zlib minus difflib: [{lo:+.3f}, {hi:+.3f}]")
# complementarity: same-thought misses ranked in bottom half by cosine but top half by ncd
import statistics
mc = statistics.median(d['cosine'] for d in sub); mn = statistics.median(d['ncd_zlib(-)'] for d in sub)
pos = [d for d in sub if d['y']]
print(f"\nSame-thought pairs among misses: {len(pos)}; low cosine & high ncd: {sum(1 for d in pos if d['cosine']<mc and d['ncd_zlib(-)']>=mn)}; high cosine & low ncd: {sum(1 for d in pos if d['cosine']>=mc and d['ncd_zlib(-)']<mn)}")
