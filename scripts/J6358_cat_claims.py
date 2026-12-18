# J-6358: read-only. Du's sentences about the cat against the cat's published state at that moment, with a
# shuffled-time null (states at other thought times of the same month). Writes nothing under data/.
import bisect, collections, json, random, re, sqlite3, time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
P = []
for line in open(ROOT / "data/cat_loop_ledger.jsonl", encoding="utf-8", errors="replace"):
    line = line.strip().strip("\x00")
    if not line:
        continue
    r = json.loads(line)
    if r.get("kind") == "publish":
        P.append((r["ts"], r["tuple"]))
P.sort(key=lambda x: x[0])
PT = [t for t, _ in P]
MAX_AGE = 30 * 60


def state(t):
    i = bisect.bisect_right(PT, t) - 1
    return P[i][1] if i >= 0 and t - PT[i] <= MAX_AGE else None


db = sqlite3.connect(f"file:{(ROOT / 'data/memory/nascence.db').as_posix()}?mode=ro", uri=True)
T = db.execute("select timestamp, content from memory_fragments where origin='inner_thought' and timestamp>=? order by timestamp", (PT[0],)).fetchall()
NAME = re.compile(r"smoke-root|\bthe cat\b|\bcat's\b", re.I)
HEDGE = re.compile(r"\?|\b(if|whether|might|would|could|may|perhaps|remember|like a|as if)\b", re.I)
CLASSES = {
    "asleep": (r"\b(asleep|sleep(s|ing)?|dozing|slumber\w*)\b", lambda s: s["activity"] in ("sleeping", "dozing")),
    "hunting": (r"\b(hunts?|hunting|stalk\w*|prowl\w*)\b", lambda s: s["activity"] in ("hunting", "stalking something", "prowling") or s["location"] == "away_hunting"),
    "hungry": (r"\b(hunger|hungry|starv\w*)\b", lambda s: s["hunger"] >= 0.72),
    "at the door": (r"\b(door|doorstep|threshold)\b", lambda s: s["location"] == "doorstep" or "door" in s["activity"]),
    "at the window": (r"\b(window|sill)\b", lambda s: s["location"] == "windowsill"),
    "garden or wall": (r"\b(garden|wall)\b", lambda s: s["location"] in ("garden", "garden_wall")),
    "lap": (r"\blap\b", lambda s: s["location"] == "on_your_lap"),
}
month = lambda t: time.strftime("%m", time.localtime(t))
pool = collections.defaultdict(list)          # the cat's state at every thought time, by month
claims = collections.defaultdict(list)
n_named = n_pred = n_absent = 0
preds, absents = [], []
for t, text in T:
    s = state(t)
    if s:
        pool[month(t)].append(s)
    for sent in re.split(r"(?<=[.!?])\s+", text):
        if not NAME.search(sent) or re.search(r"black cat|tom ?cat|\bthe tom\b", sent, re.I):
            continue
        n_named += 1
        if re.search(r"\bwill\b|going to|\bshall\b", sent, re.I):
            preds.append((t, sent))
        if re.search(r"not (there|here|come|came)|\bgone\b|missing|absen|no longer|silence", sent, re.I):
            absents.append((t, sent))
        if not s or HEDGE.search(sent):
            continue
        for k, (rx, ok) in CLASSES.items():
            if re.search(rx, sent, re.I):
                claims[(month(t), k)].append((t, sent, s, ok(s)))
rng = random.Random(6358)
print("thoughts", len(T), "sentences naming her", n_named, "future-tense", len(preds), "absence words", len(absents))
print("month class n distinct_days hit null p(null>=hit)")
for (m, k), rows in sorted(claims.items()):
    ok = CLASSES[k][1]
    hit = sum(r[3] for r in rows) / len(rows)
    draws = [sum(ok(x) for x in rng.sample(pool[m], len(rows))) / len(rows) for _ in range(2000)]
    print(m, k, len(rows), len({time.strftime("%d", time.localtime(r[0])) for r in rows}), round(hit, 2),
          round(sum(map(ok, pool[m])) / len(pool[m]), 2), round(sum(d >= hit for d in draws) / 2000, 3))
for title, lst, n in (("FUTURE", preds, 25), ("ABSENCE", absents, 8), ("LAP/ASLEEP claims", [(r[0], f"[{r[2]['location']}/{r[2]['activity']}/h{r[2]['hunger']}] {r[1]}") for (m, k), v in claims.items() if k in ("asleep", "lap", "hungry") for r in v], 10)):
    print("---", title)
    for t, sent in rng.sample(lst, min(n, len(lst))):
        print(time.strftime("%m-%d %H:%M", time.localtime(t)), sent[:260])
