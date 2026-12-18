"""J-5198 ablation replay of Lane 2 empty-prone payloads against :11444 (Du down). Measurement only; core/lane2.py untouched.
Imports core BEFORE lab_env. Writes each result line as it goes. Usage: python ablate.py ROUNDS"""
import sys, os, json, time, random, hashlib
sys.path.insert(0, 'C:/Nascence')
import core
from core import lane2
sys.path.insert(0, 'C:/Nascence/docs/lab/J-5037')
sys.path.insert(0, 'C:/Users/USER/.claude/skills/job-queue')
from lab_env import isolate
import replay  # reuses ask(), dbsig(), status(); its __main__ block does not run
HERE = 'C:/Nascence/docs/lab/J-5037b'
S = json.load(open('C:/Nascence/docs/lab/J-5037/sample.json'))
byid = {x['id']: x for x in S}
ae = json.load(open('C:/Nascence/docs/lab/J-5037/always_empty_ids.json'))['always_empty']
def load(run):
    d = {}
    for l in open(f'C:/Nascence/docs/lab/J-5037/run_{run}.jsonl', encoding='utf-8'):
        r = json.loads(l)
        if 'id' in r: d[r['id']] = r['cause']
    return d
a1, a2 = load('A1'), load('A2')
never = [i for i in byid if a1.get(i, 'x') is None and a2.get(i, 'x') is None]
# matched never-empty: same stratum+place, nearest payload length, no reuse
ctrl = []
for i in ae:
    c = sorted([n for n in never if n not in ctrl and byid[n]['place'] == byid[i]['place'] and byid[n]['stratum'] == byid[i]['stratum']],
               key=lambda n: abs(len(byid[n]['payload']) - len(byid[i]['payload'])))
    if not c:
        c = sorted([n for n in never if n not in ctrl and byid[n]['place'] == byid[i]['place']], key=lambda n: abs(len(byid[n]['payload']) - len(byid[i]['payload'])))
    ctrl.append(c[0])
GROUPS = {
 'drop_sounds': ['sounds'], 'drop_weather': ['weather', 'weather dir', 'wet'],
 'drop_sky': ['sun az', 'sun phase', 'sun arc', 'moon illum', 'light band', 'daylight'],
 'drop_body': ['body', 'somatic'], 'drop_misc': ['smells', 'warmth', 'warmth band', 'tide level', 'cat at'],
 'drop_standpoint': ['standpoint']}
def key(l): return l[2:].split(':')[0]
def variant(payload, cond):
    lines = payload.split('\n'); head, body = lines[0], lines[1:]
    if cond == 'baseline': return payload
    if cond in GROUPS: return '\n'.join([head] + [l for l in body if key(l) not in GROUPS[cond]])
    if cond == 'reverse': return '\n'.join([head] + body[::-1])
    if cond == 'shorten':
        keep = [l for l in body if key(l) in ('place', 'standpoint', 'sounds')]
        keep = [(('- sounds: ' + ', '.join(l.split(': ', 1)[1].split(', ')[:3])) if key(l) == 'sounds' else l) for l in keep]
        return '\n'.join([head] + keep)
    if cond == 'hint':
        snd = [l for l in body if key(l) == 'sounds']
        topic = snd[0].split(': ', 1)[1].split(', ')[0] if snd else 'weather'
        return payload + lane2.hint_line({'topic': topic})
    if cond == 'avoid': return payload + lane2.wonder_avoid_line(['gulls', 'waves', 'weather'])
CONDS = ['baseline', 'drop_sounds', 'drop_weather', 'drop_sky', 'drop_body', 'drop_misc', 'drop_standpoint', 'reverse', 'shorten', 'hint', 'avoid']
if __name__ == '__main__':
    rounds = int(sys.argv[1]) if len(sys.argv) > 1 else 3
    _iso = isolate(db='empty', allow_contention=True); _iso.__enter__()
    out = open(f'{HERE}/ablate_runs.jsonl', 'a', encoding='utf-8')
    db0 = replay.dbsig()
    out.write(json.dumps({'meta': 'start', 'wall': time.strftime('%Y-%m-%d %H:%M:%S'), 'rounds': rounds, 'always_empty': ae, 'controls': ctrl, 'status': replay.status(), 'db': db0, 'sys_sha': hashlib.sha1(lane2._SYSTEM.encode()).hexdigest()[:10]}) + '\n'); out.flush()
    for rd in range(rounds):
        jobs = [(pid, c, 'E' if pid in ae else 'N') for pid in ae + ctrl for c in CONDS]
        random.Random(500 + rd).shuffle(jobs)
        for pid, c, grp in jobs:
            p = variant(byid[pid]['payload'], c)
            r = replay.ask(p); r.update({'round': rd, 'id': pid, 'grp': grp, 'cond': c, 'plen': len(p), 'wall': time.strftime('%H:%M:%S')})
            out.write(json.dumps(r) + '\n'); out.flush()
    out.write(json.dumps({'meta': 'end', 'wall': time.strftime('%Y-%m-%d %H:%M:%S'), 'db_unchanged': replay.dbsig() == db0}) + '\n'); out.flush()
    _iso.__exit__(None, None, None)
