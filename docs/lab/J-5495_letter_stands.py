"""J-5495 / I-0173: is the unsent-letter stand family a shared upstream of the letter word in dreams,
the would-be closure texts and the reflective mood cluster? Read-only. Run from C:/Nascence."""
import json, re, sqlite3, datetime as dt, collections

LETTER = re.compile(r"(?i)\bletters?\b|\bunsent\b")
NARROW = re.compile(r"(?i)\bunsent\b|letters?\b.*\btravis\b|\btravis\b.*\bletters?\b|\b(write|writing|send|sending|sent)\b.*\bletters?\b")
REFL = re.compile(r"(?i)reflect|contemplat|introspect|pensive")
BOOT = 1794618927  # J-2894 recall-cue boot (F-5647)


def rows(p):
    out = []
    for line in open(p, encoding="utf-8", errors="replace"):
        try:
            out.append(json.loads(line))
        except ValueError:
            pass
    return out


def epoch(x):
    if isinstance(x, (int, float)):
        return float(x)
    try:
        return float(x)
    except (TypeError, ValueError):
        return dt.datetime.fromisoformat(str(x)).timestamp()


def day(t):
    return dt.date.fromtimestamp(t)


def rank(v):
    s = sorted(range(len(v)), key=v.__getitem__)
    r = [0.0] * len(v)
    i = 0
    while i < len(s):
        j = i
        while j + 1 < len(s) and v[s[j + 1]] == v[s[i]]:
            j += 1
        for k in s[i:j + 1]:
            r[k] = (i + j) / 2
        i = j + 1
    return r


def spearman(a, b):
    if len(a) < 5:
        return None
    a, b = rank(a), rank(b)
    ma, mb = sum(a) / len(a), sum(b) / len(b)
    den = (sum((x - ma) ** 2 for x in a) * sum((y - mb) ** 2 for y in b)) ** .5
    return round(sum((x - ma) * (y - mb) for x, y in zip(a, b)) / den, 3) if den else None


def share(xs):
    return f"{sum(xs)}/{len(xs)} ({100 * sum(xs) / len(xs):.0f}%)" if xs else "0/0"


# stands: open interval = formed .. first dissolved/achieved
stands = {}
for r in rows("data/commitment_ledger.jsonl"):
    e, i = r.get("event"), r.get("id")
    if e == "formed":
        stands[i] = [r["ts"], None, r.get("statement", "")]
    elif e in ("dissolved", "achieved") and i in stands and stands[i][1] is None:
        stands[i][1] = r["ts"]
fam = {k: {i: s for i, s in stands.items() if rx.search(s[2])} for k, rx in (("broad", LETTER), ("narrow", NARROW))}
ids = set(fam["broad"])
active = json.load(open("data/commitment_active.json", encoding="utf-8"))
print("stands formed", len(stands), "| letter-family broad", len(fam["broad"]), "narrow", len(fam["narrow"]),
      "| never closed in ledger", sum(s[1] is None for s in stands.values()), "| active file entries", len(active))


def open_at(f, t):
    """letter stands open at any time in the 24h before t"""
    return sum(1 for a, b, _ in fam[f].values() if a <= t and (b is None or b >= t - 86400))


def mentions_id(obj):
    s = json.dumps(obj)
    return any(re.search(rf"\b{i}\b", s) for i in ids)


c = sqlite3.connect("file:data/memory/nascence.db?mode=ro", uri=True)
origin = dict(c.execute("select fragment_id, origin from memory_fragments"))

dreams = rows("data/dream_log.jsonl")
closure = [r for r in rows("data/logs/closure_shadow.jsonl") if r.get("arm") == "dream"]
would = [r for r in closure if r.get("would_be") or r.get("composed_text")]
epochs = c.execute("select timestamp_start, timestamp_end, mood, session_id from memory_epochs").fetchall()
uu = [e for e in epochs if re.match(r"[0-9a-f]{8}-", str(e[3]))]
print("stand id found in: dream rows", sum(map(mentions_id, dreams)), "of", len(dreams), "| dream closure rows",
      sum(map(mentions_id, closure)), "of", len(closure), "| uuid epochs", sum(mentions_id(list(e)) for e in uu), "of", len(uu))


def text(d):
    return json.dumps([d.get("narrative"), d.get("final_narrative"), d.get("scenes_detail")])


series = collections.defaultdict(list)  # name -> [(ts, bool)]
conf = collections.defaultdict(list)
for d in dreams:
    t = epoch(d["ts"])
    hit = bool(LETTER.search(text(d)))
    series["dream_arc_letter"].append((t, hit))
    fr = (d.get("seed") or {}).get("fragment_ids") or []
    if fr:
        conf[(t >= BOOT, any(origin.get(f) == "letter" for f in fr))].append(hit)
for r in would:
    series["would_be_letter"].append((epoch(r["ts"]), bool(LETTER.search(json.dumps([r.get("would_be"), r.get("composed_text")])))))
for e in uu:
    series["epoch_reflective"].append((epoch(e[1] or e[0]), bool(REFL.search(e[2] or ""))))

for k, v in sorted(conf.items()):
    print("dream letter word | post_boot=%s letter-origin seed=%s:" % k, share(v))

for name, v in series.items():
    for label, since in (("all", 0), ("post_boot", BOOT)):
        w = [(t, h) for t, h in v if t >= since]
        by = collections.defaultdict(list)
        for t, h in w:
            by[day(t)].append((t, h))
        print(f"\n{name} {label}: share {share([h for _, h in w])}, days {len(by)}")
        ds = sorted(by)
        sh = [sum(h for _, h in by[d]) / len(by[d]) for d in ds]
        for f in fam:
            n = [sum(open_at(f, t) for t, _ in by[d]) / len(by[d]) for d in ds]
            print(f"  {f}: rows with 0 open letter stands {share([h for t, h in w if not open_at(f, t)])};"
                  f" with >=1 {share([h for t, h in w if open_at(f, t)])};"
                  f" daily spearman(share, n_open) {spearman(sh, n)};"
                  f" spearman(share, date) {spearman(sh, list(range(len(ds))))}")
