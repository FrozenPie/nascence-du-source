import os, sys, re, json, time, statistics as st
from collections import Counter, defaultdict

ROOT = r'C:\Users\USER\.claude\projects\C--Nascence'
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'scan_results.md')
SNIP = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'snippets.txt')
NOW = time.time()
CUT = sys.argv[1] if len(sys.argv)>1 else '2026-11-28'
RECENT = 30 * 86400

DIRS = ['docs/plans/', 'docs/staged/', 'docs/plan_history/', 'docs/session_handoffs/',
        'docs/reviews/', 'docs/guidelines/']
LEDGERS = ['job_queue.jsonl', 'findings.jsonl', 'decisions.jsonl', 'ideas.jsonl', 'thoughts.jsonl']
TOOLS = [('estate', r'estate\.py'), ('job_queue', r'job_queue\.py'), ('decide', r'decide\.py'), ('findings_log', r'findings_log\.py'),
         ('idea_log', r'idea_log\.py'), ('thought_log', r'thought_log\.py'), ('plan_index', r'plan_index\.py'),
         ('plan_state', r'plan_state\.py'), ('plan_ledger', r'plan_ledger\.py'),
         ('plan_maintain', r'plan_maintain\w*(?:\.py)?'), ('session_handoff', r'session_handoff\.py'),
         ('memory_links', r'memory_links\.py'), ('build_edges', r'build_edges\.py')]
TOOL_RE = [(n, re.compile(p + r'''["']?(?:\s+(?:--?[\w-]+(?:[= ]\S+)?\s+)*?([a-z][\w-]*))?''')) for n, p in TOOLS]
STALE_RE = re.compile(r'\b(stale|outdated|superseded|out of date|contradict\w*|too long|too large)\b', re.I)
TROUBLE = [('truncated', re.compile(r'truncated', re.I)),
           ('exceeds maximum', re.compile(r'exceeds maximum', re.I)),
           ('File content (', re.compile(r'File content \(')),
           ('too large', re.compile(r'too large', re.I)),
           ('persisted-output', re.compile(r'<persisted-output>|Full output saved to', re.I))]


def norm(p):
    return (p or '').replace('\\', '/').lower()


def doc_key(p):
    """return (dir, key) if path is in the planning estate"""
    n = norm(p)
    for d in DIRS:
        i = n.find(d)
        if i >= 0:
            return d.rstrip('/'), n[i:]
    if n.endswith('docs/roadmap.md'):
        return 'docs/ROADMAP.md', 'docs/roadmap.md'
    for l in LEDGERS:
        if n.endswith('/' + l) or n == l:
            return 'ledger-jsonl(read)', 'docs/' + l
    return None


def rsize(c):
    if isinstance(c, str):
        return len(c), c
    if isinstance(c, list):
        t = ''.join(b.get('text', '') for b in c if isinstance(b, dict) and b.get('type') == 'text')
        return len(t), t
    return 0, ''


def pct(xs, q):
    if not xs:
        return 0
    xs = sorted(xs)
    return xs[min(len(xs) - 1, int(q * len(xs)))]


def dist(xs):
    if not xs:
        return 'n=0'
    return 'n=%d median=%d p90=%d max=%d mean=%d total=%d' % (len(xs), pct(xs, .5), pct(xs, .9), max(xs), sum(xs) / len(xs), sum(xs))


files = []
for dp, dn, fn in os.walk(ROOT):
    for f in fn:
        if f.endswith('.jsonl'):
            p = os.path.join(dp, f)
            files.append((os.path.getmtime(p), p, os.path.getsize(p)))
files.sort()

seen_use = set()
seen_res = set()
# per-session
S = {}  # path -> dict
# estate call records: id -> dict
pending = {}
recs = []  # finished estate records
snips = []
stale_hits = 0
bad_lines = 0
skipped_blob = 0
t0 = time.time()

for mtime, path, fsz in files:
    is_sub = os.path.dirname(path) != ROOT
    s = {'sub': is_sub, 'recent': NOW - mtime < RECENT, 'total': 0, 'nres': 0, 'estate': 0,
         'cat': Counter(), 'reads': Counter(), 'whole_reads': Counter()}
    S[path] = s
    pending = {}
    near = 0  # assistant text blocks left to inspect after an estate read
    near_doc = ''
    try:
        fh = open(path, encoding='utf-8', errors='replace')
    except OSError:
        continue
    for line in fh:
        if '"api-request-blob"' in line[:300] or '"api-request-blob"' in line[-300:]:
            skipped_blob += 1
            continue
        try:
            d = json.loads(line)
        except Exception:
            bad_lines += 1
            continue
        if (d.get('timestamp') or '') < CUT:
            continue
        t = d.get('type')
        if t not in ('assistant', 'user'):
            continue
        m = d.get('message')
        if not isinstance(m, dict):
            continue
        c = m.get('content')
        if not isinstance(c, list):
            continue
        for b in c:
            if not isinstance(b, dict):
                continue
            bt = b.get('type')
            if bt == 'tool_use' and t == 'assistant':
                i = b.get('id')
                if i in seen_use:
                    continue
                seen_use.add(i)
                name = b.get('name')
                inp = b.get('input') or {}
                if name == 'Read':
                    k = doc_key(inp.get('file_path'))
                    if k:
                        partial = ('offset' in inp and inp.get('offset') not in (None, 0, 1)) or (inp.get('limit') is not None)
                        pending[i] = {'kind': 'read', 'dir': k[0], 'key': k[1], 'partial': bool(partial), 'sess': path}
                        s['reads'][k[1]] += 1
                        if not partial:
                            s['whole_reads'][k[1]] += 1
                        near = 3
                        near_doc = k[1]
                elif name == 'Grep':
                    tgt = norm(inp.get('path')) + ' ' + norm(inp.get('glob'))
                    hit = None
                    for dd in DIRS:
                        if dd.rstrip('/') in tgt:
                            hit = dd.rstrip('/')
                            break
                    if not hit:
                        for l in LEDGERS:
                            if l in tgt:
                                hit = 'ledger:' + l
                                break
                    if not hit and 'roadmap.md' in tgt:
                        hit = 'docs/ROADMAP.md'
                    if not hit and tgt.strip().rstrip('/').endswith('nascence/docs'):
                        hit = 'docs (root, whole tree)'
                    if hit:
                        pending[i] = {'kind': 'grep', 'dir': hit, 'key': inp.get('output_mode') or 'files_with_matches', 'sess': path}
                elif name in ('Bash', 'PowerShell'):
                    cmd = inp.get('command') or ''
                    hits = []
                    for n, rx in TOOL_RE:
                        for mm in rx.finditer(cmd):
                            hits.append((n, mm.group(1) or '(none)'))
                    if hits:
                        hits = list(dict.fromkeys(hits))
                        pending[i] = {'kind': 'tool', 'hits': hits, 'sess': path}
                    else:
                        nc = norm(cmd)
                        if any(l in nc for l in LEDGERS) or any(dd in nc for dd in DIRS[:3]):
                            pending[i] = {'kind': 'shell_direct', 'sess': path}
            elif bt == 'tool_result' and t == 'user':
                i = b.get('tool_use_id')
                if i in seen_res:
                    continue
                seen_res.add(i)
                n, txt = rsize(b.get('content'))
                s['total'] += n
                s['nres'] += 1
                r = pending.pop(i, None)
                if r:
                    r['size'] = n
                    r['err'] = bool(b.get('is_error'))
                    r['sub'] = is_sub
                    r['recent'] = s['recent']
                    tr = []
                    head = txt[:600] + txt[-600:] if r['kind'] != 'read' or r['err'] or n < 3000 else ''
                    for nm, rx in TROUBLE:
                        if rx.search(head):
                            tr.append(nm)
                    r['trouble'] = tr
                    if r['kind'] == 'read':
                        tur = d.get('toolUseResult')
                        if isinstance(tur, dict) and isinstance(tur.get('file'), dict):
                            f = tur['file']
                            r['numLines'] = f.get('numLines')
                            r['totalLines'] = f.get('totalLines')
                    s['estate'] += n
                    s['cat'][r['kind']] += n
                    recs.append(r)
            elif bt == 'text' and t == 'assistant' and near > 0:
                near -= 1
                tx = b.get('text') or ''
                for mm in STALE_RE.finditer(tx):
                    stale_hits += 1
                    if len(snips) < 400:
                        a = max(0, mm.start() - 90)
                        snips.append((near_doc, tx[a:a + 195].replace('\n', ' ')))
                    break
    fh.close()

el = time.time() - t0
W = []
w = W.append


def table(hdr, rows):
    w('| ' + ' | '.join(hdr) + ' |')
    w('|' + '---|' * len(hdr))
    for r in rows:
        w('| ' + ' | '.join(str(x) for x in r) + ' |')
    w('')


nmain = sum(1 for x in S.values() if not x['sub'])
nsub = sum(1 for x in S.values() if x['sub'])
w('## Scan scope (measured)')
w('- transcript files scanned: %d (%d main sessions, %d subagent), %.2f GB, scan time %.0fs' % (len(files), nmain, nsub, sum(f[2] for f in files) / 1e9, el))
w('- mtime range: %s .. %s; files modified in last 30 days: %d' % (time.strftime('%Y-%m-%d', time.localtime(files[0][0])), time.strftime('%Y-%m-%d', time.localtime(files[-1][0])), sum(1 for x in S.values() if x['recent'])))
w('- api-request-blob lines skipped (duplicate request bodies): %d; unparseable lines: %d' % (skipped_blob, bad_lines))
w('- unique tool_use ids: %d; unique tool_result ids: %d' % (len(seen_use), len(seen_res)))
w('')

reads = [r for r in recs if r['kind'] == 'read']
greps = [r for r in recs if r['kind'] == 'grep']
tools = [r for r in recs if r['kind'] == 'tool']
shd = [r for r in recs if r['kind'] == 'shell_direct']

w('## 1. Read calls on the planning estate (measured)')
w('- total reads: %d (main %d, subagent %d; last-30-days files %d)' % (len(reads), sum(1 for r in reads if not r['sub']), sum(1 for r in reads if r['sub']), sum(1 for r in reads if r['recent'])))
w('- result size, chars (includes the line-number prefix the Read tool adds): ' + dist([r['size'] for r in reads]))
bd = defaultdict(list)
for r in reads:
    bd[r['dir']].append(r)
table(['directory', 'reads', 'distinct files', 'partial %', 'median chars', 'p90 chars', 'max chars', 'total chars'],
      [(k, len(v), len(set(r['key'] for r in v)), '%.0f' % (100 * sum(r['partial'] for r in v) / len(v)),
        pct([r['size'] for r in v], .5), pct([r['size'] for r in v], .9), max(r['size'] for r in v), sum(r['size'] for r in v))
       for k, v in sorted(bd.items(), key=lambda kv: -len(kv[1]))])
np_ = sum(r['partial'] for r in reads)
w('- partial (offset>1 or limit given): %d (%.1f%%); whole-file request: %d (%.1f%%)' % (np_, 100 * np_ / max(1, len(reads)), len(reads) - np_, 100 * (len(reads) - np_) / max(1, len(reads))))
wl = [r for r in reads if r.get('totalLines') and r.get('numLines') is not None]
if wl:
    full = sum(1 for r in wl if r['numLines'] >= r['totalLines'])
    w('- of %d reads with line metadata: %d (%.1f%%) returned the whole file; median share of file lines returned on the rest: %.0f%%' % (
        len(wl), full, 100 * full / len(wl), 100 * pct([r['numLines'] / r['totalLines'] for r in wl if r['numLines'] < r['totalLines']] or [0], .5)))
    w('- whole-file-requested reads that came back cut by the 2000-line default: %d' % sum(1 for r in wl if not r['partial'] and r['numLines'] < r['totalLines']))
w('- size of whole-file reads: ' + dist([r['size'] for r in reads if not r['partial']]))
w('- size of partial reads: ' + dist([r['size'] for r in reads if r['partial']]))
pairs = 0; rep_pairs = 0; rep_reads = 0; wrep_pairs = 0; wpairs = 0; sess_with = 0; sess_rep = 0
for x in S.values():
    if x['reads']:
        sess_with += 1
        if any(v > 1 for v in x['reads'].values()):
            sess_rep += 1
    for k, v in x['reads'].items():
        pairs += 1
        if v > 1:
            rep_pairs += 1
            rep_reads += v - 1
    for k, v in x['whole_reads'].items():
        wpairs += 1
        if v > 1:
            wrep_pairs += 1
w('- repeat reads: %d (session,file) pairs; %d (%.1f%%) read more than once; %d reads (%.1f%% of all) are 2nd-or-later reads of the same file in the same transcript' % (pairs, rep_pairs, 100 * rep_pairs / max(1, pairs), rep_reads, 100 * rep_reads / max(1, len(reads))))
w('- same file requested WHOLE more than once in one transcript: %d of %d pairs (%.1f%%)' % (wrep_pairs, wpairs, 100 * wrep_pairs / max(1, wpairs)))
w('- transcripts with at least one estate read: %d of %d; of those, %d (%.0f%%) re-read some file' % (sess_with, len(S), sess_rep, 100 * sess_rep / max(1, sess_with)))
w('')
w('### Top 30 files by read count (measured)')
fc = defaultdict(list)
for r in reads:
    fc[r['key']].append(r)
table(['file', 'reads', 'transcripts', 'partial %', 'median chars', 'total chars'],
      [(k, len(v), len(set(r['sess'] for r in v)), '%.0f' % (100 * sum(r['partial'] for r in v) / len(v)), pct([r['size'] for r in v], .5), sum(r['size'] for r in v))
       for k, v in sorted(fc.items(), key=lambda kv: -len(kv[1]))[:30]])
w('- distinct estate files ever read: %d; top 30 files hold %.0f%% of reads; files read exactly once: %d' % (
    len(fc), 100 * sum(len(v) for k, v in sorted(fc.items(), key=lambda kv: -len(kv[1]))[:30]) / max(1, len(reads)), sum(1 for v in fc.values() if len(v) == 1)))
w('')

w('## 2. Grep calls on the estate / ledgers (measured)')
w('- total: %d (subagent %d); result size: %s' % (len(greps), sum(1 for r in greps if r['sub']), dist([r['size'] for r in greps])))
gd = defaultdict(list)
for r in greps:
    gd[r['dir']].append(r['size'])
table(['target', 'calls', 'median chars', 'p90', 'max', 'total chars'],
      [(k, len(v), pct(v, .5), pct(v, .9), max(v), sum(v)) for k, v in sorted(gd.items(), key=lambda kv: -len(kv[1]))])
gm = defaultdict(list)
for r in greps:
    gm[r['key']].append(r['size'])
table(['output_mode', 'calls', 'median chars', 'p90', 'total chars'], [(k, len(v), pct(v, .5), pct(v, .9), sum(v)) for k, v in gm.items()])

w('## 3. Ledger-tool invocations via Bash/PowerShell (measured)')
w('- shell calls invoking at least one ledger tool: %d (subagent %d); result size: %s' % (len(tools), sum(1 for r in tools if r['sub']), dist([r['size'] for r in tools])))
w('- a call chaining several tool invocations has its result size split equally between them')
td = defaultdict(list); sd = defaultdict(list)
for r in tools:
    for n, sc in r['hits']:
        td[n].append(r['size'] / len(r['hits']))
        sd[(n, sc)].append(r['size'] / len(r['hits']))
table(['tool', 'invocations', 'median chars', 'p90', 'max', 'total chars'],
      [(k, len(v), int(pct(v, .5)), int(pct(v, .9)), int(max(v)), int(sum(v))) for k, v in sorted(td.items(), key=lambda kv: -sum(kv[1]))])
w('### Subcommands ranked by total chars put into context (top 40)')
table(['tool subcommand', 'count', 'mean chars', 'median', 'p90', 'max', 'total chars'],
      [('%s %s' % k, len(v), int(sum(v) / len(v)), int(pct(v, .5)), int(pct(v, .9)), int(max(v)), int(sum(v))) for k, v in sorted(sd.items(), key=lambda kv: -sum(kv[1]))[:40]])
w('### Subcommands ranked by count (top 25)')
table(['tool subcommand', 'count', 'median chars', 'total chars'],
      [('%s %s' % k, len(v), int(pct(v, .5)), int(sum(v))) for k, v in sorted(sd.items(), key=lambda kv: -len(kv[1]))[:25]])
w('### Extra: shell commands touching ledgers/plan dirs directly, with no ledger tool (cat/python -c/grep etc.)')
w('- ' + dist([r['size'] for r in shd]))
w('')

w('## 4. Planning-estate share of all tool-result characters (measured)')
for label, flt in [('all transcripts', lambda x: True), ('main sessions', lambda x: not x['sub']), ('subagents', lambda x: x['sub']),
                   ('last-30-days files', lambda x: x['recent'])]:
    xs = [x for x in S.values() if flt(x) and x['nres'] > 0]
    tot = sum(x['total'] for x in xs); est = sum(x['estate'] for x in xs)
    shares = [x['estate'] / x['total'] for x in xs if x['total'] > 0]
    touching = [x for x in xs if x['estate'] > 0]
    w('- **%s** (n=%d with tool results): all tool results %d chars; estate %d chars; overall share %.1f%%; per-transcript share median %.1f%%, p90 %.1f%%; transcripts touching the estate %d (%.0f%%); among those, estate chars median %d, p90 %d, share median %.1f%%' % (
        label, len(xs), tot, est, 100 * est / max(1, tot), 100 * pct(shares, .5), 100 * pct(shares, .9), len(touching), 100 * len(touching) / max(1, len(xs)),
        pct([x['estate'] for x in touching], .5), pct([x['estate'] for x in touching], .9), 100 * pct([x['estate'] / x['total'] for x in touching], .5)))
w('')
ct = Counter()
for x in S.values():
    ct.update(x['cat'])
table(['source', 'total chars', 'share of estate chars'], [(k, v, '%.1f%%' % (100 * v / max(1, sum(ct.values())))) for k, v in ct.most_common()])

w('## 5. Evidence of trouble (measured)')
for kind, rs in [('read', reads), ('grep', greps), ('tool', tools), ('shell_direct', shd)]:
    c = Counter()
    for r in rs:
        c.update(r['trouble'])
    w('- %s: n=%d, is_error=%d, markers: %s' % (kind, len(rs), sum(r['err'] for r in rs), dict(c)))
big = [r for r in reads if r['err'] and ('exceeds maximum' in r['trouble'] or 'File content (' in r['trouble'] or 'too large' in r['trouble'])]
w('- Read calls on estate docs that errored for size: %d, on %d distinct files' % (len(big), len(set(r['key'] for r in big))))
bc = Counter(r['key'] for r in big)
table(['file refused for size', 'times'], bc.most_common(15))
w('- results >= 25,000 chars: reads %d, tool calls %d, greps %d' % (sum(r['size'] >= 25000 for r in reads), sum(r['size'] >= 25000 for r in tools), sum(r['size'] >= 25000 for r in greps)))
tc = Counter()
for r in tools:
    if r['trouble']:
        for h in r['hits']:
            tc['%s %s' % h] += 1
table(['tool subcommand with truncation/persisted marker', 'count'], tc.most_common(12))
w('- assistant text blocks (within 3 text blocks after an estate read) matching stale|outdated|superseded|out of date|contradict|too long|too large: %d' % stale_hits)
w('')

w('## 6. Subagents (measured)')
subs = [x for x in S.values() if x['sub'] and x['nres'] > 0]
tch = [x for x in subs if x['estate'] > 0]
w('- subagent transcripts with tool results: %d; loading any estate material: %d (%.0f%%)' % (len(subs), len(tch), 100 * len(tch) / max(1, len(subs))))
w('- estate chars per subagent, all: ' + dist([x['estate'] for x in subs]))
w('- estate chars per subagent, among those touching it: ' + dist([x['estate'] for x in tch]))
w('- all tool-result chars per subagent: ' + dist([x['total'] for x in subs]))
sc = Counter()
for x in subs:
    sc.update(x['cat'])
table(['source (subagents)', 'total chars', 'share', 'subagents using it', 'median chars when used'],
      [(k, v, '%.1f%%' % (100 * v / max(1, sum(sc.values()))), sum(1 for x in subs if x['cat'][k] > 0), pct([x['cat'][k] for x in subs if x['cat'][k] > 0], .5)) for k, v in sc.most_common()])
sdir = defaultdict(list)
for r in reads:
    if r['sub']:
        sdir[r['dir']].append(r['size'])
table(['subagent reads by dir', 'reads', 'total chars'], [(k, len(v), sum(v)) for k, v in sorted(sdir.items(), key=lambda kv: -sum(kv[1]))])
ssd = defaultdict(list)
for r in tools:
    if r['sub']:
        for n, c2 in r['hits']:
            ssd[(n, c2)].append(r['size'] / len(r['hits']))
table(['subagent tool subcommand (top 15 by total chars)', 'count', 'median', 'total chars'],
      [('%s %s' % k, len(v), int(pct(v, .5)), int(sum(v))) for k, v in sorted(ssd.items(), key=lambda kv: -sum(kv[1]))[:15]])
sf = Counter()
for r in reads:
    if r['sub']:
        sf[r['key']] += r['size']
table(['subagent top files by chars loaded', 'chars'], sf.most_common(12))

open(OUT, 'w', encoding='utf-8').write('\n'.join(W))
with open(SNIP, 'w', encoding='utf-8') as f:
    for dkey, sn in snips:
        f.write('%s :: %s\n' % (dkey, sn))
print('done', len(files), 'files', int(el), 's; reads', len(reads), 'greps', len(greps), 'tools', len(tools), 'lines', len(W))
