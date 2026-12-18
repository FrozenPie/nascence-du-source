# DuX1 (formerly .jsondu) Phase 0 and 0b specification (lab)

**Plan:** [jsondu](../../staged/jsondu.md). **Amendments:** [engineering amendments](../../reviews/jsondu_engineering_amendments_2026-11-20.md).
**Ruling:** D-0905 (one physical shape: text journal, SQLite projections, column files for tuples).
**Code:** `scripts/dux1/`. **Status:** lab only. Derived from the live stores, which stay the authority.

This spec describes what the code does. It is written as five layers. A change in one layer must not force a
change in another. The journal is the single authority; every index is disposable and rebuilt from it.

## Layer 1. Information contract

### Record kinds

| `k` | What it is | Created | Revised | Removed |
|---|---|---|---|---|
| `block` | One piece of information | first line with its id | `rev` | `tombstone` |
| `rel` | A typed relation between two records; a record with its own id | first line | `rev` | `tombstone` |
| `bracket` | A typed group. Never owns its members. May carry a `scale` | first line | `rev` | `tombstone` |
| `member` | Adds or removes members of one bracket | first line | a new `member` record | `tombstone` |
| `space` | A space: its kind, axes, declared domain and parent | first line | `rev` | `tombstone` |
| `geom` | A geometric object in a named space (shape, parameter, how it was built, what that preserves) | first line | `rev` | `tombstone` |
| `measure` | A computed result about a quantity: method, bar or null, verdict. Null results are kept | first line | `rev` | `tombstone` |
| `pattern` | A relation among more than two things with named roles | first line | `rev` | `tombstone` |
| `rev` | A new revision of an existing id. Carries the full new content | by a converter run | | |
| `tombstone` | Says an id is no longer produced in this volume. The old lines stay | by a converter run | | |
| `checkpoint` | Names the end of a run in one volume | end of a run | | |
| `quarantine` | Takes a range of sequence numbers out of the current view | undo, or recovery | | a later quarantine over it voids it |

`assess` is reserved: accepted by the validator, written by nothing, because no source row is an assessment of
a claim. A `concept` is a block type (`CONCEPT/1`), not a kind.

### Fields

| Field | On | Meaning |
|---|---|---|
| `k`, `seq`, `id`, `sum` | all | kind; sequence number within the volume (the event identity); permanent id; checksum |
| `t` | all but rev, tombstone, checkpoint, quarantine, member | payload type and version, `NAME/n` |
| `rev`, `replaces`, `of_kind` | rev | revision number (1 when absent); the revision replaced; the kind revised |
| `by`, `via` | defining kinds | who made it (`world`, `instrument`, `du`, `founder`, `script`); the process and version |
| `visibility` | defining kinds | who may read it: `du` or `lab` |
| `src` | converted records | the source row: `store`, then `path`, or `table` + `pk`, or a byte range |
| `status` | any | `candidate` (script-found, experimental), `established`, `stub`. Absent means established |
| `origin`, `obs_status`, `claim_status` | any; block; block or rel | separate fields, because several can be true at once |
| `null_why` | block | per field, why a source null is null: `does_not_apply` or `not_observed`. Written only where the source's code tells. A null with no entry is `unknown` |
| `tier` | rel | `observed`, `asserted`, `precedes`, `influences`, `causes`. Never above the ceiling its `rel_type` states |
| `from`, `to`, `chain` | rel | the two ids joined; for a derived relation, the stored relations it was chained from |
| `br`, `add`, `remove` | member | the bracket and the ids added or removed |
| `times` | any | typed times: `event`, `experienced`, `interpretation`, `recorded`, `valid_from`, `valid_to`. Source values are copied exactly |
| `scale`, `built_from` | bracket, block | the scale (`episode`, `theme`); for a summary, what it was built from and that the reduction is many-to-one |
| `evidence`, `rule` | bracket, space | what a grouping rests on; a rule must pin `name`, `version`, `params`, `snapshot` |
| `kind`, `axes`, `domain`, `domain_basis`, `parent`, `metric` | space | `discrete` or `continuous`; the axes; every value the space can take (null when the code declares no list) and where that list was read; the space and region it sits inside; `metric` is null until a `measure` supports one |
| `labels`, `footprint` | concept block | the words attached; where its geometry is held |
| `body` | block, geom, measure, pattern; rel when imported | the payload. For converted rows it is the source row, key for key |

Unknown fields are carried through reads and exports, never dropped. A field's meaning never changes.

### Ids

`<prefix>:<source identity>`, global across volumes, derived only from the source identity.
`obj:`, `obs:` (`~2` for a second row with the same `observation_id`), `hyp:`, `frag:`, `edge:`, `tup:<byte offset>`,
`tablet:`, `theme:`, `concept:symbol:<word>`, `pattern:world_event:<byte offset>`, `geom:sound_string:<sound>:<byte offset>`,
`measure:<study>:<item>`, `rel:<type>:<a>:<b>`, `br:...`, `mem:<bracket id>`, `space:<name>`, and the schema ids
`type:`, `reltype:`, `tupletype:`, `map:`, `relrule:`, `proj:`, `q:`.
**Shared blocks** are the exception: `scene:`, `ostate:`, `bstate:` plus the first 16 hex digits of the SHA-256 of
the block's own content. A shared block names no other record and needs no dictionary to be read.

### The schema volume: the format describes itself

Types, relation types, the tuple type, spaces, mappings, relation rules and the catalogue are ordinary records
in the `schema` volume, with revisions and tombstones like any other. The fixed core is the header, the record
envelope and the checksum. Adding to the vocabulary is appending records.

**Field ids** (D-1130): a `PAYLOAD_TYPE/1` record may carry `fields`: a list of
`{"id": n, "names": {"<version>": "<name in that version>"}, "dropped_in": null | version}` and `max_field_id`. A
field has an integer id for good: a rename is a new name under the same id, a drop sets `dropped_in` and the entry
stays as a tombstone, and an id is never issued again. Readers match a record's keys to ids through `names` for the
record's own version (`fieldids.read_by_id`, `as_version`), so a v1 record reads under v2 names with no written
conversion. The validator (V16) refuses a duplicate or non-integer id, a dropped id issued again, a field entry
removed instead of tombstoned, a name changed in a version already named, a new id not above the highest ever
issued, and a lowered `max_field_id`. A type with no `fields` is older and is read by name; nothing is retrofitted.

| Record | States |
|---|---|
| `PAYLOAD_TYPE/1` | a type name and its versions. The validator accepts a type that has such a record |
| `REL_TYPE/1` | inverse, whether the relation chains (SUPERSEDES does, SUPPORTS does not), tier ceiling, basis |
| `TUPLE_TYPE/1` | members, the role of each, the space it lives in, where it is stored (a shared block or the tuple), the mapping that derives it. The column file layout is generated from it |
| `space` | see fields. Standpoint and garden_bed declare place as parent |
| `MAPPING/1` | a derived field as a recipe: inputs, rule, version, source line, and a conservation contract (`exact`, `many_to_one`, `bounded_error`). A chain inherits the weakest |
| `REL_RULE/1` | a relation given by a rule (tuple in scene, same in scene, within N seconds): rule, version, parameters, exceptions. Evaluated by the door, not stored per pair |
| `PROJECTION/1`, `QUESTION/1` | the catalogue: what each projection answers and can answer without opening records; what each question kind needs (projections, volumes) and who may ask it |

### Embedding records (D-1130, memory-tiers plan 4.2)

An embedding is a `block` of type `EMBEDDING/1`, id `emb:<space>:<model>:<version>:<block id>`, with `origin`,
`visibility`, `by`, `via` as any block, and a body of exactly these required fields (validator rule V15):

| Field | Meaning |
|---|---|
| `block` | the block this embedding belongs to |
| `space` | the named space (`text_meaning`, `felt_state`, ...). Recall asks for a space by name |
| `model`, `version` | the model and its version as two fields. The placeholder `emb384_v1` (model, dimension and version run together) is not used for new records |
| `dimension`, `dtype` | vector length; `float32`, `float64`, `float16` or `int8` |
| `normalised` | `none` or `L2` |
| `metric` | how two vectors are compared: `cosine`, `dot`, `l2`, ... (text) |
| `generated_at` | seconds since the epoch when the vector was made |
| `src` | `{"block": id, "seq": n}`: the record and sequence number of the text or state that was embedded |
| `file`, `row`, `sha` | the array file, the row in it, 16 hex digits of SHA-256 of the row's bytes |

Two embeddings of one block under different models are different spaces and never answer for each other
(`embedding.recall(view, block, space)`; answers `unique`, `multiple`, `insufficient`). Blocks written before this
change that hold an inline `emb` reference object (`space`, `model`, `file`, `row`, `sha`) are ordinary blocks and
still read unchanged. Not done: a Door question and catalogue record for recall (it would change the schema volume).

### Sameness, overlap and obstruction

- There is no bare "same as". `SAME_IN` names the respect, the mapping under which the two match, and whether
  the match is exact.
- An overlap check has three outcomes: the sides agree (nothing written), they contradict (`DISPUTED`), or the
  overlap does not settle it (`UNSETTLED`). Both relations are `by: script`, hidden, and carry an obstruction
  body: which records, which field, what each says, how far it reaches. Nothing is repaired.
- A derived value stays stored, so export is exact. The validator recomputes it from its mapping; a mismatch is
  a finding, not an error.

### Authors and visibility (D-0434)

- `by: world` must be `visibility: lab`. A script candidate must be `lab`. A `measure` or `assess` must be `lab`.
- A relation Du may read must not point at a hidden record.
- Statistics, the catalogue's plan and the schema records are lab-side.

The validator checks these (V11). The door enforces them again at read time.

## Layer 2. History and persistence

- **Volume:** `<name>.dux1` (old name `.jsondu` still reads), UTF-8 text, line 1 a header, every later line one JSON record. Append only.
- **Header** (D-1130): `{"dux1":1,"volume":NAME,"schema":"du-0","format_version":1,"requires":["canon_jcs"]}`. A reader
  refuses a volume whose `format_version` is newer than it understands, or whose `requires` names a feature it does
  not know: the loader returns none of that volume's records and says why (rule V14), the validator reports V14,
  the writer will not append. A header with no `format_version` or `requires` (every volume written before
  2026-11-30) is version 1 requiring nothing, and still reads. Features known today: `canon_jcs`.
- **Checksum** (D-1130): first 16 hex digits of SHA-256 over the UTF-8 bytes of the record without `sum`, in canonical
  form. A volume whose header requires `canon_jcs` uses **RFC 8785 (JSON Canonicalization Scheme) in full**: keys
  sorted by UTF-16 code unit, no whitespace, strings escaped only for `"`, `\`, and control characters below U+0020
  (`\b \t \n \f \r`, others `\u00xx` lowercase; everything else, non-ASCII included, is written as itself),
  numbers as ECMAScript prints them (`100.0` is `100`, `1e-7` is `1e-7`, `1e21` is `1e+21`, minus zero is `0`).
  Integers beyond 2**53 are refused at write time; store them as text. NaN and infinity are not JSON. RFC 8785
  appendix B gives number test vectors (24 are in `tests/test_d1130.py`). A volume whose header does not require it
  keeps the older rule `py1` (Python `json.dumps` with sorted keys, no spaces, non-ASCII kept), which differs for
  floats such as `100.0` and `1e-07` and for keys outside the Basic Multilingual Plane; a volume keeps the rule it was
  begun under, also when appended to. `scripts/dux1/tests/fixtures/verify_sums.py` recomputes every `sum` of a volume
  with the standard library only. Content hashes inside ids (shared blocks) still use `py1` and never change.
- **Write order** (D-1130): per volume, per run: flush and fsync the segment, then write and fsync the closing
  checkpoint line, then fsync the directory; never the reverse. The manifest is written to a temporary file, fsynced,
  renamed, then the directory is fsynced. A writer killed at any of these points leaves lines past the last completed
  manifest entry: readers ignore them, and the next run quarantines them. (On Windows a directory cannot be opened for
  fsync; the step is skipped there.)
- **Current view:** read committed lines volume by volume in manifest order; a `rev` replaces, a `tombstone`
  removes (only a record in its own volume), a `quarantine` removes a range. Nothing is erased.
- **Converter run:** new id, appended; same content, nothing; changed content, a `rev`; an id no longer
  produced, a `tombstone`; an id now produced in another volume is appended there and tombstoned where it
  was. A move must go to a later volume.
- **Fixed sample:** the lab build converts a pinned set of fragment ids and pinned byte ranges
  (`sample_pin.json`), so a tombstone means the source dropped a row.
- **Manifest:** one entry per completed run naming every volume: last sequence number, record count, end
  offset, digest, source fingerprints, `completed: true`. Written to a temporary file and renamed.
- **Readers see only completed runs.** Lines past the last manifest entry are reported and later quarantined.
- **Undo:** `quarantine_run(run_id)`. **History starts at the first conversion.**
- **Array files** (`.dux1arr`, D-1130): line 1 `DX1ARR 1`, line 2 a JSON header `{"dtype","dimension","rows"}`, then
  `rows` rows of `dimension` little-endian values. The reader checks the file size against the header. An older
  headerless `.f32` file reads only when the caller states dtype and dimension. Derived from the journal's
  embedding records; never the authority.
- **Column files** (`.dux1col`; old `.jducol` still reads): rows stored column by column, lossless, zlib per column, one column readable
  without the others. Derived from the journal's records; never the authority.

## Layer 3. Projections

One SQLite file, `projection.sqlite`, built from the committed journal, deletable at any time.

| Projection | Table | Answers |
|---|---|---|
| by id, with envelope | `rec(id, volume, off, len, env)` | where a record's line is; its envelope without opening the journal |
| by time | `rec(ts)` | what lies in a time window |
| by sequence | `rec(volume, seq)`, `rec(volume, du_ord)` | what changed since a position |
| graph, both directions | `edge` | stored relations and bracket membership |
| by word | `fts_lab`, `fts_du` | which records hold a word; two indexes, so hidden text never affects a Du-side search |
| tuples and scenes | `tuple_ix`, `scene_ix` | which tuples are in a scene or a place; which scene values occur |
| statistics | `stats` | per volume: counts, distinct values, ranges, counts per scene. Versioned. Lab only |
| catalogue | `meta.catalogue` | the schema volume's catalogue records, copied at build |

`meta.built_from` records the run, each volume's last sequence number and digest, the versions, and whether the
build is complete. The door reports `stale` when the manifest has moved on.

## Layer 4. Query door

`Door(folder, reader)`, `reader` = `du` or `lab`. Bounds: 200 rows, 3 hops, one day, 4 chain steps, 20 ids
carried between steps.

| Question | Returns | Reader |
|---|---|---|
| `get(id, depth)` | the record | any |
| `around(time, radius)` | records in the window, oldest first | any |
| `evidence_for(id, max_hops)` | records joined by stored relations or membership, each with its link; a relation walked backward is named by its type's inverse | any |
| `what_changed(volume, since)` | records after a position | any |
| `find_word(word)` | records whose text holds the word | any |
| `related(id, rule)` | records related by a `REL_RULE`; the link says `stored: false` | any; tuple rules lab |
| `chain(steps)` | the last step's result; each step is one of the questions above, `"$prev"` takes the ids of the step before | any |
| `tuples_at(place, standpoint, scene)` | tuples there, oldest first | lab |
| `absent(space)` | values in the space's declared domain that no tuple has | lab |
| `stats(volume)` | the statistics view | lab |

**Every answer carries a status:** `unique`; `multiple`; `partial` (`missing` names the volume or projection that
could not be read); `inconsistent` (a stored `DISPUTED` relation touches the record, and is returned);
`insufficient` (nothing stored settles it).

**Depth of read:** `id`, `envelope`, `body`, `full`. `id` and `envelope` are answered from the projection.
`full` expands a tuple's shared blocks into the source row.

**A question opens only what it needs.** The catalogue lists the projections and volumes per question kind. A
volume file is opened only when a result row lives in it. A missing volume, or a line that fails its checksum,
makes the answer `partial` and is named; the rest of the answer stands.

**Visibility comes first.** For reader `du` every statement filters on `vis='du'` before anything is fetched,
followed or counted. A hidden id, a lab-only question and a thing that does not exist all give the same
`insufficient` answer. Du-side answers carry no sequence numbers, offsets, checksums, source rows, totals,
plans or ids of schema records. `what_changed` positions for `du` count only what Du may read.

## Layer 5. Outside engines

An outside tool (UDMS) reads DuX1 volumes, never Du's live stores, and writes results back as records with
`by: script`, `status: candidate`, `visibility: lab`. Failed candidates and null results are kept. A
rule-defined bracket pins its rule, version, parameters and snapshot. Every converter, mapping and constructed
`geom` states what it preserves. Nothing here imports outside code.

## Error policy

- The validator reports every finding with rule, volume, line and id. Rules V01 to V16 are listed in
  `scripts/dux1/validate.py`; V13 is a relation chain its type forbids, a broken chain, or a tier above the
  type's ceiling; V14 a refused header (unknown `requires` feature or newer `format_version`); V15 an incomplete
  or malformed embedding record; V16 a field-id rule broken.
- The loader never skips silently: every line set aside is listed in `view.issues`.
- A cut last line, a bad checksum, a sequence gap or repeat, a duplicate id, a dangling reference (a tuple's
  pointer to a shared block included), a missing or empty expected volume, and a run with no completed marker
  are errors. The projection builder refuses a folder that fails validation.
- The door degrades per question: `partial`, with the part named.

## What is left open

- Who may replace a record (one writer while volumes are derived).
- Whether Du's side may read tuples, concepts or the schema. Everything added in Phase 0b is `lab`.
- `assess` records; a `geom` for the F-2017 ribbon; a chapter scale: no source rows.
- A list position is part of `src.path` for observations and inferences.
- Chaining for relation types other than SUPERSEDES and SUPPORTS is the converter's reading, not a ruling.
- A top-level unknown field written by another tool is lost if the converter later revises that record.
