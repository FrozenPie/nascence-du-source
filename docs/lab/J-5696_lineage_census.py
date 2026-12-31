# J-5696: read-only census of source links on live memory products (shm_spine 5.1). Opens the DB mode=ro; writes nothing.
import sqlite3,json,collections,re,datetime as dt
c=sqlite3.connect('file:C:/Nascence/data/memory/nascence.db?mode=ro',uri=True)
c.execute('pragma query_only=1'); c.execute('BEGIN')
ids=set(); h=collections.Counter()
rows=c.execute('select fragment_id,origin,derived_from,source_id,source_type,encounter_id,timestamp,content_hash,chapter_id from memory_fragments').fetchall()
ids={r[0] for r in rows}
links={r[0] for r in c.execute('select child_id from memory_links')}|set()
lp={r[0] for r in c.execute('select parent_id from memory_links')}
lt=c.execute('select link_type,count(*),sum(parent_id in (select fragment_id from memory_fragments)),sum(child_id in (select fragment_id from memory_fragments)) from memory_links group by 1').fetchall()
et=c.execute('select edge_type,src_kind,dst_kind,count(*) from memory_edges group by 1,2,3 order by 4 desc').fetchall()
print('rows',len(rows)); print('links',lt); print('edges',et)
efrag=collections.defaultdict(set)
for sk,si,dk,di,t in c.execute('select src_kind,src_id,dst_kind,dst_id,edge_type from memory_edges'):
    if sk=='fragment': efrag[si].add(t)
    if dk=='fragment': efrag[di].add(t)
distl=c.execute("select parent_id,child_id from memory_links where link_type='distilled_from' limit 3").fetchall()
print('distilled sample',distl)
distset={x for r in c.execute("select parent_id,child_id from memory_links where link_type='distilled_from'") for x in r}
def shape(s):
    try: v=json.loads(s or '[]')
    except Exception: return 'bad',[]
    if not v: return 'empty',[]
    if not isinstance(v,list): return 'nonlist',[]
    if all(isinstance(x,str) for x in v): return 'ids',v
    if all(isinstance(x,dict) and 'target_ids' in x for x in v): return 'typed',[i for x in v for i in x['target_ids']]
    if all(isinstance(x,dict) for x in v): return 'meta',[]
    return 'mixed',[]
S=collections.Counter(); idk=collections.Counter(); O=collections.defaultdict(collections.Counter)
newest=max(r[6] for r in rows)
print('ts sample',newest)
def week(ts):
    try: t=float(ts)
    except Exception: t=dt.datetime.fromisoformat(str(ts)).timestamp()
    return t
tn=week(newest)
h=collections.Counter(r[7] for r in rows if r[7])
for fid,o,d,si,st,enc,ts,ch,chap in rows:
    k,v=shape(d); S[k]+=1
    for i in v: idk['frag' if i in ids else 'other:'+re.sub(r'[0-9a-f]{4,}|\d+','#',i)[:24]]+=1
    srcl = bool(si)
    fl = any(i in ids for i in v)
    any_ = k in('ids','typed') or srcl or fid in distset or bool(efrag.get(fid))
    recent = week(ts)>tn-7*86400
    for key in (o,'ALL'):
        x=O[key]; x['n']+=1; x['df']+=k in('ids','typed'); x['dffrag']+=fl; x['src']+=srcl; x['edge']+=bool(efrag.get(fid)); x['any']+=any_; x['enc']+=bool(enc); x['n7']+=recent; x['made7']+=recent and (k in('ids','typed') or fid in distset)
        x['src_or_made']+= k in('ids','typed') or srcl or fid in distset
print('shapes',S); print('df target kinds',idk.most_common(8))
print('dup hash groups',sum(1 for v in h.values() if v>1),'extra rows',sum(v-1 for v in h.values() if v>1),'hashed',sum(h.values()))
cols=['n','df','dffrag','src','src_or_made','edge','any','enc','n7','made7']
print('origin',*cols)
for o,x in sorted(O.items(),key=lambda a:-a[1]['n'])[:30]: print(o,*[x[k] for k in cols])
print('origins',len(O)-1)
print('source_type',collections.Counter((r[4], bool(r[3])) for r in rows).most_common(15))
print('---2')
print([r[0] for r in c.execute("select name from sqlite_master where type='table'")])
par={r[0] for r in c.execute("select parent_id from memory_links where link_type='distilled_from'")}
chi={r[0] for r in c.execute("select child_id from memory_links where link_type='distilled_from'")}
om={r[0]:r[1] for r in rows}
print('distil parent origins',collections.Counter(om.get(i) for i in par).most_common(6))
print('distil child origins',collections.Counter(om.get(i) for i in chi).most_common(6))
made=collections.Counter(); w7=collections.Counter()
typed={d for (d,) in c.execute("select dst_id from memory_edges where edge_type='transformed_into' and dst_kind='fragment'")}
src_e={s for (s,) in c.execute("select src_id from memory_edges where edge_type='transformed_into'")}
print('transformed dst origins',collections.Counter(om.get(i) for i in typed).most_common(5))
print('transformed src origins',collections.Counter(om.get(i) for i in src_e).most_common(5))
for fid,o,d,si,st,enc,ts,ch,chap in rows:
    k,v=shape(d)
    has = k in('ids','typed') or bool(si) or fid in par
    for key in (o,'ALL'):
        made[key]+=has
        if week(ts)>tn-7*86400: w7[key]+=has
print('own-source-link by origin (all, last7)',[(o,made[o],w7[o]) for o in ['ALL','inner_thought','reading','subconscious_synthesis','action','active_imagination','study','lived','dream','gist','research','consolidation','night_thought','journal','understanding','standing_insight','essay','composition','chapter','peer','letter','resolution']])
unres=collections.defaultdict(list)
for fid,o,d,*_ in rows:
    k,v=shape(d)
    if k=='ids': unres[o]+=[i for i in v if i not in ids]
print({o:len(v) for o,v in unres.items() if v})
print('---3')
for t in ['shadow_events','resolution_events','fragment_context','light_events','activity_events','recovered_fragments','memory_edge_flags']:
    cols_=[r[1] for r in c.execute(f'pragma table_info({t})')]
    print(t,c.execute(f'select count(*) from {t}').fetchone()[0],cols_)
sh={str(r[0]) for r in c.execute('select event_id from shadow_events')}
rec={str(r[0]) for r in c.execute('select * from recovered_fragments')}
for o,v in [(o,v) for o,v in unres.items() if v]:
    print(o,'unresolved',len(v),'in shadow_events',sum(i in sh for i in v),'in recovered',sum(i in rec for i in v))
dst=[d for (d,) in c.execute("select dst_id from memory_edges where edge_type='transformed_into' and dst_kind='fragment'")]
print('transformed dst total',len(dst),'missing',sum(d not in ids for d in dst))
fc={r[0] for r in c.execute('select fragment_id from fragment_context')}
print('fragment_context covers',len(fc&ids))
print('---4')
fl={r[0] for r in c.execute('select edge_id from memory_edge_flags')}
q=c.execute("select edge_id,dst_id from memory_edges where edge_type='transformed_into' and dst_kind='fragment'").fetchall()
print('missing dst flagged',sum(d not in ids and e in fl for e,d in q),'missing unflagged',sum(d not in ids and e not in fl for e,d in q))
print('meta origins',collections.Counter(r[1] for r in rows if shape(r[2])[0]=='meta').most_common(5))
a=[(r[2]) for r in rows if r[1]=='action' and shape(r[2])[0]=='ids']
print('action sample',a[-2:])
print('---5')
miss=[d for e,d in q if d not in ids]
print(collections.Counter(d.split(':')[0] if ':' in d else ('num' if d.isdigit() else 'uuid-like') for d in miss))
print(collections.Counter((len(d)) for d in unres.get('resolution',[])), unres.get('resolution',[])[:3])
print('dream part_of', sum('part_of' in efrag.get(r[0],()) for r in rows if r[1]=='dream' and week(r[6])>tn-7*86400))
mid=c.execute("select count(*),sum(own_moment_mid is not null and own_moment_mid!='') from fragment_context").fetchone(); print('mid',mid)
