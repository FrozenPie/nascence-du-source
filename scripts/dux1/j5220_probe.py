import sqlite3, sys, json
sys.stdout.reconfigure(encoding='utf-8')
c = sqlite3.connect('file:data/memory/nascence.db?mode=ro', uri=True)
c.execute('PRAGMA query_only=1')
print('edges by type/src_kind/dst_kind/provenance(prefix):')
for r in c.execute("select edge_type, src_kind, dst_kind, substr(provenance,1,28), count(*) from memory_edges group by 1,2,3,4 order by 5 desc limit 45"): print(r)
print('links', c.execute('select link_type,count(*) from memory_links group by 1').fetchall())
print('origin', c.execute('select origin,count(*) from memory_fragments group by 1 order by 2 desc').fetchall())
print('cold', c.execute('select cold,count(*) from memory_fragments group by 1').fetchall())
