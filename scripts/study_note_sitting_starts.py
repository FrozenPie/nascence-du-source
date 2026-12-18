import sqlite3, sys, re, collections, os
sys.stdout.reconfigure(encoding='utf-8')
c = sqlite3.connect('file:C:/Nascence/data/memory/nascence.db?mode=ro', uri=True)
rows = c.execute("select source_id,source_offset,count(*) from memory_fragments where origin='reading' "
                 "and source_offset is not null and source_id like '%books%' group by 1,2").fetchall()
print('sittings with offsets', len(rows), 'books', len({r[0] for r in rows}))
cache = {}


def txt(p):
    if p not in cache:
        try:
            cache[p] = open(p, encoding='utf-8', errors='replace').read()
        except Exception:
            cache[p] = None
    return cache[p]


bp = 'C:/Nascence/data/books/Buller_Vol_2_A_History_of_the_Birds_of_New_Zealand.txt'
t = txt(bp)
print('CHECK 367595:', repr(t[367595 - 120:367595]), '||', repr(t[367595:367595 + 80]))
i = t.find('Then they cut him up')
print('char pos of passage', i)
st = collections.Counter()
ex = []
for p, o, n in rows:
    s = txt(p)
    if not s or o is None or o <= 0 or o >= len(s):
        st['skip'] += 1
        continue
    first = s[o:o + 220].lstrip()
    para = '\n\n' in s[max(0, o - 4):o + 1]
    st['total'] += 1
    st['at_paragraph_break' if para else 'mid_paragraph'] += 1
    sent = re.split(r'(?<=[.!?])\s', first)[0]
    if first[:1].islower():
        st['starts_mid_sentence'] += 1
    if not para and re.search(r"\b(he|him|his|she|her|they|them|their)\b", sent, re.I):
        st['mid_paragraph_first_sentence_has_person_pronoun'] += 1
        if len(ex) < 6:
            ex.append((os.path.basename(p)[:40], o, sent[:110].replace('\n', ' ')))
print(dict(st))
for e in ex:
    print('  EX', e)
