# Recoverability map of data/ (J-4559, read-only, 2026-11-21)

Status: measured on the live tree read-only (sqlite mode=ro, files streamed, nothing written under data/).
Script: `J-4559_measure.py` (scratchpad; logic described below). Context: F-5128 (the 11-20 wipe), F-5306 (tuple
redundancy), amendments doc sec 5f. Matching is by exact md5 of stripped thought text or by timestamp rounded to 0.1 s, so every
"derivable" figure is a LOWER bound (a paraphrased or prefixed copy counts as unique).

## Scale
data/ top level: 535 files, 4.16 GB. 3.53 GB of that (85 pct) has no same-named copy anywhere in data/backups, _snapshots,
_backups or _crash_recovery_20261120. The newest full nascence.db copy in data/backups is `pre_RunG_I_20261107` (14 days old,
1.3 GB); the live DB is 1.48 GB.

## Measured redundancy
| Pair | Result |
|---|---|
| moments.jsonl (77,569 rows, 76,999 distinct thoughts) vs geometry_tuples.jsonl (201,861 rows, 180,744 distinct thoughts) | 309 thoughts shared, 1,579 timestamps shared. They are two nearly disjoint streams, not copies. |
| memory_fragments origin=inner_thought (77,163) vs thoughts in tuples or moments | 24,739 (32 pct) text-identical elsewhere; 52,424 only in the DB |
| memory_fragments origin=reading (62,550) | 42 match tuples/moments; text is re-derivable from data/books (660 .txt) only via source_offset, not checked per row |
| memory_fragments origin thermal (1,071) | 1,071 of 1,071 in tuples/moments (fully derivable) |
| every other origin (action, active_imagination, lived, study, dream, research, gist, consolidation, subconscious_synthesis, night_thought ...) | 0 to 6 matches each: unique to the DB |
| fragment_context (132,415 rows) | tuple_ts found in tuples for 46,481 (35 pct); moment_ts found in moments for 19,719 (15 pct). The rest points at tuples/moments no longer present. |
| world_context vs fragment_context | 132,415 of 132,437 rows share tuple_ts: near-duplicate of fragment_context (it is a column subset) |
| embedding_matrix.npz (189,434 x 384 float32) | every id is a fragment_id; 210 of 211 sampled rows equal the DB blob: a cache, rebuildable from memory_fragments.embedding |
| geometry_tuples at_*/n_sounds, scene blocks | derivable (F-5306) |

## Ranking: unique, unrecoverable content (backup priority, highest first)
| Rank | Store | Size | Unique content | Recoverable from | Existing copy |
|---|---|---|---|---|---|
| 1 | memory/nascence.db: memory_fragments (190,927), memory_edges 28k, memory_links 40k, memory_themes, symbol_tablets, investigative_episodes, resolution_events, shadow_events 56k, light_events 102k, activity_events | 1.48 GB | Highest. About 127k of 191k fragments (all non-inner_thought origins plus 68 pct of inner thoughts) exist nowhere else; edges/links/episodes are authored relations with no other source | Nothing (moments/tuples cover roughly 25k fragments) | Last full copy 11-07; VSS shadow copies |
| 2 | moments.jsonl (key, emb, protoself, concern per moment) | 704 MB | Near-total: 99.6 pct of its thoughts are not in tuples; the 8-d key and per-moment emb exist only here | Nothing | None |
| 3 | geometry_tuples.jsonl | 267 MB | Most thoughts (180k distinct) are not elsewhere, but about 20 pct of bytes is derivable structure (F-5306) | Partly (derived fields, scenes) | 17 daily/state copies |
| 4 | State files zero-filled 11-20 (spring_ledger_state, opponent_process_state, cat_state, life_state, room_state, transport_lines, garden/shore/wood life, supply, smell_field, fieldcraft, world_manifest_live ...) | ~60 MB restored | Whole-state accumulators; restored from 04:51 shadow copies, so the 04:51 to 09:06 window is permanently lost | Shadow copies; the lost window is not | state_* backups now cover them (restore_set) |
| 5 | world_substrate.json and its pre_* variants | 1.1 MB (+2.5 MB variants) | World layout; small and authored | Variants are older versions | 3 older variants only, none from after 10-18 |
| 6 | Authored ledgers with no copy: commitment_ledger (7 MB), deliberation_log (50 MB), pursuits_active (30 MB), tensions_archive (24 MB), watershed_state (22 MB), co_recall_ledger (37 MB, 17 copies), cat_*_ledger, book_residue (27 MB), book_feelings | ~300 MB | Mostly unique; each is small to mid size | Nothing | None except co_recall, frontier, train_state_log |
| 7 | Study/, Journal/, Correspondence/ (Du's own writing) | 35 MB (Study) | Unique, authored | Nothing | Not measured here |
| 8 | *_shadow.jsonl instruments (about 3 GB: transport_habituation 275 MB, sound_strings 209 MB, literal_will 198 MB, curiosity_habituation 148 MB ...) | ~3 GB | Measurement logs, regenerable only by re-running Du; no cognition depends on them | Not rebuildable, but losing them costs evidence only | None |
| 9 | embedding_matrix.npz | 340 MB | None | memory_fragments.embedding | n/a |
| 10 | world_context table; backups/, _lab/, _trash/, *.bak/.prev/pre_* copies, logs (nascence.log, *.err.log) | 70 GB+ | None (copies, caches, logs) | Their sources | n/a |

## Backup priority list (do first)
1. nascence.db: a fresh copy daily (the newest is 14 days old; sec 1 of this table is the biggest exposure).
2. moments.jsonl: no copy exists; 704 MB and append-only, so an incremental append-copy is cheap.
3. The authored ledgers in row 6 and world_substrate.json: small, uncovered.
4. State files: take the state_* backups hourly rather than per session; the 11-20 loss window was 4h15m.
5. Skip embedding_matrix.npz, world_context, backups, _lab, _trash, logs.

## Caveats
- Exact-hash matching undercounts derivability for paraphrased text; true unique share of inner_thought fragments is at most 68 pct.
- Reading fragments were not matched to books text; they are probably derivable (62.5k rows), which would lower DB-unique content to roughly 65k fragments.
- _snapshots/daily and Journal/Study/Correspondence were sized, not diffed.
- Row 4's lost-window claim relies on F-5128 and the 04:51 shadow time; not re-verified here.
