# DuX1 Phase 0c report (J-4905, lab, read-only), 2026-11-30

Run: one serial pass 13:52-13:59 NZDT, Du stopped (no Du process; model servers idle). Machine: Windows, Python 3.14, numpy 2.x (3.14 interpreter).
Inputs were COPIES of `data/memory/nascence.db` (+ -wal, -shm) and `data/moments.jsonl` made at 13:52 (the live DB is at
`data/memory/`, not `data/nascence.db`, which is a 0-byte stub). No `core` import, so lab_env was not needed. Scripts:
`scripts/dux1/phase0c_{guard,m1_identity,m2_cold_volume,m3_latency}.py`. Raw numbers: `docs/lab/J-4905_data/*.json`.

## Live data unchanged (guard_before.json vs guard_after.json)
size + mtime_ns + sha256 identical before (13:52:42) and after (13:59:24) for nascence.db (1,557,856,256 B, a488483c...),
nascence.db-wal (767,481,872 B), -shm (1,507,328 B) and moments.jsonl (750,308,475 B, 7433a799...). No leak.

## 1. Embedding identity (run m1, copy of 13:52)
82,630 moments (all have `emb`), 200,715 fragments, 16,207 with `own_moment_ts`.
| join | pairs | text equal | bit-identical | allclose-only | different |
|---|---|---|---|---|---|
| exact `own_moment_ts` | 16,207 | 5,152 | 5,164 | 0 | 11,043 |
| heuristic: nearest inner_thought within 300 s | 62,337 | 22,802 | 22,816 | 0 | 39,521 |
| heuristic, text-aware (prefer the fragment with the same text in the window) | 22,826 | 22,826 | 22,826 | 0 | 0 |
Reading: whenever the thought text is the same, the two vectors are bit-identical (5,152/5,152 and 22,826/22,826; zero
near-misses, so they come from one computation, not two). Every "different" pair is a pair whose text differs, i.e. the join
paired two different thoughts: `own_moment_ts` points at the moment the fragment's own cycle bound, which is the same thought
for only 32% of the 16,207 (the rest are other fragment kinds or the previous moment). So `own_moment_ts` is NOT a safe
thought-to-fragment key on its own; the text-aware heuristic found a same-text fragment for only 22,826 of 62,337 heuristic
candidates (39,511 had none in the window) and 4,086 moments had no inner_thought within 300 s at all.
Only 16,207 of 82,630 moments (19.6%) join exactly; 80.4% of moments (66,423) depend on the heuristic, and of those
22,826 verified by text. Of the 62,337 heuristic-joined moments, 63% (39,511) could not be confirmed by text.
(The briefed "91% older rows" is not reproduced: older-than-J-3479 share here is 80.4% of moments.)

## 2. Cold volume (run m2, 89,010 cold rows, 29 columns)
- Now: 350,378,532 B of column payload in `memory_fragments` for cold=1 (the plan said 304 MB at 88k rows; that figure was
  not reproduced, this counts every column of every row).
- After: `cold_fragments.dux1` 204,687,862 B + two array files 136,719,360 B each (text_meaning, felt_state; float32, 384 dims,
  row i = record seq i+1; journal holds file, row, sha16) = 478,126,582 B, **1.36x** the payload now (bigger, not smaller).
  Reasons: JSON text + per-line checksum + repeated column names; 23,127 cold rows have no felt-state vector and still
  take a zero row (3.5e7 B of waste, could be packed). Not measured: gzip of the volume, nor how much the hot file shrinks.
- Conversion: 11.6 s total (journal 11.4 s, arrays 0.2 s), peak working set 336 MB. Convert-back and hash compare: 7.9 s.
- Round trip: 89,010 of 89,010 rows hash-equal (sha256 over every column, blobs byte-exact), 0 mismatches, 0 bad checksum lines,
  0 array sha mismatches, 0 missing rows.

## 3. Vector latency vs 250 ms (run m3, same copy, OS file cache warm)
Brute-force dot product (vectors are unit norm) top-10, ms. Warm = one process, 150 queries (40 for inline cold scan);
coldproc = 12 fresh processes, first query only, timed inside the process after `import numpy`.
| set / workload / source | warm p50 / p95 / p99 | coldproc p50 / max |
|---|---|---|
| cold 89k scan, inline SQLite blobs | 524 / 544 / 545 | 569 / 581 |
| cold 89k scan, array mmap | 4.1 / 4.4 / 4.8 | 48.5 / 54.4 |
| cold 89k scan, array np.fromfile each query | 53 / 81 / 92 | 87 / 90 |
| hot 10k sample scan, inline | 516 / 538 / 620 | 570 / 619 |
| hot 10k scan, array mmap | 0.32 / 0.41 / 0.49 | 36.8 / 40.9 |
| hot 10k scan, array fromfile | 6.5 / 6.9 / 7.4 | 40 / 43.5 |
| 200-candidate fetch, cold, inline / mmap / fromfile | 5.0/5.9/7.4; 0.24/0.39/0.45; 6.1/6.6/7.2 | 42 / 34 / 40 |
| 200-candidate fetch, hot, inline / mmap / fromfile | 4.2/4.7/5.0; 0.08/0.21/0.28; 2.6/3.0/3.2 | 48 / 35 / 37 |
Interpreter start counted separately: `python -c pass` p50 44 ms (max 52); with numpy+sqlite3+json imports p50 249 ms (max 282),
so a fresh process pays about 250 ms before its first query, by itself the whole budget. A resident process does not.
Inline blob scans miss 250 ms by ~2x (the table scan drags every row's text and both blobs); array scans and candidate fetches
are far inside it. Hot "inline scan" used a temp-table join on rowid, which still walked the table; a 10k point-lookup would differ.

## Verdict for D-1023: PASS on correctness and latency, with two conditions, not a decision
Rests on: 0/89,010 round-trip mismatches; array-file scan of the full cold set p99 4.8 ms warm, 54 ms fresh-process (excl.
interpreter start) vs 250 ms; moments/fragment vectors identical wherever the text matches (zero near-misses).
Conditions the founder should see: (a) the archive is 1.36x larger than the rows it replaces, so the gain is only the hot file
shrinking, which this run did not measure; (b) folding moments into fragments (D-1022) must join on text, not on
`own_moment_ts` alone, or two thirds of exact joins pair different thoughts.

## What this does not show
- Conversion was run on a copy with Du stopped; no concurrent writes, no incremental runs, no interrupted-run recovery.
- The OS file cache was warm everywhere; a truly cold disk read (reboot, other load) was not measured (no admin flush).
- Recall quality (recall@k, float16/int8) not tested by ruling D-1026; light_events/shadow_events not checked (D-1025).
- Brute force only, random unit query vectors, not real recall queries; no ANN, no ranking by importance/recency.
- "Cold" is the sqlite flag at copy time; fragment_context/world_context/edges rows of cold fragments were not converted or sized.
- Peak memory is the process working set (psutil peak_wset); the array build holds both arrays (274 MB) in RAM.
- Model name `emb384_v1` is a placeholder label; the real model identity of the vectors was not checked.
- Large work copies (2.2 GB) were deleted after the run; rerun the scripts to regenerate.
