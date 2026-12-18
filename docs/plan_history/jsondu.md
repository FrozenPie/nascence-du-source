# jsondu — folded history


---

# History folded on 2026-11-30 from `docs\staged\jsondu.md` (hand fold, D-1136 size cap; verbatim, original order)

_Every J-/F-/D- id below is the canonical record; this file is the prose that once sat in the plan doc. Derived timeline: `plan_ledger.py jsondu`._

## Current State — dated bullets 2026-11-20 .. 2026-11-30 (older than the three notes kept live)
- **2026-11-30**: GPT review of the validity results (2026-11-30), accepted refinements: (1) J-5183 stays valid as an account of that experiment; its relational-retrieval conclusion is now qualified by the data and conversion findings, not overturned. (2) Fix order and criteria: import memory_links preserving its own semantics, direction and provenance (do not flatten into one edge type); conservative part_of backfill only where the source unambiguously establishes it, marked with its origin; convert dream_log bodies with identity, scene order, narrative, provenance and a round-trip test; correspondence exchange ids only where the source supports them, never from timestamps or text similarity; ordinary-thought edges are a design decision, with four distinct states (no relationship, not recorded, in another store, cannot be determined). (3) Before any retrieval re-test, produce a conversion completeness report (J-new). (4) Synthetic test shows conditional capability only; wants several seeds and densities later. (5) No proposed repair is approved or applied; relational advantage still unproven. (6) Storage-format results are independent and keep moving.
- **2026-11-30**: Validity jobs reported 2026-11-30 (F-6037 synthetic, F-6040 edge coverage, trace finding, corrections F-6039 and F-6041). Synthetic data: routes retrieve links where a path survives (HS .84, HV 1.00, CO .40) and fail only where no path exists, so the dream failures look like data, not machinery; bridge no better than diffusion; equal-weight fusion hurts. Real data: only 24.0% of 200,715 fragments have any edge; the DuX1 converter reads memory_edges only and drops 42,685 memory_links rows; no writer links ordinary thoughts or readings; 992 of 2,982 dream scenes lack part_of; dream bodies convert to id-only stubs; correspondence has no thread id in the source; fully-edged-only test gives the same conclusion; surviving hypothesis gain equals the time window. Proposed fixes (not applied): converter reads memory_links; backfill part_of from the dream id and scene prefix; convert dream_log bodies; decide whether ordinary thoughts get edges; give correspondence an exchange id. Next: decide which fixes to apply, then re-run the held-out test.

- **2026-11-30** (F-6036): GPT validity review of J-5183 (2026-11-30) taken in: the result shows the relational advantage is unproven, not that the layer is useless; text labels cannot show object or dream identity; controls were unreliable (54 of 94 candidates yes-labelled); graph edge coverage is very sparse (F-5404: 216 of 4,000). Note: J-5178 already used stored edges as ground truth with a similar result. Queued: end-to-end trace plus answer-leakage check, synthetic known-structure test, edge-coverage causes plus fully-edged-only test. The format claims (round trip, cold archive, latency) are independent of this. Do not change retrieval code or DuX1 architecture until these report.
- **2026-11-30** (F-6025): Two jobs closed 2026-11-30. J-5178 (F-6025, docs/lab/dux1_J-5178_REPORT.md): 54 frozen held-out questions, labels set by Claude rules from stored edges (not a human), Du's recall skipped. Relational routes do NOT beat word match on word-answerable questions (R@10 0.50 vs 0.58); on relationship-only questions fusion beats word match (+0.28, CI 0.11-0.49) but the one real graph-route gain is hypothesis-to-observation, and it comes from the time window not the graph; 16 of 46 questions the routes hurt; controls abstain 8/8. J-5179 (docs/reviews/dux1_format_comparison.md): five additive spec changes, each with a test: (1) state fsync order segment, closing checkpoint, directory; (2) header format_version plus requires list; (3) embedding records add normalised, metric, generated_at, src, and array headers dtype/dimension/rows; (4) write the canonical checksum rule or adopt RFC 8785; (5) field ids in the schema volume, never reused. None changes D-0905. GPT claims about XTDB 2.x log and Lance vector-index metadata unverified. Not yet applied to the spec.

- **2026-11-30**: Correction to the previous note: the three fold rulings are D-1122 (prefix join: candidate only), D-1123 (302 ambiguous stay standalone), D-1124 (moment only first); the ids D-1128..D-1130 in that note were wrong. Queued jobs: J-5178 (relational-retrieval experiment), J-5179 (Lance/XTDB reading).
- **2026-11-30**: GPT external review 2026-11-30 (two replies) taken in. Founder answered the fold questions: D-1128..D-1130 style rulings (prefix = candidate only; 302 ambiguous standalone; moment only first). Spec additions to make: (1) write the LOGICAL record model and PHYSICAL encoding as two specs (D-0905 already separates them in spirit); (2) every embedding record carries model, version, dimension, normalisation, distance metric, generated time, source id (emb384_v1 is a placeholder); (3) gates before cold archive authoritative: measured hot-file shrink, restore time, crash-recovery test, weakened tombstone test reviewed. Queued: held-out relational-retrieval experiment and a bounded Lance/XTDB reading job. Held back: GPT's full five-project study before Phase 1 (conflicts with D-0905 measure-first). GPT's claims about Lance/Iceberg/XTDB/RocksDB are unverified.

- **2026-11-30** (F-6021): Phase 0c DONE (J-4905, F-6021, report docs/lab/dux1_phase0c_REPORT.md; read-only on copies, live data hash-identical before/after, run with Du stopped). (1) Where thought text matches, moments.emb and fragment embedding are bit-identical (5,152/5,152 exact join; 22,826/22,826 text-aware); only 19.6% of moments join exactly (not 91%); own_moment_ts matches the same thought in 32% of pairs, so the D-1022 fold must join on text. (2) 89,010 cold rows hold 350 MB now; .dux1 volume + 2 array files = 478 MB (1.36x larger); round trip 89,010/89,010, 0 mismatches. (3) Array scan p99 4.8 ms warm, 48 ms fresh process vs 250 ms budget; inline blobs 545 ms miss it. Evidence supports D-1023 (PASS); the ruling is the founders. Caveats: warm cache, random query vectors, hot-file shrink not measured, emb384_v1 is a placeholder name, live DB is data/memory/nascence.db. DuX1 lab rename (J-5175) closed; code is scripts/dux1, uncommitted.
- **2026-11-30**: DuX1 rename rulings (2026-11-30 chat; D-1116..D-1121, scoping doc docs/reviews/duX1_rename_scope_J-5174.md). Slug jsondu kept as stable id, title/card line become 'DuX1 (formerly .jsondu)'. Extension .dux1 (column file .dux1col, was .jducol). Write new header keys/via strings, read old and new for one release; replace f[:-7] with len(EXT). Rename lab code and rebuild volumes now, before Phase 0c (J-4905); keep old dir until verified. Old dated reviews/handoffs untouched. Memory file names kept. Backup J-5173 done (moments_20261130.jsonl.gz, hash verified). Nothing renamed yet.

- **2026-11-30**: Founder rulings on the memory-tier questions (2026-11-30 chat; ledger D-1022..D-1027, D-1115). Q1 D-1022 YES: fold moments.jsonl into the memory record; refresh the 11-22 backup first, retire only after a checked backfill (Phase 0c not required first). Q2 D-1023 YES, conditional: cold archive is the first authoritative volume only after Phase 0c passes, a verified backup exists, and round-trip passes on all ~88k cold rows. Q3 D-1024 per vector kind. Q4 D-1025 keep light_events/shadow_events hot (live readers). Q5 D-1026 full precision only, so Phase 0c float16/int8 measurements are moot. Q6 D-1027 cold is forever. Name D-1115: DuX1 (not yet applied in docs/code). Nothing built.
- **2026-11-30** (F-5736): J-4734 (2026-11-30): rechecked Phase 0b batch-2 items; all still blocked (no fragment-tuple join key, D-0937 axis list unspecified, no commute rule for two-order chain test, no spec for word-indexing or size routing). Nothing built; job released needing input.

- **2026-11-22** (F-5588): Memory tiers folded in as sec 10 (I-0205): thoughts as memories, multi-embedding records, physical cold tier; embedding inventory done; needs founder rulings Q1-Q6 in docs/reviews/jsondu_memory_tiers_2026-11-22.md; plan is over its size cap.
- **2026-11-21** (F-5531): UDMS internal space inventory done (J-4732, F-5531): UDMS has no registry; 4 live spaces, 6 research/sidecar, 1 unbuilt, mapped to space/geom/measure with 6 contract asks. See docs/reviews/udms_internal_space_inventory_J-4732.md. Sec 3.6 'owed' item is closed; Phase 0 space volume should add source_of_axes and measure inputs_window/fit_id.

- **2026-11-21**: Phase 1 converter design written as jsondu.md sec 6c. Source classes (appended, rewritten whole, mutable rows, unique-key rows), coverage field (tail/full/pinned) so a run tombstones only what it fully read, stop guards, one checkpoint per run, on-sleep trigger with nightly fallback. Unmeasured: per-source change rate, full-conversion cost, edges update/delete outside core/. Founder questions: derived-volume folder, full reads while Du awake.
- **2026-11-21** (F-5404): J-4566 / F-5404: script-side recall routes tested on the Phase 0 volumes (6 cases, key frozen first). Relational diffusion and bridge found nothing independent: the dandelion hit is the converter's own time_window_word_match bracket, 0/18 without script edges, and 216 of 4000 experiences have any edge. Temporal and query-by-example semantic reach thoughts without the word at the cost of topic-adjacent extras; word match was never beaten. Du's existing recall not run. Code at branch jobrun/J-4566 commit 14b02a1e. REPORT.md could not be written (subagent report-file block); content is in the job result.

- **2026-11-21**: Phase 0b BUILT in the lab (J-4553, J-4558 done): 61/61 tests on re-run; schema volume, shared scene blocks, mapping records, answer status, depth, partial answers, chains, rule relations, concept/geom/measure/pattern from real rows. Small reads are fastest through the index (1-6 ms), bulk reads through the column file. Still lab only; nothing in Du reads it.
- **2026-11-21**: UMIS 'living substrate' brainstorm read against this plan (T-0165, I-0186): the data model is already here; new parts are script-side recall routes, owning vs derived views, bulk fields, mount flags and volume headers. Binary draft stays parked under D-0905. Lab test of the recall routes queued as J-4566 (dandelion case as answer key); nothing built.

- **2026-11-20**: Design additions from two GPT 'Polyspace' pastes are in the amendments doc sec 5c-5e (I-0183, I-0184, F-5306): shared scene blocks, mapping records for derived fields, tuple types, nested spaces with domains, projection catalogue, overlap checks, sameness in a stated respect, relation types as records, schema volume. Queued with Phase 0b as J-4558.
- **2026-11-20**: Phase 0 BUILT (J-4544 done; F-5304 verified, F-5305): scripts/jsondu/ and docs/lab/jsondu_phase0/ (SPEC.md, REPORT.md). 31/31 tests pass on re-run; all named questions inside the 250 ms budget (worst p99 230.8 ms cold process, warm p99 under 12 ms), so D-0905's defeater is not triggered. Lab only; nothing in Du reads it.

- **2026-11-20**: D-0905 ruled by the founder: one physical shape, measured first (text journal plus SQLite projections); binary only for a volume that misses the recall budget. Sec 8 question 4 is answered; sec 3.7's 'both shapes' proposal is superseded.
- **2026-11-20**: GPT engineering review taken point by point in docs/reviews/jsondu_engineering_amendments_2026-11-20.md (sec 9 points to it). Main changes: five-layer spec; history for rewritten sources begins at first conversion; uncertainty split into separate fields; all-volume run manifest; leak, damage, meaning and evolution tests; Claude now recommends one physical shape measured first (sec 8 q4, founder's call). GPT round 4 (six questions) is sec 3.8.

- **2026-11-20**: Perplexity review and founder's 'brand new format, not like JSON' exploration folded in as sec 3.7 (T-0163, I-0181): record model unchanged; framed binary journal, declared rebuildable projections per question family, bounded query door; JSON as export. Round-1 additions adopted (seq, run manifest, tombstones, visibility field, payload versions, undo by seq range, damage and meaning tests). Sec 8 question 4 added.
- **2026-11-20**: GPT round 3 folded in as sec 3.6 (space, geom, measure records; typed times). Phase 0 (J-4544) should add one space volume: the 12-space roster plus sound, and the F-2017 ribbon as a geom example. UDMS internal space inventory is owed before it is wired to the contract.

- **2026-11-20**: Founder in chat: design the format so Du can use it live eventually, if useful. Added sec 6b (permanent ids, indexed single-record reads, author/status separation, one door via memory service, one writer per volume). Live use still needs a ruling (Phases 3 and 4).
- **2026-11-20**: Founder in chat: UDMS itself is the geometry engine for the relational layer (sec 3.5 rewritten). .jsondu is the contract: UDMS reads .jsondu volumes and writes footprints, candidates and assess records back; Du never imports UDMS code. Question 1 of J-4546 is answered; question 2 (role source for thought-side analogy) is still open.

- **2026-11-20**: Plan staged from I-0178 after the founder's direction above. No code, no data touched.

## 6c. Phase 1 design: the scheduled converter (J-4731, design only; Du down, nothing wired)

**Inputs settled first.** (1) Which source is appended and which is rewritten: lab REPORT sec 5 (code lines read
2026-11-21; moments.jsonl 708,058,985 B and geometry_tuples.jsonl 268,194,085 B on disk now; `memory_fragments`
191,569 rows and `memory_edges` 28,291 rows now). (2) The pinned-sample lesson (REPORT sec 6 and 10.1, F-5362):
a run that compares a drifting "newest N" sample tombstones rows the source never deleted. A tombstone may mean
only "the source dropped a row", never "the run did not look at it".

**Four source classes, one rule each.**

| Class | Sources | Run reads | Absent row means | History kept |
|---|---|---|---|---|
| Appended log | `geometry_tuples.jsonl`, `moments.jsonl` | bytes from the stored cursor to end of file | nothing (an append log cannot drop a row) | all of it |
| Rewritten whole | `world_substrate.json` | whole file, only if its digest changed | tombstone only on a full read that parsed cleanly | one version per run |
| Mutable rows | `memory_fragments` | read-only connection; row hash per id | tombstone only if the run's coverage is `full` and the id is gone | one version per run |
| Unique-key rows | `memory_edges` | rows with rowid above the cursor, plus a row-hash check | as `memory_fragments`; to confirm no code updates edges | all inserts; edits as one version per run |

**Coverage is declared, and it limits what a run may conclude.** Every source in a run records `coverage`:
`tail` (appended log, cursor to end), `full` (every row/key read) or `pinned` (a fixed id set or byte range).
Tombstones are allowed only for `full`, or for a `pinned` id looked up by key. "Newest N" is not a coverage
value and is refused by the converter. This is the pinned-sample lesson turned into a field the validator can check.

**Guards that make a run stop instead of writing something false.**
- Appended log: before reading the tail, re-digest the last window the previous checkpoint recorded (Phase 0
  already did this by hand: sampled bytes unchanged, True). A mismatch or a file shorter than the cursor means the
  file was rewritten or truncated; the run records the source as `needs_review`, converts nothing from it, writes
  no tombstone.
- Rewritten whole: the file must parse and be non-empty. The 2026-11-20 crash zero-filled 19 whole-file JSON
  states (F-5128); a zero-filled or unparseable source aborts that source's step, it does not read as "every object
  deleted".
- Row count drop above a set fraction between runs (suggested start: any fall; the rate is unmeasured) blocks
  tombstones for that source until a person looks.
- Every run ends with the round-trip test on a sample of what it wrote (sec 5); a failing source is quarantined
  as a unit and the previous checkpoint stays current.

**Checkpoint and crash safety.** One checkpoint line per run, written last, naming for each source: cursor or
digest, coverage, counts (new, rev, tombstone, unchanged), and the converter version. Volumes are appended to a
run's own segment and flushed before the checkpoint line. A segment with no closing checkpoint is incomplete: the
next run reads from the last complete checkpoint and marks the orphan range quarantined (sec 4), never
deleted. Undo is the sec 4 quarantine of one run's range, one unit per run.

**Who runs it and when.** A separate script, outside Du's process, read-only on every source (SQLite opened
`mode=ro`), one converter process per volume (lock file; everything else reads, sec 7). Trigger: on entering sleep
(Sleep as a Mode, so the sources are least busy), with a nightly timer as the fallback if no sleep happened that
day. It writes to a derived-volume folder, never to a source path. Nothing in Du reads it (Phase 3 is a founder
ruling). Phase 1 cannot be wired until Du is up and the folder is chosen (open questions below).

**What is not measured, so nothing here is a setting yet.**
1. Change rate per source. REPORT sec 5: two runs minutes apart are not a rate. For the rewritten and mutable
   classes the schedule IS the history resolution (sec 4 amendment), so the interval cannot be chosen until
   this is measured. Needs Du running; a lab cron logging size, mtime, digest and row count per source for several
   days is enough.
2. Full-conversion cost of `memory_fragments` (191,569 rows with 1,536-byte embedding blobs) and `moments.jsonl`
   (708 MB). Phase 0 measured a 4,000-row sample only. The tail class stays cheap; the `full` class may not fit
   a sleep window.
3. Whether any code updates or deletes `memory_edges` or deletes `memory_fragments` rows outside `core/`
   (REPORT sec 5 searched `core/` only).
4. Size ratio of a full volume against its source (sec 7 risk: moments).

**Founder questions this raises (not decided here).** Where derived volumes live (a `data/` subfolder is a
live-tree path; the backup and crash tooling must know whether it is derived and rebuildable); and whether a
`full` read of `memory_fragments` should ever run while Du is awake.
