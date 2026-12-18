import sqlite3, sys, json, time, re, statistics as S, glob, os
sys.stdout.reconfigure(encoding='utf-8')
now = time.time()
c = sqlite3.connect('file:C:/Nascence/data/memory/nascence.db?mode=ro', uri=True)
c.row_factory = sqlite3.Row


def tsf(col='timestamp'):
    return f"(case when typeof({col})='text' then strftime('%s',{col}) else {col} end)"


r = c.execute("select typeof(timestamp) t, count(*) n from memory_fragments where origin='study' group by 1").fetchall()
print('study fragment ts types', [(x['t'], x['n']) for x in r])
tot = c.execute("select count(*) from memory_fragments where origin='study'").fetchone()[0]
print('study notes total', tot)
for days in (7, 30):
    q = f"select count(*) n, sum(replay_count>0) rp, avg(length(content)) L from memory_fragments where origin='study' and {tsf()}+0 > ?"
    x = c.execute(q, (now - days * 86400,)).fetchone()
    print(f'last {days}d notes', x['n'], 'replayed', x['rp'], 'avg chars', round(x['L'] or 0))
    y = c.execute(f"select count(*) n, sum(replay_count>0) rp from memory_fragments where origin='reading' and {tsf()}+0 > ?", (now - days * 86400,)).fetchone()
    print(f'   reading fragments', y['n'], 'replayed', y['rp'])
# chunking log
rows = [json.loads(l) for l in open('C:/Nascence/data/study_note_chunking_log.jsonl', encoding='utf-8')]
rec = [x for x in rows if x['ts'] > now - 14 * 86400]
print('chunk-log sessions 14d', len(rec), 'median chars', S.median([x['chars'] for x in rec]), 'median sittings',
      S.median([x['sittings'] or 0 for x in rec]), 'median seen_share', S.median([x['seen_share'] or 0 for x in rec]),
      'capped', sum(1 for x in rec if x['capped']), 'notes', sum(x['notes'] for x in rec), 'revised', sum(x['revised'] for x in rec))
# note files 14d: field fill rates
files = [f for f in glob.glob('C:/Nascence/data/Study/**/TAB_*.md', recursive=True) if os.path.getmtime(f) > now - 14 * 86400]
n = len(files); th = ct = q = 0; nf = []
for f in files:
    s = open(f, encoding='utf-8', errors='replace').read()
    th += '**My thoughts:**' in s; ct += '**Connects to:**' in s; q += '**Still wondering:**' in s
    nf.append(len(re.findall(r'(?m)^- ', s)))
print('note files 14d', n, 'thoughts', th, 'connects', ct, 'question', q, 'median facts', S.median(nf) if nf else None)
# how today's follow line returns used study notes: frontier findings containing 'In study,'
d = json.load(open('C:/Nascence/data/frontier.json', encoding='utf-8'))
qs = d['questions']
rf = [x for x in qs if x.get('finding') and (x.get('finding_ts') or 0) > now - 7 * 86400]
print('frontier findings 7d', len(rf), 'with a study note inside', sum('In study,' in x['finding'] for x in rf),
      'with raw reading inside', sum('In reading,' in x['finding'] for x in rf))
