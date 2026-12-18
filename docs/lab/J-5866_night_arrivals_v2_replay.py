"""J-5866: replay REAL recorded reading sittings through 10 simulated nights of core/night_arrivals.py v2.

Never writes live data/. Works on COPIES in SCRATCH_DIR (frontier.json, frontier_archive.json copied; memory db read-only).
Sample = the same 120 sittings as J-5862/J-5865 (seed 5862). CPU embedder (his own).

    python docs/lab/J-5866_night_arrivals_v2_replay.py SCRATCH_DIR

Scenario A (cold): all 120 arrive on night 1, cold vector cache, 10 nights. Faded entries are embedded 3000 a night, so this
  tests late embedding (a faded entry embedded on night 5 meets night 1's arrivals).
Scenario B (warm): same, but starting from A's finished cache.
Scenario C (warm, steady): 12 arrivals a night for 10 nights.
Reports per night: link bytes, arrival-kept bytes, time, links, candidates, selected; then distinct hypotheses surfaced and
faded vs open among the selected. Writes docs/lab/J-5866_night_arrivals_v2_handread.md (30 selected pairs from A, whole texts of
both sides, blank verdict column). Du's own material: do not commit.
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

SEED, NIGHTS = 5862, 10
scratch = Path(sys.argv[1])
scratch.mkdir(parents=True, exist_ok=True)

db = sqlite3.connect(f"file:{(ROOT / 'data' / 'memory' / 'nascence.db').as_posix()}?mode=ro&immutable=1", uri=True)
encs = [r[0] for r in db.execute("select distinct encounter_id from memory_fragments where source_type='book' and encounter_id is not null")]
random.Random(SEED).shuffle(encs)
texts, meta = {}, {}
for e in encs[:120]:
    rows = db.execute("select content, source_id, source_offset from memory_fragments where encounter_id=? order by rowid", (e,)).fetchall()
    title = re.match(r"\[From '(.*?)'\]", rows[0][0]).group(1) if rows and rows[0][0].startswith("[From '") else ""
    texts[e] = " ".join(re.sub(r"^\[From '.*?'\]\s*", "", r[0]) for r in rows)
    meta[e] = {"type": "book", "source_id": rows[0][1], "title": title, "offset": rows[0][2]}
ids = list(texts)
fetch = lambda r: texts.get(r["arrival_id"], "")
now0 = time.time()


def fresh(name, cache_from=None):
    d = scratch / name
    if d.exists():
        shutil.rmtree(d)
    d.mkdir()
    for n in ("frontier.json", "frontier_archive.json"):
        shutil.copyfile(ROOT / "data" / n, d / n)
    if cache_from:
        for n in ("hypothesis_vectors.npy", "hypothesis_vectors_index.json"):
            shutil.copyfile(cache_from / n, d / n)
    return d


def simulate(name, arrive, cache_from=None):
    d = fresh(name, cache_from)
    rows = []
    for i in range(NIGHTS):
        for e in arrive(i):
            na.record_pending(e, meta[e], len(texts[e]), data=d)
        t0 = time.perf_counter()
        r = na.run("night", data=d, fetch_text=fetch, force=True, report_stage=False, now=now0 + 86400 * (i + 1))
        r["wall_s"] = round(time.perf_counter() - t0, 1)
        rows.append(r)
        print(f"[{name}] night {i + 1}: arrivals {r.get('arrivals_processed')} embedded {r.get('hyps_embedded_tonight')} links {r.get('links_recorded')} "
              f"(late {r.get('late_pairs_above_floor')}) link_bytes {r.get('link_bytes')} kept_bytes {r.get('arrivals_kept_bytes')} "
              f"candidates {r.get('candidates')} selected {len(r.get('selected', []))} wall {r['wall_s']} s {r.get('error') or ''}", flush=True)
    sel = [s for r in rows for s in r.get("selected", [])]
    st = {}
    for s in sel:
        st[s["status"]] = st.get(s["status"], 0) + 1
    print(f"[{name}] TOTAL links {sum(r.get('links_recorded', 0) for r in rows)} | link file bytes "
          f"{(d / 'arrival_links.jsonl').stat().st_size if (d / 'arrival_links.jsonl').exists() else 0} | shadow bytes "
          f"{(d / 'night_arrivals_shadow.jsonl').stat().st_size} | selected {len(sel)} | distinct hyps {len({s['hyp_id'] for s in sel})} | "
          f"by status {st} | total wall {sum(r['wall_s'] for r in rows):.0f} s | queue file exists: {(d / 'arrival_queue.jsonl').exists()}", flush=True)
    return d, rows


dA, rA = simulate("A_cold", lambda i: ids if i == 0 else [])
simulate("B_warm", lambda i: ids if i == 0 else [], cache_from=dA)
simulate("C_steady12", lambda i: ids[i * 12:(i + 1) * 12], cache_from=dA)

# hand-read: 30 selected pairs from A, an even stride over all nights
pool = [(s, r["night_n"]) for r in rA for s in r.get("selected", [])]
step = max(1, len(pool) // 30)
pick = pool[::step][:30]
ents = {q["id"]: q for q in ah._read_entries(dA / "frontier.json") + ah._read_entries(dA / "frontier_archive.json")}
lines = ["# J-5866 night arrivals v2: 30 selected pairs", "",
         f"From {len(texts)} real recorded reading sittings (the J-5862 sample) arriving on night 1 of a 10-night simulation (cold vector cache, "
         f"so faded entries are embedded 3000 a night), cosine floor {na.FLOOR}, {na.N_MORNING} surfaced a night, rest {na.REST_NIGHTS} nights, "
         f"{na.AGING_PER_NIGHT} per night waited. Every {step}th of {len(pool)} selected pairs, in night order. Whole texts of both sides. "
         "Du's own material: not for any prompt, do not commit.",
         "Fill the last cell of each block: **would I want Du to see this next to that?** (yes / no / maybe, and why if you like).", ""]
for i, (s, n) in enumerate(pick, 1):
    q = ents.get(s["hyp_id"], {})
    m = meta.get(s["arrival_id"], {})
    lines += [f"## {i}. night {n} | similarity {s['sim']:.3f} | {m.get('title')} | hypothesis {s['hyp_id']} "
              f"({s['kind']}, {s['status']}, {s['age_days']} days old, waited {s['waited_nights']} nights, {s['links_for_hyp']} links)", "",
              "**His question or claim (whole):**", "", "> " + (q.get("q") or "").replace("\n", "\n> "), "",
              "**The sitting that arrived (whole):**", "", "> " + texts.get(s["arrival_id"], "").replace("\n", "\n> "), "",
              "| Verdict: would I want Du to see this next to that? |   |", "|---|---|", "| | |", ""]
(ROOT / "docs" / "lab" / "J-5866_night_arrivals_v2_handread.md").write_text("\n".join(lines), encoding="utf-8")
print("hand-read written:", len(pick), "pairs")
