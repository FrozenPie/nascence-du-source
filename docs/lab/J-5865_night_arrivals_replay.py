"""J-5865: replay REAL recorded reading sittings through a simulated night of core/night_arrivals.py.

Never writes live data/. Works on COPIES in SCRATCH_DIR: data/frontier.json and data/frontier_archive.json are copied there,
the memory db is opened read-only (mode=ro&immutable=1). Sample = the same 120 sittings as J-5862 (seed 5862). A sitting =
every stored piece of one encounter_id (source_type='book'), pieces in rowid order, the "[From 'Title'] " prefix removed.

    python docs/lab/J-5865_night_arrivals_replay.py SCRATCH_DIR [N_ARRIVALS]

Phase 1: night 1 with all arrivals and a cold cache (the stage embeds only FADED_EMBED_SLICE faded entries tonight).
Phase 2: empty nights until every hypothesis has a vector (the cold embed, spread by the cap).
Phase 3: a fresh state with the same arrivals and the full warm cache: the warm run, and three nights in a row (no new arrivals
         after the first) to show the 30 matches that mornings 1..3 would be offered (N_MORNING each).
Writes docs/lab/J-5865_night_arrivals_handread.md (whole texts of both sides, blank verdict column). Du's own material: do not commit.
"""
import json
import random
import re
import shutil
import sqlite3
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT))
from core import night_arrivals as na  # noqa: E402  (import core before anything lab)
from core import arrival_hook as ah  # noqa: E402

SEED = 5862
scratch = Path(sys.argv[1])
n_arr = int(sys.argv[2]) if len(sys.argv) > 2 else 120
scratch.mkdir(parents=True, exist_ok=True)
d1, d2 = scratch / "night_a", scratch / "night_b"
for d in (d1, d2):
    if d.exists():
        shutil.rmtree(d)
    d.mkdir()
shutil.copyfile(ROOT / "data" / "frontier.json", d1 / "frontier.json")
if (ROOT / "data" / "frontier_archive.json").exists():
    shutil.copyfile(ROOT / "data" / "frontier_archive.json", d1 / "frontier_archive.json")

db = sqlite3.connect(f"file:{(ROOT / 'data' / 'memory' / 'nascence.db').as_posix()}?mode=ro&immutable=1", uri=True)
encs = [r[0] for r in db.execute("select distinct encounter_id from memory_fragments where source_type='book' and encounter_id is not null")]
random.Random(SEED).shuffle(encs)
texts, meta = {}, {}
for e in encs[:n_arr]:
    rows = db.execute("select content, source_id, source_offset from memory_fragments where encounter_id=? order by rowid", (e,)).fetchall()
    title = re.match(r"\[From '(.*?)'\]", rows[0][0]).group(1) if rows and rows[0][0].startswith("[From '") else ""
    texts[e] = " ".join(re.sub(r"^\[From '.*?'\]\s*", "", r[0]) for r in rows)
    meta[e] = {"type": "book", "source_id": rows[0][1], "title": title, "offset": rows[0][2]}


def load_pending(d):
    for e in texts:
        na.record_pending(e, meta[e], len(texts[e]), data=d)


fetch = lambda r: texts.get(r["arrival_id"], "")
now0 = time.time()


def night(d, i):
    t0 = time.perf_counter()
    row = na.run("night", data=d, fetch_text=fetch, force=True, report_stage=False, now=now0 + 86400 * i)
    row["wall_s"] = round(time.perf_counter() - t0, 1)
    return row


def brief(r):
    keys = ["night_n", "arrivals_processed", "hyps_total", "hyps_compared", "hyps_embedded_tonight", "hyps_faded_waiting_for_vector",
            "pairs_above_floor", "distinct_hyps_matched", "matched_by_status", "queued_new", "queue_unprocessed_after", "wall_s",
            "hyps_ms", "match_ms", "cache_bytes", "error"]
    return {k: r.get(k) for k in keys if k in r}


print(f"sample: {len(texts)} sittings, {sum(map(len, texts.values()))} chars")
load_pending(d1)
r1 = night(d1, 1)
print("PHASE 1 (night 1, cold cache):", brief(r1))
total_cold_s, i = r1["wall_s"], 1
while night_row := (night(d1, i + 1) if r1.get("hyps_faded_waiting_for_vector") and i < 20 else None):
    i += 1
    total_cold_s += night_row["wall_s"]
    print(f"PHASE 2 (night {i}, no arrivals):", {k: night_row.get(k) for k in ("hyps_embedded_tonight", "hyps_faded_waiting_for_vector", "wall_s")})
    if not night_row.get("hyps_faded_waiting_for_vector"):
        break
print(f"cold embed spread over {i} nights, total wall {total_cold_s:.0f} s; cache {(d1 / 'hypothesis_vectors.npy').stat().st_size / 1e6:.1f} MB "
      f"+ index {(d1 / 'hypothesis_vectors_index.json').stat().st_size / 1e6:.2f} MB")

# phase 3: warm cache, fresh pending/state/queue, same arrivals
for n in ("hypothesis_vectors.npy", "hypothesis_vectors_index.json", "frontier.json", "frontier_archive.json"):
    if (d1 / n).exists():
        shutil.copyfile(d1 / n, d2 / n)
load_pending(d2)
nights = []
for k in range(3):
    nights.append(night(d2, 100 + k))
print("PHASE 3 warm night:", brief(nights[0]))
print("night 2 and 3 (no new arrivals):", [brief(x) for x in nights[1:]])

pool = [(s, r) for r in nights for s in r["selected"]]
ents = {q["id"]: q for q in ah._read_entries(d2 / "frontier.json") + ah._read_entries(d2 / "frontier_archive.json")}
print("selected over three nights:", len(pool), "| by status:", {st: sum(1 for s, _ in pool if s["status"] == st) for st in {s["status"] for s, _ in pool}},
      "| would reset to waiting:", sum(len(r["would_reset_to_waiting"]) for r in nights))
lines = ["# J-5865 night arrivals: the 30 matches mornings 1, 2 and 3 would be offered", "",
         f"From {len(texts)} real recorded reading sittings (the J-5862 sample) replayed as one night's arrivals against a copy of today's "
         f"frontier, cosine floor {na.FLOOR}; {na.N_MORNING} selected per night, ranked by similarity with {na.AGING_PER_NIGHT} per night waited. "
         "Whole texts of both sides. This is Du's own material: not for any prompt, do not commit.",
         "Fill the last cell of each block: **would I want Du to see this next to that?** (yes / no / maybe, and why if you like).", ""]
for i, (s, r) in enumerate(pool[:30], 1):
    q = ents.get(s["hyp_id"], {})
    m = meta.get(s["arrival_id"], {})
    lines += [f"## {i}. night {r['night_n'] % 100 + 1} | similarity {s['sim']:.3f} | {m.get('title')} | hypothesis {s['hyp_id']} "
              f"({s['kind']}, {s['status']}, {s['age_days']} days old)", "",
              "**His question or claim (whole):**", "", "> " + (q.get("q") or "").replace("\n", "\n> "), "",
              "**The sitting that arrived (whole):**", "", "> " + texts.get(s["arrival_id"], "").replace("\n", "\n> "), "",
              "| Verdict: would I want Du to see this next to that? |   |", "|---|---|", "| | |", ""]
(ROOT / "docs" / "lab" / "J-5865_night_arrivals_handread.md").write_text("\n".join(lines), encoding="utf-8")
print("hand-read written;", "shadow rows size bytes:", (d2 / "night_arrivals_shadow.jsonl").stat().st_size,
      "| queue file bytes:", (d2 / "arrival_queue.jsonl").stat().st_size)
