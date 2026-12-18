"""J-6127 part 1: replay real hinted Lane 2 payloads with and without the hint line. core/lane2.py untouched.

  python hint_replay.py build              no model call: writes payloads.jsonl from data/lane2_shadow.jsonl
  python hint_replay.py run URL [ROUNDS] [LIMIT]   needs a model (lab lease): first-call cause per arm, ollama /api/chat
                                    resumable (skips pairs already in runs.jsonl); LIMIT = pilot on N payloads
  python hint_replay.py summary     no model call: tally and paired difference
Runs go to docs/lab/J-6127_data/runs.jsonl. Rows whose logged percept_lines hit the 600-char log cap are left out.

Groups: H = real hinted tick rows (retried true/false sampled apart); C = unhinted never-retried tick rows, given
a hint line for the first sound they carry. Arms: without / with. Source is tick rows only (they keep the whole
percept text); hinted no-output rows mostly keep a truncated head, so both-calls-failed asks are under-sampled.
The wonder avoid line is not replayed."""
import hashlib, json, os, random, sys, time, urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2]))
import core
from core import lane2

assert Path(core.__file__).resolve().parents[1] == HERE.parents[2]
LOG = Path('C:/Nascence/data/lane2_shadow.jsonl')
OUT = HERE / 'payloads.jsonl'
RUNS = HERE.parent / 'J-6127_data' / 'runs.jsonl'
LOG_CAP = 600        # tick rows log percept_lines(...)[:600]; a row at the cap is not the payload that was sent
PER_CELL = 40


def build():
    cells = {('H', True): [], ('H', False): [], ('C', False): []}
    with LOG.open(encoding='utf-8') as fh:
        for line in fh:
            r = json.loads(line)
            if r.get('kind') != 'tick' or not r.get('percept_lines') or r.get('model') != lane2.MODEL:
                continue
            retried, hint = r.get('retried'), r.get('hint')
            if retried is None or len(r['percept_lines']) >= LOG_CAP:
                continue
            if hint:
                cells[('H', bool(retried))].append((r['ts'], r['percept_lines'], hint['topic']))
            elif not retried:
                sounds = [l for l in r['percept_lines'].split('\n') if l.startswith('- sounds: ')]
                if sounds:
                    topic = sounds[0].split(': ', 1)[1].split(', ')[0]
                    cells[('C', False)].append((r['ts'], r['percept_lines'], topic))
    rng = random.Random(6127)
    with OUT.open('w', encoding='utf-8', newline='\n') as out:
        for (grp, retried), rows in cells.items():
            for ts, text, topic in rng.sample(rows, min(PER_CELL, len(rows))):
                out.write(json.dumps({'ts': ts, 'grp': grp, 'live_retried': retried, 'topic': topic,
                                      'percept_lines': text}, ensure_ascii=False) + '\n')
            print(grp, retried, 'available', len(rows), 'sampled', min(PER_CELL, len(rows)))


def ask(url, payload):
    body = {'model': lane2.MODEL, 'stream': False, 'format': 'json', 'keep_alive': lane2.KEEP_ALIVE,
            'messages': [{'role': 'system', 'content': lane2._SYSTEM}, {'role': 'user', 'content': payload}],
            'options': {'temperature': 0.2, 'num_predict': lane2.MAX_TOKENS, 'num_ctx': lane2.NUM_CTX}}
    req = urllib.request.Request(url.rstrip('/') + '/api/chat', data=json.dumps(body).encode(),
                                 headers={'Content-Type': 'application/json'})
    t0 = time.perf_counter()
    try:
        with urllib.request.urlopen(req, timeout=lane2.TIMEOUT_S) as resp:
            content = (json.loads(resp.read()).get('message') or {}).get('content') or ''
    except Exception as exc:
        return {'cause': 'timeout' if 'timed out' in repr(exc) else 'http', 'gen_s': round(time.perf_counter() - t0, 3)}
    parsed = lane2.parse_json_loose(content)
    return {'cause': 'parse' if parsed is None else ('empty' if not parsed else None),
            'gen_s': round(time.perf_counter() - t0, 3)}


def done_rows():
    if not RUNS.exists():
        return []
    return [r for r in (json.loads(l) for l in RUNS.open(encoding='utf-8')) if 'arm' in r]


def run(url, rounds, limit=None):
    rows = [json.loads(l) for l in OUT.open(encoding='utf-8')]
    if limit:
        rows = random.Random(1).sample(rows, limit)
    sha = hashlib.sha1(lane2._SYSTEM.encode()).hexdigest()[:10]
    have = {(r['round'], r['ts'], r['arm']) for r in done_rows() if r['cause'] not in ('http',)}
    RUNS.parent.mkdir(exist_ok=True)
    dead = 0
    with RUNS.open('a', encoding='utf-8') as out:
        out.write(json.dumps({'meta': 'start', 'url': url, 'rounds': rounds, 'limit': limit, 'model': lane2.MODEL,
                              'sys_sha': sha, 'at': time.strftime('%Y-%m-%dT%H:%M:%S')}) + '\n')
        for rd in range(rounds):
            jobs = [(r, arm) for r in rows for arm in ('without', 'with')]
            random.Random(700 + rd).shuffle(jobs)
            for r, arm in jobs:
                if (rd, r['ts'], arm) in have:
                    continue
                payload = r['percept_lines'] + (lane2.hint_line({'topic': r['topic']}) if arm == 'with' else '')
                res = ask(url, payload)
                res.update({'round': rd, 'ts': r['ts'], 'grp': r['grp'], 'live_retried': r['live_retried'], 'arm': arm})
                out.write(json.dumps(res) + '\n')
                out.flush()
                dead = dead + 1 if res['cause'] == 'http' else 0
                if dead >= 5:
                    sys.exit('5 http failures in a row: server unreachable, stopping (rerun to resume)')
    summary()


def summary():
    latest = {(r['round'], r['ts'], r['arm']): r for r in done_rows() if r['cause'] != 'http'}
    groups = {}
    for (rd, ts, arm), r in latest.items():
        groups.setdefault((r['grp'], r['live_retried']), {}).setdefault((rd, ts), {})[arm] = r['cause']
    groups['H all'] = {k: v for g, d in list(groups.items()) if g[0] == 'H' for k, v in d.items()}
    for g, d in sorted(groups.items(), key=lambda kv: str(kv[0])):
        pairs = [v for v in d.values() if len(v) == 2]
        n = len(pairs)
        for label, hit in (('empty', lambda c: c == 'empty'), ('lost', lambda c: c is not None)):
            wo = sum(hit(v['without']) for v in pairs)
            wi = sum(hit(v['with']) for v in pairs)
            # paired difference, bootstrap clustered by payload ts (rounds of one payload are not independent)
            by_ts = {}
            for (rd, ts), v in d.items():
                if len(v) == 2:
                    by_ts.setdefault(ts, []).append(hit(v['with']) - hit(v['without']))
            keys, rng, boots = sorted(by_ts), random.Random(1), []
            for _ in range(4000):
                xs = [x for k in rng.choices(keys, k=len(keys)) for x in by_ts[k]]
                boots.append(sum(xs) / len(xs))
            boots.sort()
            if n:
                print(g, label, 'without %d/%d with %d/%d diff %+.3f [%+.3f, %+.3f] payloads %d'
                      % (wo, n, wi, n, (wi - wo) / n, boots[99], boots[3899], len(keys)))


if __name__ == '__main__':
    if sys.argv[1:2] == ['build']:
        build()
    elif sys.argv[1:2] == ['run'] and len(sys.argv) > 2:
        run(sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 3,
            int(sys.argv[4]) if len(sys.argv) > 4 else None)
    elif sys.argv[1:2] == ['summary']:
        summary()
    else:
        sys.exit(__doc__)
