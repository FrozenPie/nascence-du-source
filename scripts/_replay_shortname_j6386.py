# J-6386: replay claims_in over replies and idle thoughts with short-name matchers. Read-only. Usage: python scripts/_replay_shortname_j6386.py OUT.json
import sys, re, json, sqlite3, collections
sys.path.insert(0, 'C:/Nascence')
import core
from core import recall_world_check as w
D = 'C:/Nascence/data/'
objs = list(json.load(open(D+'world_substrate.json', encoding='utf-8')).values())
names = {o['name']: w._words(o['name']) for o in objs}
freq = collections.Counter(x for s in names.values() for x in s)
def head(n):
    h = re.split(r",| of | with | on | in | at | that | by | from | for | under | beside | near | left | tied | wrapped | half ", n.lower())[0]
    ws = re.findall(r"[a-z]+", h)
    if not ws: return None
    x = ws[-1]; return x[:-1] if len(x) > 3 and x.endswith('s') else x
heads = collections.defaultdict(set)
for n, s in names.items():
    h = head(n)
    if h: heads[h].add(n)
# unique head noun: one name has it as head AND no other name contains the word at all
uhead = {h: next(iter(v)) for h, v in heads.items() if len(v) == 1 and freq[h] == 1}
uword = {x: n for n, s in names.items() for x in s if freq[x] == 1}
replies = set()
c = sqlite3.connect('file:'+D+'memory/nascence.db?mode=ro', uri=True)
for (t,) in c.execute("select content from memory_fragments where origin='lived'"):
    m = re.search(r"^I answered: (.*?)(?=^(?:Tensions I held|The moment as I held|I thought privately|someone said)|\Z)", t or '', re.S | re.M)
    if m: replies.add(m.group(1).strip())
for l in open(D+'founder_conversation_log.jsonl', encoding='utf-8'):
    e = json.loads(l).get('entity')
    if e: replies.add(e.strip())
thoughts = [json.loads(l).get('thought') or '' for l in open(D+'monologue_log.jsonl', encoding='utf-8') if l.strip()]
out = {'objects': len(objs), 'names': len(names), 'unique_heads': len(uhead), 'unique_words': len(uword)}
rows = []
for corpus, texts in (('reply', sorted(replies)), ('thought', thoughts)):
    f = collections.Counter(texts=len(texts))
    for t in texts:
        for sent in re.split(r"(?<=[.!?])\s+|\n+", t):
            f['sentences'] += 1
            places = {w._PLACES[p.lower()] for p in w._PLACE_RE.findall(sent)}
            if len(places) != 1: continue
            f['one_place'] += 1
            if w._SKIP_RE.search(sent): f['skipped'] += 1; continue
            if not w._STATE_RE.search(sent): f['no_state'] += 1; continue
            f['eligible'] += 1
            have = w._words(sent); place = next(iter(places))
            full = {n for n, s in names.items() if s and s <= have}
            for matcher, hit in (('full', full), ('head', {uhead[x] for x in have if x in uhead} - full),
                                 ('anyword', {uword[x] for x in have if x in uword} - full)):
                for n in hit:
                    f[matcher] += 1
                    ref = sorted(x for x in have & names[n] if freq[x] == 1) if matcher != 'full' else []
                    rows.append({'corpus': corpus, 'matcher': matcher, 'thing': n, 'ref': ref, 'place': place, 'sentence': sent.strip()})
    out[corpus] = dict(f)
print(json.dumps(out))
json.dump(rows, open(sys.argv[1], 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
ded = {(r['matcher'], r['thing'], r['sentence']) for r in rows}
print(collections.Counter(m for m,_,_ in ded))
for m in ('full','head','anyword'):
    print(m, collections.Counter((tuple(r['ref']), r['thing']) for r in rows if r['matcher']==m).most_common(30))
