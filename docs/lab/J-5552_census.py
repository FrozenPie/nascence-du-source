"""J-5552: read-only edge coverage by relation family over memory_edges + memory_links, by origin, month, and recall-served."""
import sqlite3, json, collections as C, time
db = sqlite3.connect('file:data/memory/nascence.db?mode=ro', uri=True); db.execute('begin')  # one snapshot
FAM = {'distilled_from':'lineage','transformed_into':'lineage','dreamt_from':'lineage','part_of':'lineage','kept_from':'lineage',
 'correspondence_with':'exchange','wrote_to':'exchange','received_from':'exchange','resolves':'closure','answers':'closure',
 'relates_to':'likeness','duplicate_of':'likeness','co_recalled_developing':'co-use','t4_crossing_evidence':'coincidence'}
frag = {i:(o, time.strftime('%Y-%m', time.gmtime(t))) for i,o,t in db.execute('select fragment_id,origin,timestamp from memory_fragments')}
flagged = {r[0] for r in db.execute('select edge_id from memory_edge_flags')}
cov = C.defaultdict(set); types = C.Counter(); hubs = C.defaultdict(set); walk_me=set(); walk_ml=set()
PROJ = {'answers':'src','kept_from':'dst','correspondence_with':'src','wrote_to':'src','received_from':'src','dreamt_from':'dst','part_of':'src'}
for eid,sk,s,dk,d,t in db.execute('select edge_id,src_kind,src_id,dst_kind,dst_id,edge_type from memory_edges'):
    types['edges',t]+=1; f=FAM.get(t,'unmapped:'+t)
    for k,i in ((sk,s),(dk,d)):
        if k=='fragment' and i in frag:
            cov['edges',f].add(i); cov['edges','any'].add(i)
            if eid not in flagged: cov['edges','any_unflagged'].add(i)
    if t in ('transformed_into','co_recalled_developing','contradicts') and sk==dk=='fragment' and eid not in flagged and s!=d:
        if s in frag and d in frag: walk_me.update((s,d))
    if t in PROJ:
        fi,fk,h = (s,sk,d) if PROJ[t]=='src' else (d,dk,s)
        if fk=='fragment' and fi in frag: hubs[t,h].add(fi)
for v in hubs.values():
    if len(v)>1: walk_me |= v
for p,c,t in db.execute('select parent_id,child_id,link_type from memory_links'):
    types['links',t]+=1; f=FAM.get(t,'unmapped:'+t)
    for i in (p,c):
        if i in frag: cov['links',f].add(i); cov['links','any'].add(i)
    if p!=c and p in frag and c in frag: walk_ml.update((p,c))
E,L = cov['edges','any'], cov['links','any']
SETS = {'edges':E,'links':L,'either':E|L,'walk_edges_relational':walk_me,'walk_links':walk_ml}
fams = sorted({f for _,f in cov if not f.startswith('any')})
for f in fams: SETS['fam_'+f] = cov['edges',f]|cov['links',f]
def row(ids): 
    n=len(ids); return {'n':n, **{k:round(100*sum(i in s for i in ids)/n,1) for k,s in SETS.items()}} if n else {'n':0}
out = {'n_fragments':len(frag),'rows_by_type':{f'{a}:{b}':n for (a,b),n in types.items()},'all':row(list(frag))}
for name,ix in (('by_origin',0),('by_month',1)):
    g=C.defaultdict(list)
    for i,v in frag.items(): g[v[ix]].append(i)
    out[name]={k:row(v) for k,v in sorted(g.items(), key=lambda kv:-len(kv[1]) if ix==0 else 0)}
for log in ('recall_served_log','recall_prompt_frags'):
    occ=[]; ts=[]; src=C.defaultdict(list)
    for line in open(f'data/{log}.jsonl',encoding='utf-8'):
        try: r=json.loads(line)
        except ValueError: continue
        ts.append(r['ts'])
        for x in r.get('fragments',[]):
            if x['fragment_id'] in frag: occ.append(x['fragment_id']); src[x.get('src','all')].append(x['fragment_id'])
            else: src['missing'].append(None)
    g=C.defaultdict(list)
    for i in occ: g[frag[i][0]].append(i)
    out[log]={'rows':len(ts),'from':time.strftime('%F',time.gmtime(min(ts))),'to':time.strftime('%F',time.gmtime(max(ts))),
      'occurrences':row(occ),'unique':row(list(set(occ))),'missing':len(src.pop('missing',[])),
      'by_src':{k:row(v) for k,v in src.items()},'by_origin':{k:row(v) for k,v in sorted(g.items(),key=lambda kv:-len(kv[1]))[:10]}}
json.dump(out, open('docs/lab/J-5552_census.json','w'), indent=1)
def p(k,r): print(k, r['n'], ' '.join(f"{r.get(c,0)}" for c in SETS))
print('cols', list(SETS)); print(out['rows_by_type']); p('ALL',out['all'])
for k,r in list(out['by_origin'].items())[:12]: p(k,r)
for k,r in out['by_month'].items(): p(k,r)
for log in ('recall_served_log','recall_prompt_frags'):
    o=out[log]; print(log,o['rows'],o['from'],o['to'],'missing',o['missing']); p('occ',o['occurrences']); p('uniq',o['unique'])
    for k,r in o['by_src'].items(): p('src:'+k,r)
    for k,r in list(o['by_origin'].items())[:8]: p(' o:'+k,r)
