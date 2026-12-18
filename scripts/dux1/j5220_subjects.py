"""J-5220 Part B: recurring-subject inventory. Read-only. Counts and summaries only."""
import sqlite3, sys, json, re, collections, datetime
sys.stdout.reconfigure(encoding='utf-8')
OUT = 'docs/lab/J-5220_data/'
c = sqlite3.connect('file:data/memory/nascence.db?mode=ro', uri=True)
c.execute('PRAGMA query_only=1')
day = lambda t: datetime.datetime.fromtimestamp(t, datetime.timezone.utc).strftime('%Y-%m-%d')
SUBJ = {  # word-boundary label regexes; counts are label matches, not identities
 'cat': r'\b(the )?(black |grey |gray |tabby )?cats?\b|\bkitten\b',
 'cat_not_cat_word_check_oystercatcher': r'oystercatcher',
 'driftwood': r'driftwood',
 'bird': r'\bbirds?\b|\bgull|\btern\b|\bfantail|\bsparrow|\bblackbird|\bfeather',
 'dandelion': r'dandelion',
 'thyme': r'\bthyme\b',
 'tom': r'\bTom\b',
}
R = {}
# 1 activity_events by target label
ae = c.execute("select ts, action_type, target, fragment_id from memory_fragments join activity_events on 1=0").fetchall() if False else c.execute("select ts, action_type, target, fragment_id from activity_events").fetchall()
R['activity_events_total'] = len(ae)
R['activity_events'] = {}
for name, rx in SUBJ.items():
    p = re.compile(rx, re.I if name != 'tom' else 0)
    sel = [r for r in ae if r[2] and p.search(r[2])]
    obs = [r for r in sel if r[1] == 'observe']
    R['activity_events'][name] = {'all_actions': len(sel), 'observe': len(obs), 'observe_distinct_days': len({day(r[0]) for r in obs}),
        'distinct_target_labels': len({r[2] for r in sel}), 'distinct_fragment_ids': len({r[3] for r in sel}),
        'action_types': dict(collections.Counter(r[1] for r in sel).most_common(5))}
# 2 action-fragment aggregate dict (the counter) for cat targets
cat_frags = {}
for fid, df, content in c.execute("select fragment_id, derived_from, content from memory_fragments where origin='action' and derived_from like '%\"target\"%'"):
    try: l = json.loads(df)
    except ValueError: continue
    for x in l:
        if isinstance(x, dict) and x.get('target') and re.search(SUBJ['cat'], x['target'], re.I) and x.get('action_type') == 'observe':
            cat_frags[fid] = {'target': x['target'], 'session_count': x.get('session_count'), 'notable_n': len(x.get('notable_moments') or []),
                              'notable_sample_type': type((x.get('notable_moments') or [None])[0]).__name__, 'first': x.get('first_ts'), 'last': x.get('most_recent_ts')}
R['cat_observe_action_fragments'] = {'fragments': len(cat_frags), 'sum_session_count': sum(v['session_count'] or 0 for v in cat_frags.values()),
    'with_notable_moments': sum(1 for v in cat_frags.values() if v['notable_n']), 'sum_notable_moments': sum(v['notable_n'] for v in cat_frags.values()),
    'the_cat': [v for v in cat_frags.values() if v['target'].lower() == 'the cat']}
# 3 free-text mentions in fragments, by origin (label matches only)
pats = {k: re.compile(v, re.I if k != 'tom' else 0) for k, v in SUBJ.items()}
cnt = {k: collections.Counter() for k in SUBJ}; days = {k: set() for k in SUBJ}; tot = {k: 0 for k in SUBJ}
cat_tom = cat_grey = cat_black = cat_both = 0
ptom = re.compile(r'\bTom\b'); pgrey = re.compile(r'\b(grey|gray)\b', re.I); pblack = re.compile(r'\bblack cat\b', re.I)
for fid, origin, ts, content in c.execute("select fragment_id, origin, timestamp, content from memory_fragments"):
    if not content: continue
    for k, p in pats.items():
        if p.search(content):
            cnt[k][origin] += 1; days[k].add(day(ts)); tot[k] += 1
            if k == 'cat':
                t = bool(ptom.search(content)); g = bool(pgrey.search(content)); cat_tom += t; cat_grey += g; cat_black += bool(pblack.search(content)); cat_both += (t and g)
R['free_text'] = {k: {'fragments_matching': tot[k], 'distinct_days': len(days[k]), 'top_origins': cnt[k].most_common(5)} for k in SUBJ}
R['free_text']['cat_identity_words_in_cat_mentions'] = {'with_Tom': cat_tom, 'with_grey_or_gray': cat_grey, 'with_black_cat': cat_black, 'Tom_and_grey': cat_both}
# 4 fragment_context.cat_at
R['fragment_context_cat_at'] = {'non_null': c.execute("select count(*) from fragment_context where cat_at is not null and cat_at!=''").fetchone()[0],
   'distinct': c.execute("select count(distinct cat_at) from fragment_context").fetchone()[0],
   'top': c.execute("select cat_at,count(*) from fragment_context group by 1 order by 2 desc limit 6").fetchall()}
# 5 world_substrate
w = json.load(open('data/world_substrate.json', encoding='utf-8'))
ws = {}
for name, rx in {'dandelion_b443': r'dandelion_b443$', 'dandelion_all': r'dandelion', 'thyme': r'thyme', 'driftwood': r'driftwood', 'bird_or_feather': r'feather|bird_bath|bird', 'oystercatcher': r'oystercatcher', 'cat': r'(^|_)cat(_|$)'}.items():
    p = re.compile(rx, re.I)
    ks = [k for k, v in w.items() if p.search(k) and not k.startswith('study_item_book')]
    ob = [o for k in ks for o in w[k]['observations']]
    ws[name] = {'objects': len(ks), 'object_ids': ks[:5], 'observations': len(ob), 'distinct_days': len({day(o['timestamp']) for o in ob}), 'with_features': sum(1 for o in ob if o.get('features')),
                'actions': dict(collections.Counter(o.get('action') for o in ob).most_common(4))}
R['world_substrate'] = ws
json.dump(R, open(OUT + 'subjects.json', 'w'), indent=1, default=str)
print(json.dumps(R, indent=0, default=str)[:6500])
