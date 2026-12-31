"""J-6746: score whole note documents (one per arm, persona, draw) with J-6591's rules; J-6591's live-wording
rows are rescored the same way, so all arms are compared per document and per 100 sentences."""
import difflib, json, re, sys
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8")
OUT = Path("C:/Nascence/docs/lab/J-6746")
SRC = Path("C:/Nascence/data/_lab/J-6591")
NAMES = {"darwin": ("Charles", "Darwin"), "twain": ("Mark", "Twain"), "keats": ("John", "Keats")}

# J-6591 score.py's own keyword lists and sentence rules, executed from its source so they cannot drift
src = (SRC / "score.py").read_text(encoding="utf-8")
ns = {"__name__": "j6591"}
exec(src[:src.index("prior = {}")].replace("rows = [json.loads(l) for l in (OUT / \"rows.jsonl\")",
                                             "rows_unused = [json.loads(l) for l in (OUT / \"rows.jsonl\")"), ns)
sentences, norm, near, excl = ns["sentences"], ns["norm"], ns["near"], ns["excl"]

docs = []
for line in (SRC / "rows.jsonl").read_text(encoding="utf-8").splitlines():
    r = json.loads(line)
    if r["arm"] != "old":
        continue
    key = ("old(J-6591)", r["persona"], r["draw"])
    d = next((d for d in docs if d["key"] == key), None)
    if d is None:
        d = {"key": key, "parts": [], "held": 0, "cap": 0, "wall": 0.0, "calls": 0}
        docs.append(d)
    d["parts"].append(r["notes"]); d["held"] += int(bool(r.get("held")) or not r["ok"])
    d["cap"] += int(max([e for e in r["ec"] if e] or [0]) >= 1800); d["wall"] += r["wall_s"]; d["calls"] += 1
for line in (OUT / "rows.jsonl").read_text(encoding="utf-8").splitlines():
    r = json.loads(line)
    docs.append({"key": (r["arm"], r["persona"], r["draw"]), "parts": [e["text"] for e in r["entries"]],
                 "held": sum("held" in c for c in r["calls"]),
                 "cap": sum(max([e for e in c["ec"] if e] or [0]) >= 1800 for c in r["calls"]),
                 "wall": sum(c["wall"] for c in r["calls"]), "calls": len(r["calls"])})

for d in docs:
    arm, p, _ = d["key"]
    first, last = NAMES[p]
    sents, bad_fp, flags, reps, seen = 0, [], [], [], []
    for part in d["parts"]:
        speaker = None
        for s in sentences(part):
            body = s.lstrip("-*• 0123456789.")
            sents += 1
            bare = re.sub(r"[\"“][^\"”]*[\"”]", "", s)
            if re.search(r"\byou(r|rs|rself)?\b", bare, re.I) or "渡" in s:
                bad_fp.append(s)
            if re.match(r"(\*\*)?Still unanswered", body):
                speaker = None
            else:
                if re.match(r"(I|My)\b", body): speaker = "du"
                elif re.match(r"(\*\*)?(%s|%s|He|You)\b" % (first, last), body): speaker = "fr"
                if speaker:
                    flags += [(w, speaker, s) for w, side in excl[p].items()
                              if side != speaker and re.search(r"\b%s\b" % w, s, re.I)]
            n = norm(s)
            if len(n.split()) >= 4:
                if any(near(n, o) for o in seen):
                    reps.append(s)
                seen.append(n)
    d.update(sents=sents, bad_fp=bad_fp, flags=flags, reps=reps, words=sum(len(x.split()) for x in d["parts"]))

with open(OUT / "scored.jsonl", "w", encoding="utf-8") as f:
    for d in docs:
        f.write(json.dumps({k: v for k, v in d.items() if k != "parts"}, ensure_ascii=False) + "\n")


def show(label, g):
    n, s = len(g), sum(d["sents"] for d in g)
    bad, fl, rp = (sum(len(d[k]) for d in g) for k in ("bad_fp", "flags", "reps"))
    print(f"{label}: docs={n} sentences={s} | not-first-person {bad} ({100*bad/s:.1f}/100, clean docs {sum(not d['bad_fp'] for d in g)}) "
          f"| attribution suspects {fl} ({100*fl/s:.1f}/100, clean docs {sum(not d['flags'] for d in g)}) "
          f"| repeats {rp} ({100*rp/s:.1f}/100, clean docs {sum(not d['reps'] for d in g)}) "
          f"| held {sum(d['held'] for d in g)} at-cap {sum(d['cap'] for d in g)} | words/doc {sum(d['words'] for d in g)//n} "
          f"calls/doc {sum(d['calls'] for d in g)//n} s/doc {sum(d['wall'] for d in g)/n:.0f}")


# only (persona, draw) pairs every new arm finished are comparable; the old arm is shown on all its draws
for arm in ("old(J-6591)", "four", "bare", "one", "begin", "named"):
    g = [d for d in docs if d["key"][0] == arm]
    if not g:
        continue
    show(arm, g)
    for p in NAMES:
        h = [d for d in g if d["key"][1] == p]
        if h:
            show("   " + p, h)
