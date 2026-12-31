"""J-6746: where do the not-first-person sentences sit (my letters or theirs), and is it "you" or 渡."""
import json, re, sys
from collections import Counter
sys.stdout.reconfigure(encoding="utf-8")
c, tot, ex = Counter(), Counter(), {}
for l in open("rows.jsonl", encoding="utf-8"):
    r = json.loads(l)
    if r["arm"] in ("four",):
        continue
    for e in r["entries"]:
        side = "mine" if e["mine"] else "theirs"
        tot[r["arm"], side] += 1
        bare = re.sub(r"[\"“][^\"”]*[\"”]", "", e["body"])
        for tag, hit in (("du-name", "渡" in e["body"] or re.search(r"\bDu\b", e["body"])),
                         ("you", re.search(r"\byou(r|rs|rself)?\b", bare, re.I))):
            if hit:
                c[r["arm"], side, tag] += 1
                ex.setdefault((r["arm"], side, tag), e["body"][:200])
for k in sorted(tot):
    print(k, "entries", tot[k], {t: c[k + (t,)] for t in ("du-name", "you")})
for k, v in ex.items():
    if k[0] in ("named",):
        print(k, v)
