# DuX1 source stores: change rate (J-4742, 2026-12-02)

Read-only, Du down. The job asked for interval sampling over several days with Du running. Most of it can be read
from timestamps already in the stores, so that part is done here. Script: `scripts/measure_dux1_source_change_rate.py`
(no `core` import; SQLite `mode=ro`; .jsonl files streamed; nothing under `data/` written). Window: the 30 days to
2026-12-02 (28 days had any rows). "Active hour" = a clock hour with at least one row in `moments.jsonl`: 435 in the
window, so Du ran about 15.5 h per active day.

## Rates

| Store | Class | Size now | Rows now | Per active day (median / max) | Per active hour |
|---|---|---|---|---|---|
| `moments.jsonl` | appended | 759 MB | 83,580 | 761 / 1,573 rows; 7.0 / 14.3 MB | 52 rows, 474 KB |
| `geometry_tuples.jsonl` | appended | 291 MB | 219,825 | 2,233 / 4,256 rows; 3.1 / 5.8 MB | 133 rows, 183 KB |
| `memory_fragments` | mutable rows | (DB 1.58 GB) | 203,519 | 1,650 / 3,444 new rows | 106 rows |
| `memory_edges` | insert-only (measured) | | 29,859 | 183 / 504 new rows | 13.7 rows |
| `world_substrate.json` | rewritten whole | 1.19 MB | 729 objects, 1,618 observations | 11 / 64 new observations | about 1 |

The last seven active days ran below the 30-day median (moments 296 to 761 a day), matching the restarts and crashes
of that week.

## Append-only and in-place change

- `moments.jsonl`: the 11-22 and 11-30 gzip backups (720 MB, 750 MB) are byte-identical prefixes of the live file.
  Timestamps never go backwards. Append-only confirmed; a tail read is safe.
- `geometry_tuples.jsonl`: timestamps never go backwards, 1 row of 219,825 has no leading `ts`. The 11-30 `.bak` is
  not a prefix of the live file: the NUL fix that day rewrote it. Append-only in normal running, rewritten once by a
  repair script; the converter needs a size-shrank or prefix-hash guard, not only an offset.
- `memory_edges`: against the 2026-11-02 backup DB (22,724 edges), 0 deleted and 0 changed in 30 days; 7,135 added.
  No `created` is NULL.
- `memory_fragments`: against the same backup (159,811 rows), 433 rows are gone 30 days later (about 14 a day:
  deleted or re-stamped) and 44,141 are new. `memory_pool_changes.max_seq` is 3,461,872 against 203,519 rows, so
  writes that touch the pool columns (layer, cold, temp, chapter_id, embedding, timestamp) far outnumber inserts.
  The table carries no time and the backup predates it, so this is a total, not a rate.
- `world_substrate.json`: objects 538 (10-18 copies) to 729 in 45 days, about 4 a day; no object id from the 10-18
  copies is missing. Every write replaces the 1.2 MB file.

## UPDATE / DELETE outside core/

Grep of `nodes scripts tests`: no `UPDATE memory_edges` anywhere; `DELETE FROM memory_edges` only in
`scripts/autobio_recall_probe.py:721`; `DELETE FROM memory_fragments` only in test and one-off scripts
(`scripts/_test_*.py`, `seed_memory.py:180`, `phaseB_invitro.py:55`, `phaseB_recompute_ai_importance.py:89`,
`_clean_test_fragments.py:17`, `autobio_recall_probe.py:723`, `study_note_reread_test.py:107`,
`test_night_dormant.py:166`, `dux1/j5198_hot_shrink.py:120`). None in `nodes/`.

## For the Phase 1 schedule (sec 6c)

A nightly or on-sleep run has to carry about 760 moments (7 MB), 2,200 tuples (3 MB), 1,650 fragments and 180 edges
on a median day; twice that on a heavy day. The three appended or insert-only sources can be read from a tail mark.
`world_substrate.json` is small enough to read whole each run. `memory_fragments` is the only one that needs a
change feed (`memory_pool_changes.seq`) or a full read.

## What still needs Du running

1. The in-place update rate of `memory_fragments`: sample `MAX(seq)` of `memory_pool_changes` at intervals. Columns
   outside the trigger (relevance, importance, replay_count) are not visible to it at all.
2. How often `world_substrate.json` is rewritten (mtime sampling); the file records content times, not write times.
3. Whether the 433 missing fragments were deleted or re-stamped (needs ids from the backup; a heavier read).

Raw numbers (scratch, regenerate with the script):
`C:\Users\USER\AppData\Local\Temp\claude\ed09728051a08a29\dbad8745-f43a-40b1-acd8-cf7700977b38\scratchpad\dux1_source_change_rate.json`
