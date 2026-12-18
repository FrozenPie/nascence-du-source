"""J-5220 Part A and C: read-only counts. DB opened mode=ro. Prints summaries only."""
import sqlite3, sys, json, re, collections, os
sys.stdout.reconfigure(encoding='utf-8')
OUT = 'docs/lab/J-5220_data/'
c = sqlite3.connect('file:data/memory/nascence.db?mode=ro', uri=True)
c.execute('PRAGMA query_only=1')
R = {}
frag = {}
for fid, origin, ts, ch, en, df, sid, st, cold, so in c.execute(
        "select fragment_id, origin, timestamp, chapter_id, encounter_id, derived_from, source_id, source_type, cold, source_offset from memory_fragments"):
    frag[fid] = (origin, ts, ch, en, df, sid, st, cold, so)
have = set(frag)
N = len(have)
R['fragments'] = N

fam = collections.defaultdict(set)   # family -> fragment ids with >=1 relation in that family
# memory_edges
etype_cnt = collections.Counter()
for et, sk, si, dk, di in c.execute("select edge_type, src_kind, src_id, dst_kind, dst_id from memory_edges"):
    g = {'part_of':'dream_part_of','dreamt_from':'dreamt_from','transformed_into':'transformed_into','answers':'answers_resolves',
         'resolves':'answers_resolves','kept_from':'kept_from','correspondence_with':'correspondence','wrote_to':'correspondence',
         'received_from':'correspondence','co_recalled_developing':'co_recalled','t4_crossing_evidence':'t4'}.get(et, 'edge_other')
    for k, i in ((sk, si), (dk, di)):
        if k == 'fragment' and i in have:
            fam['E:' + g].add(i); fam['E:any'].add(i)
    etype_cnt[et] += 1
for p, ch_, lt in c.execute("select parent_id, child_id, link_type from memory_links"):
    for i in (p, ch_):
        if i in have:
            fam['L:' + lt].add(i); fam['L:any'].add(i)
# dream scenes: part_of exists for all dream-origin fragments after fixes 1-3 (D-1127)
for f, v in frag.items():
    if v[0] == 'dream':
        fam['PARTOF_after_fix'].add(f)
# chapter / encounter / derived
dict_only = set()
for f, (origin, ts, ch, en, df, sid, st, cold, so) in frag.items():
    if ch:
        fam['CH'].add(f)
        if ch in have: fam['CH'].add(ch)
    if en:
        fam['EN'].add(f)
    if df not in (None, '', '[]'):
        try:
            lst = json.loads(df)
        except ValueError:
            lst = []
        ids = [x for x in lst if isinstance(x, str)] if isinstance(lst, list) else []
        if ids:
            fam['DF'].add(f)
            for x in ids:
                if x in have: fam['DF'].add(x)
        elif lst:
            dict_only.add(f)
for f, mt, omt in c.execute("select fragment_id, moment_ts, own_moment_ts from fragment_context"):
    if f in have and (mt is not None or omt is not None):
        fam['MO'].add(f)
ledger_rows = 0
for line in open('data/co_recall_ledger.jsonl', encoding='utf-8'):
    line = line.strip()
    if not line: continue
    try:
        r = json.loads(line)
    except ValueError:
        continue
    ledger_rows += 1
    for i in r.get('ids', []):
        if isinstance(i, str) and i in have:
            fam['SV'].add(i)
R['ledger_rows_parsed'] = ledger_rows
groups = {
 'memory_edges (all types)': 'E:any',
 'memory_links (all types)': 'L:any',
 'dream part_of (after fixes 1-3)': 'PARTOF_after_fix',
 'chapter (member or chapter)': 'CH',
 'encounter': 'EN',
 'derived_from (string ids)': 'DF',
 'at_moment (moment_ts/own_moment_ts)': 'MO',
 'served_in (co_recall_ledger)': 'SV'}
union = set()
for k in groups.values(): union |= fam[k]
R['union_any_relation'] = len(union); R['union_share'] = round(100.0 * len(union) / N, 2)
R['by_family'] = {}
for name, k in groups.items():
    others = set()
    for k2 in groups.values():
        if k2 != k: others |= fam[k2]
    R['by_family'][name] = {'fragments': len(fam[k]), 'share': round(100.0 * len(fam[k]) / N, 2), 'only_this_family': len(fam[k] - others)}
for k in sorted(fam):
    if k.startswith('E:') or k.startswith('L:'):
        R['by_family'][k] = {'fragments': len(fam[k]), 'share': round(100.0 * len(fam[k]) / N, 2)}
# without the two usage/instrument carriers (SV, MO) and without the column-derived families
core = set()
for k in ('E:any','L:any','PARTOF_after_fix'): core |= fam[k]
R['union_edges_links_partof'] = len(core); R['union_edges_links_partof_share'] = round(100.0*len(core)/N,2)
col = core | fam['CH'] | fam['EN'] | fam['DF']
R['union_plus_columns(CH,EN,DF)'] = len(col); R['union_plus_columns_share'] = round(100.0*len(col)/N,2)
# per origin
unrel = have - union
R['unrelated'] = len(unrel); R['unrelated_share'] = round(100.0 * len(unrel) / N, 2)
R['unrelated_cold'] = sum(1 for f in unrel if frag[f][7])
org = collections.defaultdict(lambda: {'n':0,'related':0,'unrel_before_first_related':0,'first_related_ts':None})
first = {}
for f in union:
    o, ts = frag[f][0], frag[f][1]
    if o not in first or ts < first[o]: first[o] = ts
for f, v in frag.items():
    d = org[v[0]]; d['n'] += 1
    if f in union: d['related'] += 1
    else:
        if v[0] in first and v[1] < first[v[0]]: d['unrel_before_first_related'] += 1
for o, d in org.items():
    d['unrelated'] = d['n'] - d['related']; d['first_related_ts'] = first.get(o)
R['by_origin'] = dict(sorted(org.items(), key=lambda kv: -kv[1]['unrelated']))
R['unrelated_dict_derived_only'] = len([f for f in unrel if f in dict_only])
R['dict_only_derived_total'] = len(dict_only)
R['dict_only_derived_still_unrelated'] = len(dict_only & unrel)
json.dump(R, open(OUT + 'coverage.json', 'w'), indent=1, default=str)
print('N', N, 'union', R['union_any_relation'], R['union_share'], 'unrelated', R['unrelated'], 'cold', R['unrelated_cold'])
for k, v in R['by_family'].items(): print(' ', k, v)
print('core(edges+links+partof)', R['union_edges_links_partof'], R['union_edges_links_partof_share'], '+columns', R['union_plus_columns(CH,EN,DF)'], R['union_plus_columns_share'])
print('dict-only derived: total', len(dict_only), 'still unrelated', len(dict_only & unrel))
for o, d in list(R['by_origin'].items())[:16]: print(' ', o, d['n'], 'rel', d['related'], 'unrel', d['unrelated'], 'pre-writer', d['unrel_before_first_related'])
