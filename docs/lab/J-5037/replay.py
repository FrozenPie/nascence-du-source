"""J-5037 offline replay of real Lane 2 payloads against the :11444 Witness seat (Du down).
Imports core BEFORE lab_env (sys.path hijack rule); only reads _SYSTEM/constants from core.lane2, never ticks.
Request body is byte-for-byte core.lane2._ask's body. Usage: python replay.py RUN_ID [seed]"""
import sys, os, json, time, random, urllib.request, urllib.error, hashlib
sys.path.insert(0, 'C:/Nascence')
import core
assert os.path.normcase(core.__file__).replace(chr(92),'/').startswith('c:/nascence/core'), core.__file__
from core import lane2
sys.path.insert(0, 'C:/Users/USER/.claude/skills/job-queue')
from lab_env import isolate
HERE = os.path.dirname(os.path.abspath(__file__)).replace(chr(92),'/')
DB = 'C:/Nascence/data/memory/nascence.db'
def dbsig():
    try:
        s = os.stat(DB); return [s.st_size, s.st_mtime]
    except Exception as e: return [str(e)]
def status():
    try:
        with urllib.request.urlopen(lane2.BASE_URL + '/api/status', timeout=5) as r: return json.loads(r.read())
    except Exception as e: return {'err': repr(e)}
def ask(payload):
    body = {"model": lane2.MODEL, "stream": False, "format": "json", "keep_alive": lane2.KEEP_ALIVE,
            "messages": [{"role":"system","content":lane2._SYSTEM},{"role":"user","content":payload}],
            "options": {"temperature":0.2,"num_predict":lane2.MAX_TOKENS,"num_ctx":lane2.NUM_CTX}}
    req = urllib.request.Request(lane2.BASE_URL + '/api/chat', data=json.dumps(body).encode(), headers={'Content-Type':'application/json'})
    t0 = time.perf_counter()
    try:
        with urllib.request.urlopen(req, timeout=lane2.TIMEOUT_S) as r: d = json.loads(r.read())
    except Exception as e:
        return {'cause': 'timeout' if 'timed out' in repr(e) else 'http', 'gen_s': round(time.perf_counter()-t0,3), 'err': repr(e)[:120]}
    gen = round(time.perf_counter()-t0,3)
    content = (d.get('message') or {}).get('content') or ''
    parsed = lane2.parse_json_loose(content)
    cause = 'parse' if parsed is None else ('empty' if not parsed else None)
    return {'cause': cause, 'gen_s': gen, 'eval_count': d.get('eval_count'), 'prompt_eval_count': d.get('prompt_eval_count'),
            'reply_head': content[:120], 'n_keys': len(parsed) if isinstance(parsed, dict) else None}
if __name__ == '__main__':
    _iso = isolate(db='empty'); _iso.__enter__()
    run = sys.argv[1]; seed = int(sys.argv[2]) if len(sys.argv) > 2 else hash(run) & 0xffff
    sample = json.load(open(HERE + '/sample.json'))
    random.Random(seed).shuffle(sample)
    out = open(f'{HERE}/run_{run}.jsonl', 'a', encoding='utf-8')
    db0 = dbsig(); st0 = status()
    out.write(json.dumps({'meta': 'start', 'run': run, 'wall': time.strftime('%Y-%m-%d %H:%M:%S'), 'seed': seed, 'status': st0, 'db': db0, 'sys_sha': hashlib.sha1(lane2._SYSTEM.encode()).hexdigest()[:10]}) + '\n'); out.flush()
    for i, s in enumerate(sample):
        r = ask(s['payload']); r.update({'i': i, 'id': s['id'], 'stratum': s['stratum'], 'place': s['place'], 'wall': time.strftime('%H:%M:%S')})
        out.write(json.dumps(r) + '\n'); out.flush()
    out.write(json.dumps({'meta': 'end', 'run': run, 'wall': time.strftime('%Y-%m-%d %H:%M:%S'), 'status': status(), 'db': dbsig(), 'db_unchanged': dbsig() == db0}) + '\n')

    _iso.__exit__(None, None, None)
