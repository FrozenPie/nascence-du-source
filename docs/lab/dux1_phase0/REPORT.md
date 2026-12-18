# DuX1 (formerly .jsondu) Phase 0 and 0b: lab build report

**Plan:** [jsondu](../../staged/jsondu.md). **Spec:** [SPEC.md](SPEC.md). **Amendments:** [engineering amendments](../../reviews/jsondu_engineering_amendments_2026-11-20.md). **Ruling:** D-0905.
**Scope:** lab only. New files under `scripts/dux1/` and `docs/lab/dux1_phase0/`. No live store was written; the memory database was opened read-only; nothing from `core/`, `nodes/` or `lab_env` is imported.
**This file is generated** by `scripts/dux1/write_report.py` from the lab volumes, `build_summary.json` and `measurements.json`. Every number below is computed, none is typed in.

## 1. What was built

| Piece | File |
|---|---|
| Journal writer and reader, checksum, manifest, current view, incremental run, undo | `scripts/dux1/journal.py` |
| Validator (rules V01 to V13; derived values recomputed from their mappings) | `scripts/dux1/validate.py` |
| Schema volume: types, relation types, tuple type, spaces, mappings, relation rules, catalogue | `scripts/dux1/schema.py` |
| Tuple volume with content-hashed shared blocks | `scripts/dux1/tuples.py` |
| Concepts, sound-string paths, measures, world-event patterns | `scripts/dux1/extras.py` |
| Converters both ways: world file, memory database sample, tuple sample, script bracket | `scripts/dux1/convert.py` |
| Column file for tuples | `scripts/dux1/colfile.py` |
| SQLite projections | `scripts/dux1/projection.py` |
| Query door: `get`, `around`, `evidence_for`, `what_changed`, `find_word`, `related`, `tuples_at`, `absent`, `stats`, `chain`; status and depth on every answer | `scripts/dux1/door.py` |
| Tools: `inspect`, `validate`, `dump` | `scripts/dux1/cli.py` |
| Lab build, measurements, this report | `build_phase0.py`, `measure.py`, `write_report.py` |
| Tests (one command) | `scripts/dux1/run_phase0_tests.py`, `scripts/dux1/tests/` |
| Specification, five layers | `docs/lab/dux1_phase0/SPEC.md` |

Lab volumes (`docs/lab/dux1_phase0/volumes/`), after 1 completed runs (last: `run-20261129T213142Z`):

| File | Bytes | Committed records |
|---|---|---|
| `world.dux1` | 2213020 | 3952 |
| `memory.dux1` | 22492885 | 4880 |
| `links.dux1` | 17213 | 28 |
| `dynamics.dux1` | 747 | 2 |
| `schema.dux1` | 45790 | 112 |
| `tuples.dux1` | 11304201 | 11220 |
| `concepts.dux1` | 1330098 | 446 |
| `results.dux1` | 80095 | 32 |
| `tuples.dux1col` | 389962 | column file |
| `tuples_body.dux1col` | 3947 | column file |
| `tuples_objects.dux1col` | 7379 | column file |
| `tuples_sample.dux1col` | 349129 | column file |
| `tuples_scene.dux1col` | 11962 | column file |
| `projection.sqlite` | 22642688 | rebuildable |

Current view: 20664 records, 14235 of them hidden from Du's side. By type: TUPLE 10000, EXPERIENCE 4000, rel 2251, OBSERVATION 1587, OBJECT 729, SCENE 683, OBJECTS_STATE 387, TABLET 384, EXTERNAL 189, BODY_STATE 149, bracket 52, member 52, PAYLOAD_TYPE 44, THEME 43, measure 19, REL_TYPE 18, SPACE 16, MAPPING 11, QUESTION 10, HYPOTHESIS 9, PROJECTION 8, pattern 7, CONCEPT 6, geom 5, REL_RULE 3, TUPLE_SAMPLE 1, TUPLE_TYPE 1.
Relations by type: OBSERVATION_OF/1 1587, DREAMT_FROM/1 386, PART_OF/1 126, RESOLVES/1 38, SUPPORTS/1 25, CORRESPONDENCE_WITH/1 19, WROTE_TO/1 17, UNSETTLED/1 14, KEPT_FROM/1 11, HYPOTHESIS_ABOUT/1 9, SUPERSEDES/1 6, SAME_IN/1 5, DISPUTED/1 5, RECEIVED_FROM/1 2, TRANSFORMED_INTO/1 1.

The lab folder holds 77458384 bytes in all. What each run wrote is listed in section 10; the incremental path (new, revised, tombstoned) has run on real data, not only on fixtures.

## 2. Examples from real rows

1. **The dandelion.** Hypothesis `hyp:inf_garden_plant_dandelion_b443_1794339815_4` ("salt water seeps up, perhaps stealing nitrogen from the soil right where the dandelion roots struggle"). Its three source-stated supporting observations are joined to it by `SUPPORTS` relations (`by: du`, tier `asserted`). A candidate bracket `br:script:time_word:inf_garden_plant_dandelion_b443_1794339815_4` (`by: script`, evidence "time window + word match", rule and source snapshot pinned) holds 22 members: the hypothesis, the 3 observations and **18 memory fragments** within 600 s that hold the word "dandelion" (12 before the hypothesis, 6 after). The brief expected about 13; the database has 18.
2. **A revised hypothesis.** The source does not revise an inference in place. It writes a new one and sets `superseded_by` on the old. 5 of 9 inferences are superseded; the dandelion has a chain of five. Each link is a `SUPERSEDES` relation and the old hypothesis has `claim_status: withdrawn` (the converter's reading of `superseded_by`).
3. **A fragment with existing edges.** `frag:68cafff0-b07b-4b06-9672-e242df90b3d4` has 26 converted `memory_edges` rows (CORRESPONDENCE_WITH/1, DREAMT_FROM/1, WROTE_TO/1).
4. **A `part_of` membership group.** 45 brackets restate `part_of` rows; the largest is `br:part_of:dream:dream_1794750262` with 7 members (the whole and its fragments). Author `instrument`, status `established`, because the source states it.
5. **A tuple sample with spaces.** 10000 pinned rows of `geometry_tuples.jsonl` as one column file and one `TUPLE_SAMPLE/1` block (Phase 0), and as 10000 tuple records with shared blocks (Phase 0b, section 10). 16 `space` records now live in the schema volume. The source states no meaning, unit or metric for any axis, so those are null.

## 3. Size

| What | Source bytes | DuX1 bytes | Ratio |
|---|---|---|---|
| `world_substrate.json`, whole file (indented) | 1173888 | 2213020 | 1.885 |
| same, source re-written as compact JSON | 825823 | 2213020 | 2.680 |
| memory sample (4000 fragments, 600 edges), raw column values | 15276633 | 22492885 | 1.472 |
| same rows as compact JSON (blobs base64) | 20768602 | 22492885 | 1.083 |
| tuple sample, JSON lines vs column file | 13966494 | 349129 | 0.0250 |
| tuple sample, gzip of the JSON lines vs column file | 613880 | 349129 | 0.569 |

- The world volume is larger than its source because each observation and inference becomes its own record with author, visibility, source pointer and checksum, and each gets explicit relation records.
- In the memory sample 11315712 of 15276633 source bytes are the two embedding blobs (1,536 bytes each per row). They are carried as base64 in the journal, which is most of the growth. Moving them to a column file is the obvious next step and is not done here.
- The column file is zlib-compressed, so the fair comparison is the gzip row, not the raw one.
- The projection adds 22642688 bytes and can be deleted.

## 4. Latency against the 250 ms budget (D-0453)

200 calls per cell, arguments drawn from the real volumes. Milliseconds. `warm`: one door kept open. `cold conn`: a new door (new SQLite connection and file handles) per call. `cold process`: a new Python process per call, timed inside the child from before the DuX1 modules are imported; the last column adds interpreter start. The operating system's file cache was not flushed (that needs administrator rights), so no cold-disk number is claimed.

| Reader | Question | warm p50 / p95 / p99 | cold conn p50 / p95 / p99 | cold process p50 / p95 / p99 | with interpreter start p50 / p99 | In budget |
|---|---|---|---|---|---|---|
| lab | `get` | 0.28 / 0.95 / 1.13 | 1.24 / 1.35 / 1.42 | 82.48 / 94.60 / 100.65 | 172 / 207 | yes |
| lab | `around` | 3.04 / 4.61 / 5.51 | 4.16 / 4.90 / 5.22 | 86.94 / 99.08 / 107.19 | 179 / 214 | yes |
| lab | `evidence_for` | 0.17 / 10.99 / 13.93 | 1.04 / 11.81 / 12.59 | 81.01 / 91.92 / 95.49 | 170 / 186 | yes |
| lab | `what_changed` | 1.45 / 5.96 / 6.25 | 2.31 / 6.36 / 6.97 | 81.24 / 86.24 / 87.72 | 168 / 178 | yes |
| lab | `find_word` | 3.93 / 6.88 / 18.72 | 5.38 / 7.99 / 8.38 | 84.75 / 90.12 / 92.17 | 167 / 179 | yes |
| lab | `absent` | 1.09 / 1.14 / 1.21 | 2.38 / 2.51 / 2.57 | 82.38 / 94.27 / 102.58 | 165 / 207 | yes |
| lab | `around.envelope` | 0.38 / 0.46 / 0.65 | 1.43 / 1.75 / 1.91 | 85.06 / 98.33 / 103.01 | 175 / 210 | yes |
| lab | `chain` | 4.27 / 7.19 / 7.49 | 5.98 / 8.70 / 9.05 | 88.25 / 102.56 / 108.27 | 174 / 215 | yes |
| lab | `get.envelope` | 0.16 / 0.33 / 0.38 | 1.03 / 1.07 / 1.15 | 80.31 / 87.64 / 98.55 | 166 / 214 | yes |
| lab | `get.full` | 0.46 / 0.61 / 0.66 | 1.62 / 1.87 / 1.95 | 83.75 / 94.20 / 107.52 | 173 / 214 | yes |
| lab | `related.same_in_scene` | 3.92 / 13.92 / 17.79 | 4.72 / 14.71 / 18.43 | 84.15 / 94.72 / 98.54 | 170 / 190 | yes |
| lab | `related.tuple_in_scene` | 3.61 / 13.63 / 17.37 | 4.59 / 14.69 / 18.70 | 83.16 / 94.88 / 97.59 | 168 / 186 | yes |
| lab | `related.within_seconds` | 3.13 / 3.86 / 4.35 | 4.28 / 5.05 / 5.52 | 82.34 / 85.21 / 86.83 | 168 / 174 | yes |
| lab | `stats` | 0.08 / 0.09 / 0.10 | 0.90 / 0.93 / 0.96 | 79.58 / 86.57 / 92.15 | 162 / 184 | yes |
| lab | `tuples_at` | 20.29 / 22.13 / 23.35 | 28.43 / 30.36 / 33.77 | 110.35 / 123.03 / 130.34 | 197 / 239 | yes |
| du | `get` | 0.24 / 0.35 / 0.58 | 1.20 / 1.27 / 1.49 | 81.35 / 90.50 / 97.62 | 169 / 203 | yes |
| du | `around` | 2.90 / 5.07 / 5.42 | 4.15 / 6.35 / 6.61 | 83.76 / 88.43 / 90.52 | 171 / 184 | yes |
| du | `evidence_for` | 0.15 / 0.20 / 3.08 | 1.05 / 1.15 / 4.14 | 82.36 / 94.57 / 106.23 | 170 / 218 | yes |
| du | `what_changed` | 2.72 / 6.79 / 7.16 | 3.69 / 7.72 / 8.08 | 86.75 / 94.30 / 100.91 | 175 / 204 | yes |
| du | `find_word` | 4.17 / 7.28 / 9.56 | 5.65 / 8.65 / 9.21 | 91.86 / 112.19 / 117.61 | 182 / 241 | yes |
| du | `around.envelope` | 0.33 / 0.50 / 0.55 | 1.36 / 1.60 / 1.67 | 83.17 / 98.69 / 103.90 | 171 / 212 | yes |
| du | `chain` | 3.81 / 5.70 / 7.03 | 5.42 / 7.11 / 8.43 | 89.87 / 103.04 / 113.06 | 176 / 214 | yes |
| du | `get.envelope` | 0.15 / 0.20 / 0.22 | 1.06 / 1.14 / 1.20 | 84.03 / 91.73 / 98.30 | 173 / 198 | yes |
| du | `related.within_seconds` | 3.14 / 5.47 / 5.77 | 4.35 / 6.95 / 7.16 | 85.73 / 90.93 / 103.34 | 174 / 203 | yes |

Worst p99 across every cell (interpreter start excluded): 130.34 ms. Cells over budget: 0 of 24. These volumes hold 20664 records; the numbers say nothing yet about a full-size memory volume.

## 5. Appended or rewritten: source inventory

| Source | How it is written | Evidence | What the journal can hold |
|---|---|---|---|
| `data/world_substrate.json` | Rewritten whole, in place | `core/world_substrate.py:243-250`: `_save()` dumps the whole cache to a `.tmp` file and replaces the file. Observed: 1 distinct file digests across 1 build runs; digest now equals the last build's | One version per converter run. Changes between runs are lost |
| `memory_fragments` (SQLite) | Rows inserted and updated in place | 41 matches of the text `UPDATE memory_fragments` in 14 files under `core/` (15 in `core/memory/store.py`); update and delete triggers exist on the table (`trg_pool_chg_upd`, `trg_pool_chg_del`). No `DELETE FROM memory_fragments` literal was found under `core/` (other folders not searched) | One version per run; an updated row shows as a `rev` |
| `memory_edges` (SQLite) | Rows inserted; `UNIQUE(src_kind, src_id, dst_kind, dst_id, edge_type)` | No `UPDATE` or `DELETE FROM memory_edges` literal found under `core/`. Not proof that rows never change | Probably all of it; to confirm |
| `data/geometry_tuples.jsonl` | Appended | `core/geometry_census.py:411` opens the log with mode `"a"`. Observed: file is now 286876744 bytes; the sampled bytes 252161907 to 266128401 still have the digest taken at build: True | All of it |
| `data/moments.jsonl` | Appended | `core/moment.py:130` opens the log with mode `"a"`. 750308475 bytes. Not converted | All of it |

How often each source changes was not measured: two runs minutes apart are not a rate. That measurement is still owed before a Phase 1 schedule is set.

## 6. Where the real data differed from the plan

- **Observation ids are not unique.** 5 rows in `world_substrate.json` repeat an `observation_id` already used on the same object (the id is the object plus the whole-second timestamp, and two looks fell in one second). The converter gives the second row `~2`. A hypothesis that cites such an id is ambiguous; none does today.
- **An object mixes hidden truth and surface.** `core/object_graph.py:32-34` forbids Du's side from reading `causal_state`, `physical_state` and `causal_history`; the same object also holds `name`, `location` and `object_class`. Phase 0 hides the whole `OBJECT` block (`by: world`). So Du's side can reach observations and hypotheses but has no record for the thing they are about, and the two relations that point at the object are hidden too.
- **Revision is a new id, not a new revision.** `superseded_by` links two different `inference_id`s. The `rev` record is therefore exercised by converter re-runs and fixtures, not by this source.
- **Hypotheses carry no usable grading.** All 9 have confidence [0.3] and outcome ['UNOBSERVED']. They come in 4 different key sets (`intervention_test` and `superseded_by` are optional).
- **Few objects have any history.** 729 objects; 81 have observations, 4 have inferences.
- **More fragments than expected for the dandelion:** 18, not about 13.
- **`memory_fragments` has 29 columns,** two of them 1,536-byte embedding blobs. `temp` has a third value, `hidden` (0 rows in the sample), which the converter keeps lab-only as a precaution.
- **`memory_edges` mostly points outside the fragment table.** Converted edges name 5 stub kinds (dream 137, frontier 4, keepsake 11, person 3, shadow_event 34). Those endpoints are written as `EXTERNAL/1` stubs so no reference dangles; their own stores were not converted.
- **`derived_from` holds placeholder text in places.** The first two non-empty values read were `["shadow-event-1", "shadow-event-2"]` and `["frag-id-1", "frag-id-2", "frag-id-3"]`. It was left in `body` and not turned into relations.
- **A "newest N" sample drifts.** On the second Phase 0 run, rows that fell out of the sample were tombstoned though the source had deleted nothing. Phase 0b pins the sample (section 10.1), so this no longer happens.
- **`moments.jsonl` is 750 MB,** several times the sizes quoted in code comments.

## 7. Questions answerable in DuX1 and not in the sources today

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
- Full conversion of the memory database: 4000 of 190,626 fragments and 600 of 28,161 edges (row counts read on 2026-11-20) were converted, to keep the lab folder small.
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
| `run-20261129T213142Z` | 20664 | 0 | 0 | 0 |

All 11806 records in the four new volumes (`schema`, `tuples`, `concepts`, `results`) are hidden from Du's side (11806 of 11806). That is the converter's choice, made because a tuple row carries gauge readings beside Du's own thought; see the open questions.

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
| journal, nothing shared (computed, not written) | 15931131 | 1.141 |
| journal with shared blocks (`tuples.dux1`) | 11304201 | 0.809 |
| gzip of the source lines | 613880 | 0.044 |
| column file, whole rows (`tuples_sample.dux1col`) | 349129 | 0.025 |
| column files with shared blocks (`tuples.dux1col` 389962, `tuples_body.dux1col` 3947, `tuples_objects.dux1col` 7379, `tuples_scene.dux1col` 11962) | 413250 | 0.030 |

Shared blocks cut the journal to 71% of its unshared size. In the column file they do the opposite (118% of the whole-row file): its per-column dictionaries had already stored each repeated value once, and the three id columns are new bytes.

Time to answer, full source rows returned, milliseconds p50 / p95 / p99. each call opens its files afresh in one process; the operating system's cache is warm. A column file has no row access: finding the rows reads one column, returning them decodes all.

| Question | Mean rows | (a) column files | (b) gzip'd JSON lines | (c) journal + projection | Routes agree |
|---|---|---|---|---|---|
| every tuple in one scene | 57.9 | 88.7 / 121.1 / 128.5 | 158.8 / 162.7 / 165.1 | 11.1 / 36.5 / 57.7 | True |
| one tuple by id | 1.0 | 86.7 / 122.9 / 127.5 | 5.5 / 11.1 / 11.6 | 1.2 / 1.8 / 2.0 | True |
| one place's tuples | 2500.0 | 110.2 / 129.4 / 150.7 | 163.8 / 179.6 / 208.5 | 444.9 / 488.8 / 505.9 | True |

The door itself is bounded at 200 rows a call: `tuples_at(place)` at full depth returns its first 200 rows in 23.0 / 27.1 / 27.5 ms. Reading every tuple of a place is a bulk read, and for a bulk read the column file wins; for one scene or one tuple the journal with its index wins.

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

- **`concept`:** 6 concepts from `symbol_centroids` (bridge, fire, knot, mirror, star, stillness), each with its label, a footprint pointer to its centroid, and a bracket of its manifestations (384 `symbol_tablets` rows in all). 43 themes from `memory_themes`, each with `scale: theme` and the 176 epoch ids it was built from (a many-to-one reduction; the epochs are not converted). All three tables export exactly.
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
| `udms_trial:1` | Stall-cascade early warning on LLM telemetry | NOT HELPFUL on the post-D-0057 fabric (D-0143 open: retire vs re-register with a per-model stall definition) | null | 52 |
| `udms_trial:2` | Prediction-miss error taxonomy | NOT HELPFUL (weekly split too volatile) | null | 53 |
| `udms_trial:3` | Intrinsic dimension of Du's state → `geometry_tuple_index` | BAR MET (its "drift" alarm resolved to an instrumentation bug, F-0419) | holds | 53 |
| `udms_trial:4` | Longitudinal Betti numbers on the concept graph | BAR MET (a real, separate, lower-priority open question) | holds | 54 |
| `udms_trial:5` | Turning-angle rumination metric → `cognitive_geometry` | tooling fixed, label-validation method needs founder input (J-0330) | None | 54 |
| `udms_trial:6` | Koopman/DMD mood forecasting | NOT HELPFUL (persistence beats every forecaster tested) | null | 55 |
| `udms_trial:7` | Eval harness + baseline suite (the enabler — run FIRST) | DONE (the enabler harness | None | 56 |
| `udms_trial:8` | Conformal / adaptive threshold calibration | NOT HELPFUL (a genuine null result) | null | 56 |

- **`pattern`:** 7 rows of `data/world_substrate_events.jsonl` (the whole file) as role patterns: event ['storm_impact'], receiver (a world object record, resolved for 7 of 7), outcome. Author `world`, hidden.
- **Scales:** 45 `part_of` brackets carry `scale: episode`; themes carry `scale: theme`. No chapter source was converted.

### 10.5 What the real data surprised us with (Phase 0b)

- **Sharing helps the journal and hurts the column file.** 11304201 bytes shared against 15931131 unshared in the journal; 413250 against 349129 in the column files.
- **The index is not always the fast route.** One place's tuples (mean 2500.0 rows): column files p50 110 ms, journal and projection p50 445 ms. One scene (mean 57.9 rows): 89 ms against 11 ms the other way.
- **Standpoint is not cleanly nested in place.** `at_the_door` belongs to both study and garden (`core/locomotion.py:85`), so the domain is declared as (place, standpoint) pairs.
- **Most of the declared world is unvisited in this sample.** 21 of 35 (place, standpoint) pairs and 3 of 7 declared weathers have no tuple; `fire` takes 1 value(s) in 10000 tuples.
- **The declared weather list is not the whole domain.** `core/sensorium.py:43` lists seven weathers; `snow` is assigned at `core/sensorium.py:241` and priced in `core/light.py:30`. The space record keeps the declared seven and says so.
- **Seven derived fields are exact; the tide word cannot always be settled.** 0 contradictions in 80000 recomputed values. 14 tuples have a `tide_level` exactly on a threshold, where the stored (rounded) level does not say which word is right; recorded as `UNSETTLED`, not as an error.
- **The tuple row has optional keys.** Missing in some rows: `stamp` in 3893, `weather_dir` in 9.
- **The duplicate observation ids are not duplicates.** All 5 pairs share an id and differ in `timestamp`.
- **`symbol_centroids.sample_count` is not the number of tablets on file.** bridge 128 against 45 rows; fire 532 against 96 rows; knot 123 against 50 rows; mirror 139 against 57 rows; star 168 against 63 rows; stillness 340 against 73 rows. The centroid was built from more samples than `symbol_tablets` now holds, or counts something else; the tables do not say.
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
python scripts/dux1/build_phase0.py        # convert (read-only sources) into docs/lab/dux1_phase0/volumes
python scripts/dux1/run_phase0_tests.py    # Phase 0 and 0b: one PASS/FAIL line per test, exit 1 on any failure
python scripts/dux1/measure.py             # sizes and latency -> measurements.json
python scripts/dux1/write_report.py        # this file
python scripts/dux1/cli.py validate | inspect ID [--reader du] | dump VOLUME [--out FILE]
```
