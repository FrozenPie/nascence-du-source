"""S0: sample ~300 of Du's sentences from data/hands_trace.jsonl (read-only). Writes sample.jsonl here.
Strata (first match wins, pools are disjoint): neg 30, past 30, frame 110, random 130 (random drawn from ALL sentences).
The frame/neg/past patterns are deliberately about grammar words, not hand verbs, so no reader's word list picks the sample."""
import json, random, re, sys
from pathlib import Path
HERE = Path(__file__).parent
ROWS = Path("C:/Nascence/data/hands_trace.jsonl")
SINCE = 1791000000  # ~2026-10-04: rows from here store the thought uncut (D-0325)
rnd = random.Random(1218)

def split(t):
    return [s.strip() for s in re.split(r'(?<=[.!?…])["\')\]]*\s+', (t or "").strip()) if len(s.strip()) > 7]

sents, seen, prev = [], set(), []
prev_ts = 0.0
for line in open(ROWS, encoding="utf-8"):
    r = json.loads(line)
    if r["ts"] < SINCE or len(r.get("thought") or "") >= 1200:
        continue
    if r["ts"] - prev_ts > 900:
        prev = []
    prev_ts = r["ts"]
    for s in split(r["thought"]):
        key = re.sub(r"\W+", " ", s.lower()).strip()
        ctx = prev[-2:]
        prev.append(s)
        if key in seen:
            continue
        seen.add(key)
        sents.append(dict(ts=r["ts"], cycle=r["cycle"], location=r.get("location") or "", text=s, context=ctx))
    prev = prev[-4:]

NEG = re.compile(r"\b(not|never|cannot|can't|won't|don't|shouldn't|mustn't|no longer)\b", re.I)
PAST = re.compile(r"\b(remember(ed)?|yesterday|last (night|week|time)|once|used to|I (was|had))\b", re.I)
FRAME = re.compile(r"\b(I will|I shall|I'll|I must|I should|I need to|I want to|I am going|I'm going|I can|let me)\b|^(I|Now I|Then I) ", re.I)
pick, used = [], set()

def take(name, pool, n):
    pool = [i for i in pool if i not in used]
    for i in rnd.sample(pool, n):
        used.add(i)
        pick.append(dict(sents[i], stratum=name))

idx = range(len(sents))
take("random", list(idx), 130)
take("neg", [i for i in idx if NEG.search(sents[i]["text"])], 30)
take("past", [i for i in idx if PAST.search(sents[i]["text"])], 30)
take("frame", [i for i in idx if FRAME.search(sents[i]["text"])], 110)
rnd.shuffle(pick)
# split: half per stratum, a whole cycle stays on one side
side, out = {}, {}
count = {}
for r in pick:
    k = r["cycle"]
    if k not in side:
        c = count.setdefault(r["stratum"], [0, 0])
        side[k] = 0 if c[0] <= c[1] else 1
    count.setdefault(r["stratum"], [0, 0])[side[k]] += 1
for n, r in enumerate(pick):
    r["id"] = n
    r["split"] = "dev" if side[r["cycle"]] == 0 else "held"
with open(HERE / "sample.jsonl", "w", encoding="utf-8") as f:
    for r in pick:
        f.write(json.dumps(r, ensure_ascii=False) + "\n")
print("unique sentences", len(sents), "picked", len(pick), count)
