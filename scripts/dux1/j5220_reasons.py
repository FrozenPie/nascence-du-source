"""J-5220 Part C: reason split of the unrelated 23.11% (read-only, from coverage.json + DB)."""
import sqlite3, sys, json, collections, datetime
sys.stdout.reconfigure(encoding='utf-8')
exec(open('scripts/dux1/j5220_inventory.py', encoding='utf-8').read().split("json.dump(R, open(OUT + 'coverage.json'")[0].replace("print(", "(lambda *a, **k: None)("))
HOOK = datetime.datetime(2026, 8, 15, tzinfo=datetime.timezone.utc).timestamp()
NO_TYPE = {'sound','smell','night_thought','activity','light','session_summary','system_note','consolidation'}
ORD = {'inner_thought','reading'}
cat = collections.Counter(); byorg = collections.defaultdict(collections.Counter)
for f in unrel:
    o, ts = frag[f][0], frag[f][1]
    if f in dict_only: r = 'unresolved_identity_key_not_an_id (aggregate dict, e.g. action_type+target)'
    elif o in NO_TYPE: r = 'genuinely_no_relation_type_defined (inferred, completeness report s3)'
    elif ts < HOOK: r = 'writer_postdates (created before 2026-08-15 hook date, inferred)'
    elif o in ORD: r = 'no_writer_for_ordinary_thought_or_reading (inferred from code survey J-5195)'
    else: r = 'other_origin_writer_exists_or_unknown_did_not_fire (cannot distinguish)'
    cat[r] += 1; byorg[r][o] += 1
tot = len(unrel)
out = {'unrelated': tot, 'reasons': {k: {'n': v, 'share_of_unrelated': round(100*v/tot,2), 'share_of_all': round(100*v/N,2), 'top_origins': byorg[k].most_common(6)} for k, v in cat.most_common()}}
# among writer_postdates: how many are cold
json.dump(out, open(OUT + 'coverage_reasons.json', 'w'), indent=1)
for k, v in out['reasons'].items(): print(v['n'], v['share_of_unrelated'], v['share_of_all'], k, v['top_origins'][:4])
# split by month of unrelated inner_thought/reading to see if date-driven
mon = collections.Counter(); monall = collections.Counter()
for f, v in frag.items():
    if v[0] in ORD:
        m = datetime.datetime.fromtimestamp(v[1], datetime.timezone.utc).strftime('%Y-%m'); monall[m] += 1
        if f in unrel: mon[m] += 1
print('ordinary thought/reading unrelated share by month:', {m: (mon[m], monall[m], round(100*mon[m]/monall[m])) for m in sorted(monall)})
