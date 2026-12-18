import hashlib, json, os, sys, glob, time
sys.stdout.reconfigure(encoding='utf-8')
tag = sys.argv[1]
files = ['data/memory/nascence.db','data/memory/nascence.db-wal','data/memory/nascence.db-shm','data/world_substrate.json','data/dream_log.jsonl','data/co_recall_ledger.jsonl','data/moments.jsonl'] + sorted(glob.glob('data/cat_*.jsonl'))
out = {}
for f in files:
    if not os.path.exists(f):
        out[f] = None; continue
    h = hashlib.sha256()
    with open(f,'rb') as fh:
        while True:
            b = fh.read(1<<24)
            if not b: break
            h.update(b)
    st = os.stat(f)
    out[f] = {'size': st.st_size, 'mtime_ns': st.st_mtime_ns, 'sha256': h.hexdigest()}
json.dump(out, open(f'docs/lab/J-5220_data/guard_{tag}.json','w'), indent=1)
print(tag, len(out), 'files hashed')
