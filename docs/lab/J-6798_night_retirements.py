"""J-6798: hand labels for 'achieved' retirements since 2026-12-08, one per distinct stand. Read only, no model calls.
W = the deed does not do what the stand says, R = it does, U = cannot tell. Labels are one reader's (Claude)."""
import collections, datetime as dt, json, re
from pathlib import Path

DATA = Path(__file__).resolve().parents[2] / "data"
R = {"d0c43e3b"}
U = {"30b375e1", "b6768ec7", "51f7129e", "71468202", "521e2238", "1afbf0f8"}
COMPOSED = {"letter", "my_letter", "work", "essay", "study", "peer"}
END = dt.datetime(2026, 12, 31, 12).timestamp()   # ledger as read


def rows(name):
    return [json.loads(x) for x in (DATA / name).read_text(encoding="utf-8").splitlines() if x.strip()]


ev = [r for r in rows("commitment_ledger.jsonl")
      if r.get("event") == "achieved" and dt.datetime(2026, 12, 8).timestamp() <= r["ts"] < END]
first = {}
for r in ev:
    first.setdefault(r["id"], r)
origin = lambda r: r["evidence"].split(":")[0]
label = lambda i: "R" if i in R else "U" if i in U else "W"
tally = lambda rs: dict(collections.Counter(label(r["id"]) for r in rs))
comp = [r for r in first.values() if origin(r) in COMPOSED]
per_deed = {}
for r in ev:
    per_deed.setdefault(r["evidence"], r)
named = [r for r in comp if re.search(r"\b(writ\w*|letter|essay|stud\w*)\b", r["statement"], re.I)]
print("rows", len(ev), "stands", len(first), "deeds", len(per_deed))
print("all stands", tally(first.values()))
print("composed-text deeds", len(comp), tally(comp), "| action/journal", tally(r for r in first.values() if r not in comp))
print("one stand per deed keeps", len(per_deed), tally(per_deed.values()))
print("composed only where the stand names the writing: keeps", len(named), tally(named))
done = collections.Counter()
for f in (DATA / "commitment_night" / "done").glob("*.json"):
    d = json.loads(f.read_text(encoding="utf-8"))
    done[(d["row"].get("deed_origin"), d.get("verdict"))] += 1
for o in sorted({k[0] for k in done}, key=str):
    n = sum(v for k, v in done.items() if k[0] == o)
    print("judged", o, n, "fulfilled", done[(o, "fulfilled")])
