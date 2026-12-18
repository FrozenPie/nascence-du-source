# .jsondu Phase 0 and 0b: lab build report

**Plan:** [jsondu](../../staged/jsondu.md). **Spec:** [SPEC.md](SPEC.md). **Amendments:** [engineering amendments](../../reviews/jsondu_engineering_amendments_2026-11-20.md). **Ruling:** D-0905.
**Scope:** lab only. New files under `scripts/jsondu/` and `docs/lab/jsondu_phase0/`. No live store was written; the memory database was opened read-only; nothing from `core/`, `nodes/` or `lab_env` is imported.
**This file is generated** by `scripts/jsondu/write_report.py` from the lab volumes, `build_summary.json` and `measurements.json`. Every number below is computed, none is typed in.

## 1. What was built

| Piece | File |
|---|---|
| Journal writer and reader, checksum, manifest, current view, incremental run, undo | `scripts/jsondu/journal.py` |
| Validator (rules V01 to V13; derived values recomputed from their mappings) | `scripts/jsondu/validate.py` |
| Schema volume: types, relation types, tuple type, spaces, mappings, relation rules, catalogue | `scripts/jsondu/schema.py` |
| Tuple volume with content-hashed shared blocks | `scripts/jsondu/tuples.py` |
| Concepts, sound-string paths, measures, world-event patterns | `scripts/jsondu/extras.py` |
| Converters both ways: world file, memory database sample, tuple sample, script bracket | `scripts/jsondu/convert.py` |
| Column file for tuples | `scripts/jsondu/colfile.py` |
| SQLite projections | `scripts/jsondu/projection.py` |
| Query door: `get`, `around`, `evidence_for`, `what_changed`, `find_word`, `related`, `tuples_at`, `absent`, `stats`, `chain`; status and depth on every answer | `scripts/jsondu/door.py` |
| Tools: `inspect`, `validate`, `dump` | `scripts/jsondu/cli.py` |
| Lab build, measurements, this report | `build_phase0.py`, `measure.py`, `write_report.py` |
| Tests (one command) | `scripts/jsondu/run_phase0_tests.py`, `scripts/jsondu/tests/` |
| Specification, five layers | `docs/lab/jsondu_phase0/SPEC.md` |

Lab volumes (`docs/lab/jsondu_phase0/volumes/`), after 6 completed runs (last: `run-20261120T121908Z`):

| File | Bytes | Committed records |
|---|---|---|
| `world.jsondu` | 2146931 | 3818 |
| `memory.jsondu` | 23577492 | 5069 |
| `links.jsondu` | 20925 | 36 |
| `dynamics.jsondu` | 5271 | 14 |
| `schema.jsondu` | 51014 | 114 |
| `tuples.jsondu` | 11326641 | 11220 |
| `concepts.jsondu` | 1153144 | 390 |
| `results.jsondu` | 88495 | 41 |
| `tuples.jducol` | 389960 | column file |
| `tuples_body.jducol` | 3945 | column file |
| `tuples_objects.jducol` | 7377 | column file |
| `tuples_sample.jducol` | 349127 | column file |
| `tuples_scene.jducol` | 11960 | column file |
| `projection.sqlite` | 23592960 | rebuildable |

Current view: 20400 records, 14078 of them hidden from Du's side. By type: TUPLE 10000, EXPERIENCE 4000, rel 2150, OBSERVATION 1527, OBJECT 711, SCENE 683, OBJECTS_STATE 387, TABLET 331, EXTERNAL 163, BODY_STATE 149, bracket 52, member 52, PAYLOAD_TYPE 44, THEME 37, measure 19, REL_TYPE 18, SPACE 16, MAPPING 11, QUESTION 10, HYPOTHESIS 9, PROJECTION 8, pattern 7, CONCEPT 6, geom 5, REL_RULE 3, TUPLE_SAMPLE 1, TUPLE_TYPE 1.
Relations by type: OBSERVATION_OF/1 1527, DREAMT_FROM/1 356, PART_OF/1 126, RESOLVES/1 28, SUPPORTS/1 25, CORRESPONDENCE_WITH/1 19, WROTE_TO/1 17, UNSETTLED/1 14, KEPT_FROM/1 10, HYPOTHESIS_ABOUT/1 9, SUPERSEDES/1 6, SAME_IN/1 5, DISPUTED/1 5, RECEIVED_FROM/1 2, TRANSFORMED_INTO/1 1.

The lab folder holds 78819191 bytes in all. What each run wrote is listed in section 10; the incremental path (new, revised, tombstoned) has run on real data, not only on fixtures.

## 2. Examples from real rows

1. **The dandelion.** Hypothesis `hyp:inf_garden_plant_dandelion_b443_1794339815_4` ("salt water seeps up, perhaps stealing nitrogen from the soil right where the dandelion roots struggle"). Its three source-stated supporting observations are joined to it by `SUPPORTS` relations (`by: du`, tier `asserted`). A candidate bracket `br:script:time_word:inf_garden_plant_dandelion_b443_1794339815_4` (`by: script`, evidence "time window + word match", rule and source snapshot pinned) holds 22 members: the hypothesis, the 3 observations and **18 memory fragments** within 600 s that hold the word "dandelion" (12 before the hypothesis, 6 after). The brief expected about 13; the database has 18.
2. **A revised hypothesis.** The source does not revise an inference in place. It writes a new one and sets `superseded_by` on the old. 5 of 9 inferences are superseded; the dandelion has a chain of five. Each link is a `SUPERSEDES` relation and the old hypothesis has `claim_status: withdrawn` (the converter's reading of `superseded_by`).
3. **A fragment with existing edges.** `frag:77dea97a-ca1c-40a6-9e2c-fcac07a386a4` has 24 converted `memory_edges` rows (CORRESPONDENCE_WITH/1, DREAMT_FROM/1, WROTE_TO/1).
4. **A `part_of` membership group.** 45 brackets restate `part_of` rows; the largest is `br:part_of:dream:dream_1794750262` with 7 members (the whole and its fragments). Author `instrument`, status `established`, because the source states it.
5. **A tuple sample with spaces.** 10000 pinned rows of `geometry_tuples.jsonl` as one column file and one `TUPLE_SAMPLE/1` block (Phase 0), and as 10000 tuple records with shared blocks (Phase 0b, section 10). 16 `space` records now live in the schema volume. The source states no meaning, unit or metric for any axis, so those are null.

## 3. Size

| What | Source bytes | .jsondu bytes | Ratio |
|---|---|---|---|
| `world_substrate.json`, whole file (indented) | 1136082 | 2146931 | 1.890 |
| same, source re-written as compact JSON | 799996 | 2146931 | 2.684 |
| memory sample (4000 fragments, 554 edges), raw column values | 15221441 | 23382343 | 1.536 |
| same rows as compact JSON (blobs base64) | 20708574 | 23382343 | 1.129 |
| tuple sample, JSON lines vs column file | 13966494 | 349127 | 0.0250 |
| tuple sample, gzip of the JSON lines vs column file | 613880 | 349127 | 0.569 |

- The world volume is larger than its source because each observation and inference becomes its own record with author, visibility, source pointer and checksum, and each gets explicit relation records.
- In the memory sample 11315712 of 15221441 source bytes are the two embedding blobs (1,536 bytes each per row). They are carried as base64 in the journal, which is most of the growth. Moving them to a column file is the obvious next step and is not done here.
- The column file is zlib-compressed, so the fair comparison is the gzip row, not the raw one.
- The projection adds 23592960 bytes and can be deleted.

## 4. Latency against the 250 ms budget (D-0453)

200 calls per cell, arguments drawn from the real volumes. Milliseconds. `warm`: one door kept open. `cold conn`: a new door (new SQLite connection and file handles) per call. `cold process`: a new Python process per call, timed inside the child from before the jsondu modules are imported; the last column adds interpreter start. The operating system's file cache was not flushed (that needs administrator rights), so no cold-disk number is claimed.

| Reader | Question | warm p50 / p95 / p99 | cold conn p50 / p95 / p99 | cold process p50 / p95 / p99 | with interpreter start p50 / p99 | In budget |
|---|---|---|---|---|---|---|
| lab | `get` | 0.26 / 0.34 / 0.41 | 1.92 / 2.37 / 2.52 | 80.47 / 121.80 / 155.56 | 174 / 389 | yes |
| lab | `around` | 3.83 / 5.53 / 5.86 | 5.33 / 7.22 / 7.95 | 87.39 / 155.11 / 183.57 | 183 / 472 | yes |
| lab | `evidence_for` | 0.24 / 16.75 / 17.58 | 1.29 / 13.74 / 19.21 | 86.53 / 128.60 / 171.76 | 183 / 412 | yes |
| lab | `what_changed` | 1.95 / 7.09 / 10.12 | 3.52 / 8.66 / 12.44 | 141.28 / 210.95 / 237.29 | 316 / 549 | yes |
| lab | `find_word` | 6.79 / 10.51 / 11.69 | 9.10 / 13.05 / 14.21 | 119.93 / 183.77 / 207.80 | 253 / 489 | yes |
| lab | `absent` | 1.17 / 1.56 / 2.00 | 4.30 / 6.55 / 8.81 | 109.70 / 182.38 / 200.90 | 235 / 471 | yes |
| lab | `around.envelope` | 0.40 / 0.59 / 1.12 | 1.74 / 2.90 / 3.18 | 93.21 / 142.36 / 176.17 | 202 / 437 | yes |
| lab | `chain` | 6.78 / 10.49 / 12.21 | 9.53 / 13.58 / 14.12 | 105.14 / 184.94 / 217.50 | 232 / 491 | yes |
| lab | `get.envelope` | 0.20 / 0.41 / 0.81 | 1.69 / 3.68 / 4.40 | 111.16 / 177.92 / 214.49 | 247 / 482 | yes |
| lab | `get.full` | 0.74 / 1.17 / 1.31 | 2.99 / 5.03 / 8.20 | 105.45 / 178.13 / 208.95 | 238 / 523 | yes |
| lab | `related.same_in_scene` | 6.74 / 24.59 / 31.32 | 9.13 / 30.55 / 40.48 | 127.61 / 186.87 / 231.94 | 274 / 521 | yes |
| lab | `related.tuple_in_scene` | 5.09 / 17.52 / 26.20 | 6.45 / 21.93 / 28.86 | 88.13 / 114.57 / 127.91 | 183 / 261 | yes |
| lab | `related.within_seconds` | 2.90 / 3.59 / 3.82 | 4.13 / 5.00 / 5.29 | 83.20 / 95.52 / 111.58 | 174 / 231 | yes |
| lab | `stats` | 0.08 / 0.09 / 0.10 | 1.00 / 1.06 / 1.10 | 85.70 / 164.20 / 186.91 | 181 / 432 | yes |
| lab | `tuples_at` | 21.82 / 23.05 / 24.92 | 28.09 / 31.21 / 37.21 | 105.25 / 121.18 / 216.56 | 191 / 457 | yes |
| du | `get` | 0.27 / 0.35 / 0.40 | 1.72 / 3.40 / 3.81 | 80.18 / 115.10 / 129.27 | 170 / 273 | yes |
| du | `around` | 2.47 / 4.41 / 4.57 | 3.60 / 5.55 / 5.79 | 82.85 / 156.74 / 163.49 | 173 / 395 | yes |
| du | `evidence_for` | 0.15 / 0.23 / 2.95 | 1.21 / 1.48 / 4.45 | 82.17 / 91.46 / 97.65 | 176 / 212 | yes |
| du | `what_changed` | 2.56 / 6.96 / 7.55 | 3.76 / 8.90 / 9.77 | 100.03 / 111.91 / 116.42 | 217 / 264 | yes |
| du | `find_word` | 5.60 / 8.05 / 8.83 | 7.49 / 10.10 / 11.15 | 124.36 / 183.09 / 192.02 | 276 / 461 | yes |
| du | `around.envelope` | 0.44 / 0.69 / 1.08 | 1.69 / 3.40 / 3.82 | 113.95 / 182.13 / 206.76 | 267 / 549 | yes |
| du | `chain` | 8.26 / 14.28 / 17.26 | 11.72 / 22.08 / 28.20 | 125.36 / 187.01 / 205.46 | 285 / 486 | yes |
| du | `get.envelope` | 0.33 / 0.79 / 1.15 | 2.27 / 5.02 / 6.06 | 129.65 / 190.60 / 233.43 | 294 / 517 | yes |
| du | `related.within_seconds` | 3.67 / 8.26 / 9.28 | 5.06 / 10.26 / 11.07 | 125.28 / 187.42 / 235.06 | 279 / 532 | yes |

Worst p99 across every cell (interpreter start excluded): 237.29 ms. Cells over budget: 0 of 24. These volumes hold 20400 records; the numbers say nothing yet about a full-size memory volume.

## 5. Appended or rewritten: source inventory

| Source | How it is written | Evidence | What the journal can hold |
|---|---|---|---|
| `data/world_substrate.json` | Rewritten whole, in place | `core/world_substrate.py:243-250`: `_save()` dumps the whole cache to a `.tmp` file and replaces the file. Observed: 2 distinct file digests across 6 build runs; digest now equals the last build's | One version per converter run. Changes between runs are lost |
| `memory_fragments` (SQLite) | Rows inserted and updated in place | 41 matches of the text `UPDATE memory_fragments` in 14 files under `core/` (15 in `core/memory/store.py`); update and delete triggers exist on the table (`trg_pool_chg_upd`, `trg_pool_chg_del`). No `DELETE FROM memory_fragments` literal was found under `core/` (other folders not searched) | One version per run; an updated row shows as a `rev` |
| `memory_edges` (SQLite) | Rows inserted; `UNIQUE(src_kind, src_id, dst_kind, dst_id, edge_type)` | No `UPDATE` or `DELETE FROM memory_edges` literal found under `core/`. Not proof that rows never change | Probably all of it; to confirm |
| `data/geometry_tuples.jsonl` | Appended | `core/geometry_census.py:411` opens the log with mode `"a"`. Observed: file is now 266456620 bytes; the sampled bytes 252161907 to 266128401 still have the digest taken at build: True | All of it |
| `data/moments.jsonl` | Appended | `core/moment.py:130` opens the log with mode `"a"`. 703598581 bytes. Not converted | All of it |

How often each source changes was not measured: two runs minutes apart are not a rate. That measurement is still owed before a Phase 1 schedule is set.

## 6. Where the real data differed from the plan

- **Observation ids are not unique.** 5 rows in `world_substrate.json` repeat an `observation_id` already used on the same object (the id is the object plus the whole-second timestamp, and two looks fell in one second). The converter gives the second row `~2`. A hypothesis that cites such an id is ambiguous; none does today.
- **An object mixes hidden truth and surface.** `core/object_graph.py:32-34` forbids Du's side from reading `causal_state`, `physical_state` and `causal_history`; the same object also holds `name`, `location` and `object_class`. Phase 0 hides the whole `OBJECT` block (`by: world`). So Du's side can reach observations and hypotheses but has no record for the thing they are about, and the two relations that point at the object are hidden too.
- **Revision is a new id, not a new revision.** `superseded_by` links two different `inference_id`s. The `rev` record is therefore exercised by converter re-runs and fixtures, not by this source.
- **Hypotheses carry no usable grading.** All 9 have confidence [0.3] and outcome ['UNOBSERVED']. They come in 4 different key sets (`intervention_test` and `superseded_by` are optional).
- **Few objects have any history.** 711 objects; 75 have observations, 4 have inferences.
- **More fragments than expected for the dandelion:** 18, not about 13.
- **`memory_fragments` has 29 columns,** two of them 1,536-byte embedding blobs. `temp` has a third value, `hidden` (0 rows in the sample), which the converter keeps lab-only as a precaution.
- **`memory_edges` mostly points outside the fragment table.** Converted edges name 5 stub kinds (dream 122, frontier 4, keepsake 10, person 3, shadow_event 24). Those endpoints are written as `EXTERNAL/1` stubs so no reference dangles; their own stores were not converted.
- **`derived_from` holds placeholder text in places.** The first two non-empty values read were `["shadow-event-1", "shadow-event-2"]` and `["frag-id-1", "frag-id-2", "frag-id-3"]`. It was left in `body` and not turned into relations.
- **A "newest N" sample drifts.** On the second Phase 0 run, rows that fell out of the sample were tombstoned though the source had deleted nothing. Phase 0b pins the sample (section 10.1), so this no longer happens.
- **`moments.jsonl` is 703 MB,** several times the sizes quoted in code comments.

## 7. Questions answerable in `.jsondu` and not in the sources today

- *What was Du writing in memory around the time he formed this hypothesis?* The world file and the memory database share no key, and `memory_edges` has no endpoint kind for an observation, inference or object. Here: `evidence_for(hypothesis, 2)`.
- *Which hypotheses does this observation support?* The source lists support only inside the inference. Relations are walked both ways.
- *What replaced this hypothesis, and what did it replace?* The source points only from old to new.
- *What lies within ten minutes of this moment, across stores?* `around()` returns observations, hypotheses, fragments and edges in one answer.
- *Who says these two things are linked: Du, an instrument, or a script's guess?* Every relation and bracket carries author, status and tier.
- *What changed since the last run?* `what_changed()`. The world file keeps no history at all.
- *Is this store whole?* The manifest's counts, sequence ranges and digests catch a blank or cut file (the F-5128 case).
- *What may Du's side read?* A field on every record, checked by the validator and the door, instead of a rule in a code comment.

## 8. Skipped, and why

- A binary journal and hand-written indexes: ruled out by D-0905.
- Phase 0 skipped `pattern`, `geom`, `measure`, concepts and mappings; Phase 0b built them from real rows where rows exist (section 10.4) and lists what it still skipped in section 10.6.
- Full conversion of the memory database: 4000 of 190,626 fragments and 554 of 28,161 edges (row counts read on 2026-11-20) were converted, to keep the lab folder small.
- `geometry_tuples.jsonl` beyond its last 10000 rows, and all of `moments.jsonl` (inventory only).
- Cold-disk latency: needs administrator rights to flush the file cache.
- Tools to compare two snapshots and to explain why a query returned nothing: possible from the journal, not built.
- How often each source changes (section 5).

## 9. Open questions this build raises

- Should an object be split into a surface block Du may read (name, place, class) and a hidden truth block? Until then Du's side has no entity record.
- Which `memory_edges` types may Du's side read? The converter treats `resolves` and `t4_crossing_evidence` as judge or gauge output and keeps them lab-only; the other nine types are readable. That is the converter's reading, not a ruling.
- Is `superseded_by` rightly read as `claim_status: withdrawn`?
- Are fragments with `temp = hidden` readable by Du's side?
- Where should embeddings live: in the journal as base64 (now), or in a column file beside it?

## 10. Phase 0b (J-4553, J-4558): what was added

Scope: amendments sec 5, 5b, 5d, 5e, 5f. Same rules as Phase 0: lab only, sources read-only, standard library only. New modules: `schema.py`, `tuples.py`, `extras.py`, `report_0b.py`; `journal.py`, `validate.py`, `convert.py`, `projection.py`, `door.py`, `colfile.py`, `build_phase0.py`, `measure.py` extended. New tests: `tests/test_phase0b.py`.

Runs so far, each with what it wrote:

| Run | new | rev | tombstone | unchanged |
|---|---|---|---|---|
| `run-20261120T094607Z` | 8618 | 0 | 0 | 0 |
| `run-20261120T095040Z` | 3 | 1 | 3 | 8614 |
| `run-20261120T113435Z` | 11363 | 216 | 4 | 8398 |
| `run-20261120T114127Z` | 0 | 5 | 0 | 19972 |
| `run-20261120T114648Z` | 416 | 0 | 0 | 19977 |
| `run-20261120T121908Z` | 7 | 44 | 0 | 20349 |

All 11747 records in the four new volumes (`schema`, `tuples`, `concepts`, `results`) are hidden from Du's side (11747 of 11747). That is the converter's choice, made because a tuple row carries gauge readings beside Du's own thought; see the open questions.

### 10.1 Tier 1: a stable sample, the schema volume, nulls that say why

- **Fixed sample.** `sample_pin.json` holds 4000 fragment ids and the tuple log's bytes 252161907 to 266128401 (the rows already in the lab volumes at run run-20261120T095040Z). A re-run compares the same rows, so a tombstone now means the source dropped a row. The test converts the live sources twice in a row and requires zero tombstones and zero revisions when the source fingerprints are equal.
- **Schema volume:** 111 ordinary records: MAPPING/1 11, PAYLOAD_TYPE/1 44, PROJECTION/1 8, QUESTION/1 10, REL_RULE/1 3, REL_TYPE/1 18, SPACE/1 16, TUPLE_TYPE/1 1. The validator reads payload types and relation types from these records; a type the code has never heard of validates once its `PAYLOAD_TYPE` record is appended.
- **Relation types** state inverse, whether they chain, and a tier ceiling. Validator rule V13 refuses a chain a type forbids. Real row: 1 derived `SUPERSEDES` relation listing a chain of 4 stored links (the dandelion). Only SUPERSEDES and SUPPORTS have a stated basis; the other types' chaining is the converter's reading.
- **Spaces:** 16 records (the 12-space roster of `core/mapping_census.py:45-46`, plus standpoint, sound, affect, body). A closed domain is declared for affect_quadrant, fire, place, standpoint, tension_bin, weather. No list is declared in the code for book, cat_activity, cat_location, cat_mood, garden_bed, listening_piece, sound_sig, so those are recorded as open and the absence question answers `insufficient` for them.
- **Empty values say why** (`null_why`, per field, only where the source's code tells): `cat_at` does_not_apply in 14 tuples; `sun` does_not_apply in 3989 tuples; `sun_az` does_not_apply in 3989 tuples. Nulls the source gives no reason for carry no entry and read as `unknown`: `body` 251, `cat_ref` 8312, `shore_find` 14, `unresolved` 6380.

### 10.2 Tier 2: the tuple volume

10000 tuples as their own records, pointing at 683 scene blocks, 387 object-state blocks and 149 body-state blocks. A block's id is the hash of its content; it names no other record.

| Form of the same 10000 rows | Bytes | Of the source lines |
|---|---|---|
| source JSON lines | 13966494 | 1.000 |
| journal, nothing shared (computed, not written) | 15951131 | 1.142 |
| journal with shared blocks (`tuples.jsondu`) | 11326641 | 0.811 |
| gzip of the source lines | 613880 | 0.044 |
| column file, whole rows (`tuples_sample.jducol`) | 349127 | 0.025 |
| column files with shared blocks (`tuples.jducol` 389960, `tuples_body.jducol` 3945, `tuples_objects.jducol` 7377, `tuples_scene.jducol` 11960) | 413242 | 0.030 |

Shared blocks cut the journal to 71% of its unshared size. In the column file they do the opposite (118% of the whole-row file): its per-column dictionaries had already stored each repeated value once, and the three id columns are new bytes.

Time to answer, full source rows returned, milliseconds p50 / p95 / p99. each call opens its files afresh in one process; the operating system's cache is warm. A column file has no row access: finding the rows reads one column, returning them decodes all.

| Question | Mean rows | (a) column files | (b) gzip'd JSON lines | (c) journal + projection | Routes agree |
|---|---|---|---|---|---|
| every tuple in one scene | 57.9 | 123.6 / 231.5 / 326.9 | 182.4 / 256.5 / 264.4 | 5.5 / 16.5 / 19.1 | True |
| one tuple by id | 1.0 | 99.6 / 127.4 / 151.3 | 6.4 / 11.6 / 15.2 | 1.0 / 1.2 / 1.4 | True |
| one place's tuples | 2500.0 | 138.2 / 157.9 / 178.6 | 189.4 / 223.8 / 236.5 | 494.3 / 578.6 / 707.0 | True |

The door itself is bounded at 200 rows a call: `tuples_at(place)` at full depth returns its first 200 rows in 29.9 / 32.7 / 35.1 ms. Reading every tuple of a place is a bulk read, and for a bulk read the column file wins; for one scene or one tuple the journal with its index wins.

**Mappings.** 11 `mapping` records, each with inputs, rule, version, source line and a conservation contract (bounded_error, exact, many_to_one). The validator recomputed 80000 stored values:

| Mapping | Contract | agree | contradict | unsettled |
|---|---|---|---|---|
| `map:at_garden` | many_to_one | 10000 | 0 | 0 |
| `map:at_shore` | many_to_one | 10000 | 0 | 0 |
| `map:at_study` | many_to_one | 10000 | 0 | 0 |
| `map:at_wood` | many_to_one | 10000 | 0 | 0 |
| `map:cat_at` | exact | 10000 | 0 | 0 |
| `map:n_sounds` | many_to_one | 10000 | 0 | 0 |
| `map:n_spaces` | many_to_one | 10000 | 0 | 0 |
| `map:tide_word` | bounded_error | 9986 | 0 | 14 |

14 findings, each written as a relation by `script` with an obstruction body and never repaired. The three binned spaces (`tension_bin`, `affect_quadrant`, `sound_sig`) have mapping records but no stored value in the tuple to check.

**Absence** (reader `lab` only): standpoint: 21 of 35 declared values have no tuple; place: 0 of 4 declared values have no tuple; weather: 3 of 7 declared values have no tuple (steady rain, wind and rain, thunderstorm); fire: 2 of 3 declared values have no tuple (burning, embers).

### 10.3 Tier 3: the door

- **Status on every answer:** `unique`, `multiple`, `partial`, `inconsistent`, `insufficient`. A duplicate observation id answers `inconsistent` to `lab` and returns its obstruction; to `du`, who cannot read script findings, the same id answers `unique`. Hidden and nonexistent both give `insufficient` to `du`.
- **Depth of read:** `id`, `envelope`, `body`, `full`. The first two are answered from the projection: the test deletes every volume file and they still answer, while `body` answers `partial` and names the missing volume. `full` expands a tuple's shared blocks back into the source row.
- **Needs from the catalogue:** each `QUESTION` record lists its projections and volumes. The door opens a volume only when a result row lives in it. With the tuple volume deleted, `get` on a hypothesis is unaffected and opens only `world`; `tuples_at` answers `partial`. A line that fails its checksum makes that volume `damaged` for the door and the answer `partial`.
- **Chained questions:** up to 4 steps, 20 ids carried between steps, each step an ordinary bounded question with visibility applied inside it. The plan (what each step needs) is read from the catalogue and shown to `lab` only.
- **Relation rules:** `tuple_in_scene`, `same_in_scene`, `within_seconds` are `REL_RULE` records evaluated by the door. No tuple-to-scene relation line is stored (10000 tuples, 0 lines).
- **Sameness in a named respect:** 5 stored `SAME_IN` relations for the duplicate observation ids (respect: observation_id, exact). Their rows disagree in `timestamp`; that is written as 5 `DISPUTED` relations with the two values side by side. Tuples sharing a scene are `SAME_IN` by rule, respect: scene.
- **Statistics view** (lab only, version 1, rebuilt with the projection). For the tuple volume: 683 scenes, 52 of them with one tuple, the largest with 180; distinct values per scene field: cat_at 18, fire 1, light_band 4, moon 6, place 4, smells 7, sounds 217, standpoint 13, tide 4, weather 4, weather_dir 4.
- **Two routes:** on 400 sampled ids the test compares `get` as lab, `get` as du and the envelope with the record folded from a full scan of the journal, and one-hop evidence with a scan of the relation records.
- **What the leak test caught while this was built:** a du-side `related` answer named the rule by its record id (`relrule:within_seconds`), and that record is hidden. The du-side link now carries the rule's plain name.

### 10.4 Tier 4: the remaining record kinds, real rows only

- **`concept`:** 6 concepts from `symbol_centroids` (bridge, fire, knot, mirror, star, stillness), each with its label, a footprint pointer to its centroid, and a bracket of its manifestations (331 `symbol_tablets` rows in all). 37 themes from `memory_themes`, each with `scale: theme` and the 151 epoch ids it was built from (a many-to-one reduction; the epochs are not converted). All three tables export exactly.
- **`geom`:** 5 sound-string paths in `space:sound` (hedgehog_snuffle, morepork_call, possum_rasp, waves_on_shingle), 905 points, from the pinned tail of `data/sound_strings_shadow.jsonl`. Each says how it was constructed and what it preserves.
- **`measure`:** 19 records parsed at build time from `docs/plans/udms_du_capability_trials.md` and `docs/lab/geometric_perturbation_sweep_2026-10-31.md`. Verdicts as the converter reads them (the documents' own words are kept beside each):

| Measure | Method (document's title) | Document's words | Read as | Line |
|---|---|---|---|---|
| `perturbation_sweep:arousal` | geometric perturbation sweep, bars fixed in advance | **label** | null | 142 |
| `perturbation_sweep:cat_at` | geometric perturbation sweep, bars fixed in advance | **label** | null | 140 |
| `perturbation_sweep:daylight` | geometric perturbation sweep, bars fixed in advance | **label** (`partial` under clock control) | null | 145 |
| `perturbation_sweep:fire` | geometric perturbation sweep, bars fixed in advance | **label** | null | 139 |
| `perturbation_sweep:overall` | geometric perturbation sweep, bars fixed in advance | All ten experienced coordinates come out as LABELS under the bar the sheet fixed in advance. None is a coordin | null | 132 |
| `perturbation_sweep:place` | geometric perturbation sweep, bars fixed in advance | **label** | null | 136 |
| `perturbation_sweep:season` | geometric perturbation sweep, bars fixed in advance | **label (time-proxy)** | null | 144 |
| `perturbation_sweep:tod` | geometric perturbation sweep, bars fixed in advance | **label (time-proxy)** | null | 143 |
| `perturbation_sweep:valence` | geometric perturbation sweep, bars fixed in advance | **label (closest to passing: `partial`)** | null | 141 |
| `perturbation_sweep:warmth` | geometric perturbation sweep, bars fixed in advance | **label** | null | 138 |
| `perturbation_sweep:weather` | geometric perturbation sweep, bars fixed in advance | **label** | null | 137 |
| `udms_trial:1` | Stall-cascade early warning on LLM telemetry | NOT HELPFUL on the post-D-0057 fabric (D-0143 open: retire vs re-register with a per-model stall definition) | null | 46 |
| `udms_trial:2` | Prediction-miss error taxonomy | NOT HELPFUL (weekly split too volatile) | null | 47 |
| `udms_trial:3` | Intrinsic dimension of Du's state → `geometry_tuple_index` | BAR MET (its "drift" alarm resolved to an instrumentation bug, F-0419) | holds | 47 |
| `udms_trial:4` | Longitudinal Betti numbers on the concept graph | BAR MET (a real, separate, lower-priority open question) | holds | 48 |
| `udms_trial:5` | Turning-angle rumination metric → `cognitive_geometry` | tooling fixed, label-validation method needs founder input (J-0330) | None | 48 |
| `udms_trial:6` | Koopman/DMD mood forecasting | NOT HELPFUL (persistence beats every forecaster tested) | null | 49 |
| `udms_trial:7` | Eval harness + baseline suite (the enabler — run FIRST) | DONE (the enabler harness | None | 50 |
| `udms_trial:8` | Conformal / adaptive threshold calibration | NOT HELPFUL (a genuine null result) | null | 50 |

- **`pattern`:** 7 rows of `data/world_substrate_events.jsonl` (the whole file) as role patterns: event ['storm_impact'], receiver (a world object record, resolved for 7 of 7), outcome. Author `world`, hidden.
- **Scales:** 45 `part_of` brackets carry `scale: episode`; themes carry `scale: theme`. No chapter source was converted.

### 10.5 What the real data surprised us with (Phase 0b)

- **Sharing helps the journal and hurts the column file.** 11326641 bytes shared against 15951131 unshared in the journal; 413242 against 349127 in the column files.
- **The index is not always the fast route.** One place's tuples (mean 2500.0 rows): column files p50 138 ms, journal and projection p50 494 ms. One scene (mean 57.9 rows): 124 ms against 5 ms the other way.
- **Standpoint is not cleanly nested in place.** `at_the_door` belongs to both study and garden (`core/locomotion.py:85`), so the domain is declared as (place, standpoint) pairs.
- **Most of the declared world is unvisited in this sample.** 21 of 35 (place, standpoint) pairs and 3 of 7 declared weathers have no tuple; `fire` takes 1 value(s) in 10000 tuples.
- **The declared weather list is not the whole domain.** `core/sensorium.py:43` lists seven weathers; `snow` is assigned at `core/sensorium.py:241` and priced in `core/light.py:30`. The space record keeps the declared seven and says so.
- **Seven derived fields are exact; the tide word cannot always be settled.** 0 contradictions in 80000 recomputed values. 14 tuples have a `tide_level` exactly on a threshold, where the stored (rounded) level does not say which word is right; recorded as `UNSETTLED`, not as an error.
- **The tuple row has optional keys.** Missing in some rows: `stamp` in 3893, `weather_dir` in 9.
- **The duplicate observation ids are not duplicates.** All 5 pairs share an id and differ in `timestamp`.
- **`symbol_centroids.sample_count` is not the number of tablets on file.** bridge 117 against 41 rows; fire 489 against 85 rows; knot 114 against 43 rows; mirror 124 against 49 rows; star 154 against 54 rows; stillness 266 against 59 rows. The centroid was built from more samples than `symbol_tablets` now holds, or counts something else; the tables do not say.
- **"All eight trials have a verdict" is not what the summary says.** `udms_trial:5`, `udms_trial:7` carry no verdict word ("tooling fixed, label-validation method needs founder input (J-0330)"; "DONE (the enabler harness"). They are stored with no verdict, not guessed.
- **The F-2017 ribbon was never saved.** Its outputs were scratch files. The only persisted geometry in the sound space is the per-sound string log, which is what the `geom` records are built from.
- **The world's own event log is tiny and one-sided.** 7 rows, event types ['storm_impact'], 2 distinct objects. It names what happened to what, not a source, carrier or medium.
- **No world object exists for the cat or the book.** A tuple member cannot point at a record for them; the tuple type says so.
- **Moving a record between volumes needs an order.** The four Phase 0 spaces moved from `dynamics` to `schema`. The current view folds volumes in manifest order, so a move must go to a later volume.

### 10.6 Skipped in Phase 0b, and why

- The F-2017 ribbon and the mix cross-section as `geom`: no persisted rows.
- A role pattern with source, carrier, medium and receiver: no log holds those roles. The seven world event rows were converted instead and are labelled for what they are.
- `assess` records: no source row is an assessment of a claim. The kind stays reserved.
- A chapter scale: no chapter source converted.
- Per-field reasons for nulls in the world file and the memory database: the sources give none. A null without an entry reads as `unknown`; writing `unknown` on every field was judged noise.
- A field holding a range or a set of alternatives (5e item 8): no source row gives one.
- `SAME_IN` for near-duplicate thoughts (5e item 1): needs a similarity rule and a null; not built.
- The overlap check between a fragment's place, its tuple and its episode bracket (5d item 7): the stores share no key that joins a fragment to a tuple.
- One object as an identity block plus sections (5e item 3): the founder's call (J-4554).
- A chained question run in two orders: only equality with running the steps by hand is tested.
- Checking the binned spaces' values: they are computed by the census, not stored in the tuple.
- Word search over tuple thoughts: the text index covers the Phase 0 body keys only.
- Tuples and schema readable by Du: everything new is `lab`. Whether Du's side may read his own tuple thoughts and affect is a founder ruling.
- Full conversion of the memory database and of the tuple log, cold-disk timing: as in Phase 0.

## 11. How to re-run

```
python scripts/jsondu/build_phase0.py        # convert (read-only sources) into docs/lab/jsondu_phase0/volumes
python scripts/jsondu/run_phase0_tests.py    # Phase 0 and 0b: one PASS/FAIL line per test, exit 1 on any failure
python scripts/jsondu/measure.py             # sizes and latency -> measurements.json
python scripts/jsondu/write_report.py        # this file
python scripts/jsondu/cli.py validate | inspect ID [--reader du] | dump VOLUME [--out FILE]
```
