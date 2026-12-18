# J-5207 - why data/embedding_matrix.npz disagrees with memory_fragments.embedding (F-6063)

Read-only analysis. Du was down (data/nascence.log ends "Nascence shutting down." 2026-11-30 12:43:47). The DB, its WAL and the npz were
copied to the scratchpad; the trail replay ran under `lab_env.isolate(db='empty', allow_contention=True)` with `core` imported first.
Live canary (size + mtime of data/embedding_matrix.npz and data/nascence.log) was identical before and after. Nothing in data/ was written, no code changed.
Scripts and counts (no rows): `docs/lab/J-5207_data/` (`stale_stats.py`, `stale_counts.json`, `stale_ids.txt`, `trail_replay.py`, `trail_replay_results.json`, `served_touch.py`).

## Answer

The cache is stale because `core/associative_recall.py::_refresh` never re-reads an embedding it already holds, and the J-5113 reading repair
rewrote 61,741 DB embeddings in place on 2026-11-28 without telling it.

1. `_refresh` (associative_recall.py:83-133) loads the persisted matrix, treats every id already in it as final ("an embedding never changes once
   written", docstring line 84-85), decodes only ids missing from the cache, and re-queries only the cheap metadata (importance, cold, chapter). A
   rewritten vector is never noticed. The cache is saved back every refresh (line 126, `_save_persisted`), so the stale vectors are re-persisted forever.
2. The writer for 37,104 of 38,265 (97.0%): `docs/lab/J-5113_data/apply_repair.py` (apply.log: "DONE changed 61741 ... 1142s", 2026-11-28 13:55 NZ).
   It re-divided reading pieces at sentence ends and ran `UPDATE memory_fragments SET content=?, content_hash=?, embedding=? WHERE ... origin='reading'`.
   It did NOT update `timestamp`. All 37,104 stale reading ids are in `data/memory/backups/J-5113_undo.jsonl` (62,253 ids; every undo id is in the cache;
   25,149 of them are not stale because the piece text moved too little to drop below cos 0.99).
3. The other 1,161 stale (3.0%): 1,083 `action/procedural` rolling activity summaries (`core/activity_memory.py:139-148` rewrites content+embedding+timestamp
   in place each time an action repeats), 42 `study/semantic`, 36 `standing_insight/self` (in-place rewriters of the same family, `core/refinery.py:448-458`
   is the likely one; not individually proven). These are the ongoing, per-day leak: the same bug without the bulk event.
4. Not the cause: `migrate_embedder` (its snapshot-restore predates the cache; all stale ids are accounted for by 1-3), a model mismatch (no stale id is outside
   those writers), or a failed save (the npz was saved 2026-11-30 12:24, after the repair).
   Stale cosine to the true DB vector: min 0.31, p10 0.86, median 0.946, p90 0.983 (it is a "re-divided piece", so mostly mildly off, a tail badly off).
   Stale share of the cache: 38,265 / 199,037 = 19.2%.

## Does live recall score with the stale vector?

Yes. `recall_trail` (associative_recall.py:157-228), and the other five callers of `_matrix()` (lines 264, 406, 523, 670, 822, 986, 1078), take
`M = c["M"]` straight from the persisted cache for the seed scores (`M @ qv`) and every hop (`M @ M[node]`). The DB vector is never consulted.
The other recall path, `store.retrieve`, validates its in-process matrix by `timestamp` (store.py:1411-1415) and builds fresh each boot, so it sees the new
vectors on restart. That check would also have missed the repair (timestamp unchanged) inside a running process, but Du was restarted.

## How many top-15 trails touch them?

Replay of the real `recall_trail(recency=False)` on the snapshot, stale M versus a fresh M (same ids, vectors re-read from the DB), CEILING=15.
Queries are PROXIES (a stored fragment vector, not a real query; the shadow logs keep no trail ids and 90-char query text), so read these as
a magnitude, not a rate. 200 queries, seed 5207.

| query set | trails with at least one stale id | mean stale ids per trail | trails identical stale vs fresh | mean overlap of ~13-14 items |
|---|---|---|---|---|
| 120 mixed (lived, action, research, study, session_summary, dream, gist) | 51 (42%) | 0.72 | 72 (60%) | 12.3 |
| 80 reading-fragment queries | 50 (62%) | 1.68 | 18 (22%) | 12.4 |

Real traffic: `data/recall_served_log.jsonl` events since the repair (11-28 09:24 UTC to 11-29 23:11 UTC): 109 served sets, 49 (45%) contain at least one stale id,
90 of 3,166 served fragments (2.8%). So the effect is real but modest: a trail typically differs from the fresh-vector trail by about 1-2 of ~13 items.

## Caveats

- Proxy queries; the "fresh" arm uses the DB vectors of the cached ids only (no new ids), which isolates the staleness effect.
- Whether the new, better re-divided piece vectors would recall better is a separate question; this only measures the divergence.
- Item 3's `refinery` attribution for the 78 study/standing_insight rows is inferred.

## Follow-ups (spawned as jobs; no code changed here)

- Fix the cache invalidation (needs the founder's go: `_refresh` is core recall): compare a cheap per-row signature (content_hash or timestamp+length) and
  re-decode on mismatch, and make bulk repair scripts bump `timestamp` or call a documented cache-bust. One-time remedy now: delete data/embedding_matrix.npz
  while Du is down (it rebuilds from the DB) or re-decode the 38,265 ids.
- After the cache is rebuilt, re-read the recall shadow instruments (J-5200 stage runs used this cache) since they were measured on stale vectors for readings.
