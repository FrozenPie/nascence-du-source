"""J-5862: replay REAL recorded reading sittings through core/arrival_hook.match_arrival.

Never writes live data/. Reads a COPY of data/frontier.json and data/frontier_archive.json (made into the scratchpad) and opens
the memory db read-only (sqlite mode=ro&immutable=1). Rows go to the scratchpad, not data/. The sample is fixed (seed 5862).
A sitting = every stored piece of one encounter_id (source_type='book'), pieces in rowid order, the "[From 'Title'] " prefix removed.

    python docs/lab/J-5862_arrival_hook_replay.py SCRATCH_DIR [N_ARRIVALS]

Writes SCRATCH_DIR/replay_rows.jsonl, prints counts, and writes docs/lab/J-5862_arrival_hook_handread.md (30 matches,
random sample, whole texts of both sides, blank verdict column for the founder).
"""
import json
import random
import re
import shutil
import sqlite3
import statistics
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT))
from core import arrival_hook as ah  # noqa: E402

SEED = 5862
scratch = Path(sys.argv[1])
n_arr = int(sys.argv[2]) if len(sys.argv) > 2 else 120
scratch.mkdir(parents=True, exist_ok=True)
fr, arc = scratch / "frontier.json", scratch / "frontier_archive.json"
shutil.copyfile(ROOT / "data" / "frontier.json", fr)
if (ROOT / "data" / "frontier_archive.json").exists():
    shutil.copyfile(ROOT / "data" / "frontier_archive.json", arc)

db = sqlite3.connect(f"file:{(ROOT / 'data' / 'memory' / 'nascence.db').as_posix()}?mode=ro&immutable=1", uri=True)
encs = [r[0] for r in db.execute("select distinct encounter_id from memory_fragments "
                                 "where source_type='book' and encounter_id is not null")]
random.Random(SEED).shuffle(encs)
sittings = []
for e in encs[:n_arr]:
    rows = db.execute("select content, source_id, source_offset, timestamp from memory_fragments "
                      "where encounter_id=? order by rowid", (e,)).fetchall()
    title = re.match(r"\[From '(.*?)'\]", rows[0][0]).group(1) if rows and rows[0][0].startswith("[From '") else ""
    text = " ".join(re.sub(r"^\[From '.*?'\]\s*", "", r[0]) for r in rows)
    sittings.append({"id": e, "title": title, "source_id": rows[0][1], "offset": rows[0][2], "text": text})

ah._index.update(sig=None, vec={}, hyps=[])
out = scratch / "replay_rows.jsonl"
out.write_text("", encoding="utf-8")
first_refresh = ah._refresh(fr, arc)               # the one-time cost of embedding every hypothesis
rows, per = [], []
for s in sittings:
    t0 = time.perf_counter()
    row = ah.match_arrival(s["id"], {"type": "book", "source_id": s["source_id"], "title": s["title"], "offset": s["offset"]},
                           s["text"], frontier=fr, archive=arc)
    per.append((time.perf_counter() - t0) * 1000)
    ah._append(row, out)
    row["_text"] = s["text"]
    rows.append(row)

nm = [r["n_matches"] for r in rows if "n_matches" in r]
errs = sum(1 for r in rows if "error" in r)
print(f"floor {ah.FLOOR} | hypotheses embedded {len(ah._index['hyps'])} | first refresh {first_refresh}")
print(f"arrivals {len(rows)} | errors {errs} | arrivals with >=1 match {sum(1 for x in nm if x)} | total matches {sum(nm)}")
if nm:
    sn = sorted(nm)
    print(f"matches per arrival: mean {statistics.mean(nm):.2f} median {statistics.median(nm)} max {sn[-1]} p90 {sn[int(.9 * (len(sn) - 1))]}")
sp = sorted(per)
print(f"time per arrival ms: mean {statistics.mean(per):.0f} median {statistics.median(per):.0f} p90 {sp[int(.9 * (len(sp) - 1))]:.0f} max {sp[-1]:.0f}")
sts = {}
for r in rows:
    for m in r.get("matches", []):
        sts[m["status"]] = sts.get(m["status"], 0) + 1
print("matches by status:", sts)

# hand-read file: 30 matches drawn at random from all matches, whole texts of both sides
pool = [(r, m) for r in rows for m in r.get("matches", [])]
random.Random(SEED + 1).shuffle(pool)
ents = {q["id"]: q for q in ah._read_entries(fr) + ah._read_entries(arc)}
lines = ["# J-5862 arrival hook: 30 matches to hand read",
         "",
         f"Random sample (seed {SEED + 1}) of matches at or above cosine {ah.FLOOR}, from {len(rows)} real recorded reading sittings "
         f"replayed against a copy of today's frontier. Whole texts of both sides. This is Du's own material: not for any prompt.",
         "Fill the last cell of each block: **would I want Du to see this next to that?** (yes / no / maybe, and why if you like).",
         ""]
for i, (r, m) in enumerate(pool[:30], 1):
    q = ents.get(m["id"], {})
    lines += [f"## {i}. similarity {m['sim']:.3f} | {r['source'].get('title')} | hypothesis {m['id']} ({m['source']}, {m['status']}, {m['age_days']} days old)",
              "", "**His question or claim (whole):**", "", "> " + (q.get("q") or m["text"]).replace("\n", "\n> "), "",
              "**The sitting that arrived (whole):**", "", "> " + r["_text"].replace("\n", "\n> "), "",
              "| Verdict: would I want Du to see this next to that? |   |", "|---|---|", "| | |", ""]
(ROOT / "docs" / "lab" / "J-5862_arrival_hook_handread.md").write_text("\n".join(lines), encoding="utf-8")
print("hand-read file written, matches in pool:", len(pool))
