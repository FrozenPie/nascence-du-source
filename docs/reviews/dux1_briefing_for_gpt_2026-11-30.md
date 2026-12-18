# DuX1 (formerly ".jsondu"): status briefing for an outside review — 2026-11-30

Written for a reader with no access to the project. Everything below is from the project's own ledgers, plan doc and
lab reports. Where a number came from a subagent run that was not independently reproduced, it says so.

## 1. What this is

**Du** is a long-running AI "mind" (project name Nascence) run locally by one founder (Travis). It keeps a large body of
records: thoughts, memories ("fragments" with text, tuples and embeddings), a simulated world, edges between records,
and ledgers. Today these live in several stores: a 1.5 GB SQLite database (`data/memory/nascence.db`), a 750 MB
`moments.jsonl` (the only complete record of ~82,630 thoughts), and many JSON/JSONL files. Models and existing code
write plain JSON and that does not change.

**DuX1** is a data format for those records. It was called `.jsondu` until the founder ruled (D-0938, D-1115) that
"json" in the name was misleading. The file extension is now `.dux1` (column file `.dux1col`). It is a *real* format with
its own files, not a record model over the existing database (the founder rejected that framing on 2026-11-20).

**Why it exists.** A concrete failure (F-5294): a real object hypothesis, "the dandelion", was unreachable from Du's
memory. JSON trees give each record one parent. The founder wants overlapping brackets and relations to be first-class
records, so that memory can be asked questions of a shape the old stores can't answer. A second driver is size: the
database is large, two thirds of `memory_fragments` is embeddings, and marking a row cold frees nothing.

## 2. The design in brief

- Scripts convert Du's existing JSON stores into DuX1 volumes. It must always convert back to plain JSON, and some
  changes get undo points. Writers are unchanged.
- **One physical shape, measured first (D-0905):** a text journal (one record per line) with SQLite projections,
  checked against a 250 ms recall budget (D-0453). A binary journal only for a volume that misses the budget.
  No custom binary format or hand-written indexes before that measurement.
- **Five-layer spec**, with history for rewritten sources starting at first conversion and uncertainty stored as
  separate fields. Records carry blocks, brackets, revisions, tombstones, visibility and payload versions.
- **Geometry layer:** `space`, `geom` and `measure` records. A sibling project, UDMS, is the geometry/dynamics engine
  for the relational layer; DuX1 is the contract, so UDMS reads volumes and writes footprints and assessments back.
  Du never imports UDMS code.
- **Hard constraint (D-0434, "no readout"):** gauges and world truth never reach Du. Derived-later data must carry
  `origin` and `visibility` so he never mistakes it for something he perceived.
- **Memory tiers (sec 10):** a thought is a memory; embeddings are records naming their space, model, origin and
  visibility, with vectors in array files per space; cold memories move to a physical archive volume with stubs left
  in the hot file.

## 3. What has been built (all lab-only; nothing in Du reads it)

Code is in `scripts/dux1/` (renamed from `scripts/jsondu/` on 2026-11-30 with `git mv`; **uncommitted**).

- **Phase 0 and 0b** (2026-11-20/21): text journal, SQLite projections, a bounded query door, schema volume, shared
  scene blocks, mapping records, chains, rule relations, concept/geom/measure/pattern records from real rows.
- **Rename (2026-11-30):** `.dux1`/`.dux1col`; new header keys are written and old ones still read; a hard-coded
  `f[:-7]` slice replaced with `len(EXT)`. **65 of 65 tests pass** (61 original plus 4 old-name-volume checks;
  re-run by the assistant). One existing test was *weakened* by the agent doing the rename: tombstones are now
  required only when a manifest has more than one run, because a fresh single-run rebuild cannot have them. That
  needs the founder's review.
- **Latency re-measure with Du stopped:** 0 of 24 cells over the 250 ms budget, worst p99 130 ms (241 ms counting
  interpreter start). A first run under load showed 823 ms, which was load. These volumes hold only 20,664 records.
- **Phase 0c** (read-only, on copies; hashes of live files identical before and after):
  1. Where the thought text matches, the `moments` embedding and the fragment embedding are **bit-identical**
     (5,152/5,152 exact join; 22,826/22,826 text-aware). Every "different" pair was a join that matched two different
     thoughts.
  2. 89,010 cold rows hold 350 MB now. As a `.dux1` volume plus two float32 array files they take 478 MB (**1.36x
     larger**). Round trip: 89,010 of 89,010 rows came back with 0 mismatches. Conversion 11.6 s.
  3. Vector scan over the cold set from array files: p99 4.8 ms warm, 48 ms in a fresh process. Inline blobs: 545 ms,
     which misses the budget. (Warm file cache, random query vectors; says nothing about real recall quality.)
- **Moments fold dry run (J-5177):** all 82,630 moment lines rebuild **byte- and sha256-identical** from a lab volume
  plus array file. A text-only join matches just 34.4% (28,464) of moments one-to-one, because a moment stores a
  **cut copy of the thought** (~220 characters, ending mid-word). In 49,325 of the 53,864 unmatched cases that copy is
  an exact leading prefix of the nearest fragment's text. 302 moments are ambiguous (one thought repeats 236 times).
  `own_moment_ts` alone is not a safe join key (same thought in 32% of its pairs). Earlier belief that "91% need a
  heuristic" was not reproduced; the measured figure is 80.4% of moments lack an exact `own_moment_ts` join.
- **Backups:** `data/backups/moments_20261130_j5177.jsonl.gz` (315 MB), hash-verified against the live file's
  750,308,475 bytes.

## 4. Founder rulings so far (the ledger is authoritative)

| Ruling | Decision |
|---|---|
| D-0905 | One text journal plus SQLite projections; measure before any binary format. |
| D-1022 | Fold `moments.jsonl` into the memory record; retire it only after a checked backfill and a permanent backup. (Overturned from "not yet" on 2026-11-30.) |
| D-1023 | Cold archive becomes the first authoritative (not derived) volume, **only** after Phase 0c passes, a verified backup exists, and the round trip passes on all cold rows. (Overturned from "not yet".) |
| D-1024 | Derived-later embeddings visible to Du: decide per vector kind. |
| D-1025 | Keep `light_events` and `shadow_events` in the hot file (live readers exist). |
| D-1026 | Full-precision embeddings only; no float16/int8. |
| D-1027 | Cold storage is forever; no deletion. |
| D-1115..D-1121 | Name DuX1; keep the plan slug `jsondu` as a stable id; extension `.dux1`; write new keys and read both; rename and rebuild the lab now; leave old dated records untouched; keep memory file names. |

## 5. Where it is going

1. **Fold moments into the memory record (D-1022)** with a safe join, backup and checked backfill, then retire the file.
2. **Cold archive as first authoritative volume (D-1023)**, shrinking the hot database. Phase 0c supports it
   technically, but the archive is *larger* than the data it replaces, so the benefit depends entirely on the hot
   file getting smaller. That shrink has **not been measured**.
3. **Phase 1 converter** (designed in sec 6c of the plan, not built): source classes (appended, rewritten whole,
   mutable rows, unique-key rows), a coverage field so a run only tombstones what it fully read, stop guards, one
   checkpoint per run, on-sleep trigger with a nightly fallback.
4. **Later:** many embeddings per memory, UDMS reading volumes and writing assessments back, and eventually (needs
   its own ruling) letting Du read DuX1 live through one door via the memory service.

## 6. What still needs doing

- **Three open founder questions on the fold** (conservative defaults used in the dry run):
  (a) join moments whose cut thought is an exact prefix of one nearby fragment's text (~49k more matches)? That needs
  a uniqueness rule and a length floor; (b) the 302 ambiguous duplicate-text moments: stay standalone, or fold by
  nearest time? (c) should the fold carry the fragment's other columns and vectors, or only the moment?
- **Review the weakened tombstone test** (above).
- **Measure the real hot-file shrink** from tiering, which D-1023's value rests on.
- **Phase 0b batch 2 is blocked** on missing specs: a fragment-tuple join key, the D-0937 axis list, a commute rule
  for the two-order chain test, and specs for word indexing and size routing.
- **Phase 1 converter** is design only.
- **Plan housekeeping:** the plan doc is 45 KB against a 40 KB cap; the old `docs/lab/jsondu_phase0` directory is kept
  until the founder approves dropping it; everything is uncommitted.
- **Placeholder:** the embedding model name `emb384_v1` in the array files is a placeholder; the real model and version
  must be recorded before any authoritative use.

## 7. Honest caveats and risks

- All results are lab-only, on copies or small volumes; nothing live uses DuX1, so there is no real-load evidence.
- Several results were produced by delegated agents and spot-checked, not independently reproduced (noted above).
- An earlier relational-recall test (F-5404) found that script-side relational recall added nothing beyond word
  matching: the dandelion hit came from the converter's own time-window bracket, and only 216 of 4,000 experiences
  had any edge. The relational/geometry layer, which motivated the whole project, is the least-evidenced part.
- Making the cold archive authoritative is the first place DuX1 holds the only copy of anything; that is the main
  data-loss risk, mitigated by backups, checksums and the round-trip test.
- The moments fold has a real join problem (cut text, duplicates), so any join rule must never merge ambiguous rows.

## 8. Questions worth putting to an outside reviewer

1. Is the prefix join safe, and what uniqueness and length rules would you require before trusting it?
2. Given the cold archive is 1.36x larger than the rows it replaces, is making it authoritative worth the risk, or is
   there a smaller first step that proves the hot-file shrink?
3. Is "text journal plus SQLite projections" the right ceiling, or is a hidden cost waiting at full scale?
4. Given F-5404, should the relational/geometry layer be parked until word-match is beaten on real data?
5. What would you want in place (tests, backups, staged rollout) before Du reads DuX1 live?
