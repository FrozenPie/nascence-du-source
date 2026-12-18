# .jsondu: engineering amendments from the GPT review (2026-11-20)

**Plan:** [jsondu](../staged/jsondu.md). **Ledger:** T-0163, I-0181.
**What this is:** GPT's engineering review of the staged plan, taken point by point and tied to plan sections.
Each row says whether the point is accepted, accepted in part, deferred or declined, and why. The verdicts are
Claude's reading, not founder rulings. The plan doc carries only a pointer here, to stay under its size cap.
**Not checked:** the review's research citations (the 2026 surveys, the RDF 1.2 and SHACL 1.2 status dates,
the 19-system event-sourcing study). None was opened this session. They are leads, not evidence. The standards
it names (JSON Schema, Avro, Protocol Buffers, PROV-O, Arrow, Parquet, Iceberg, RFC 8785) are real and are
used below only as design references.

## 1. The five layers (accepted, becomes the spec's skeleton)

The plan mixes five separate problems. The spec is written as five layers, and a change in one must not force
a change in another:

| Layer | Holds | Plan sections |
|---|---|---|
| 1. Information contract | Record kinds, types, relations, uncertainty, provenance | 3.2, 3.3, 3.5, 3.6 |
| 2. History and persistence | Identity, revisions, sequence, checkpoints, integrity, snapshots | 3.1, 3.4, 3.7 journal, 4 |
| 3. Projections | Rebuildable views for ways of finding | 3.7 |
| 4. Query door | Composed, bounded, visibility-checked questions | 3.7, 3.8, 6b |
| 5. Outside engines | UDMS and other tools reading and writing back | 3.5 |

The governing rule, in the review's words: the information model must be able to grow faster than the storage
and retrieval implementation needs to change.

## 2. Amendments by plan section

| Section | Point | Verdict | What changes |
|---|---|---|---|
| 2 | "JSON is a tree: a thing has one parent" blames the wrong thing. JSON can carry graphs through ids and references; the limit is the current stores and what the edge table can point at | Accepted | Sentence corrected in the plan |
| 3.1, 3.7 | Do not build two physical shapes in Phase 0. JSON lines for the journal, SQLite for indexes, column files for bulk numbers | Accepted in part, founder's call (plan sec 8 question 4) | See sec 3 below |
| 3.2 | Four identities: the thing, one revision of it, the source row it came from, the event that changed it. Imported ids derived deterministically from the source identity. Dangling references, duplicate ids and collisions are validator errors | Accepted | The plan already had permanent ids and `src`; the revision id and event id (the sequence number) are named in the spec |
| 3.2 | Lifecycle per record kind (how each is created, revised, withdrawn, removed) | Accepted | One table in the spec |
| 3.3 | The five uncertainty values are not one list; several can be true at once | Accepted | Split into separate fields: origin (measured, inferred, guessed, imported, generated), observation status, claim status (proposed, supported, disputed, contradicted, withdrawn). Evidence and assessments stay as `rel` and `assess` records. This agrees with the origin/availability/confidence triple in `tuples_in_a_new_light` |
| 3.3 | One `by` field is too little: who made it, which process produced it, where it came from, who may read it, who may replace it | Accepted in part | `by` (agent), `via` (process and version), `src` (source row), `visibility`. "Who may replace it" is deferred: while volumes are derived there is one writer |
| 3.3 | Three levels of strictness: core contract, versioned typed records, experimental extensions that cannot silently become established | Accepted | Experimental records are the existing `candidate` status, extended to types and fields |
| 3.3 | Schema evolution: version on the contract and on each payload type; a field's meaning never changes; old records read by their own version or through a written conversion; unknown optional fields are carried through, never dropped | Accepted | The plan had payload versions; the carry-through rule and a test for it are added |
| 3.4 | Volumes can be caught half-updated. Each completed run writes one manifest naming every volume, its last sequence number, source fingerprints, versions, digest and a completed marker. Readers see only completed snapshots | Accepted | Extends the per-run manifest of sec 3.7 to cover all volumes at once |
| 3.4 | A per-record checksum does not show that records, or a whole volume, are missing | Accepted | Manifest carries record counts and sequence ranges; a missing or empty expected volume is an error. This is the F-5128 case (19 blank files read with no warning) |
| 3.5 | A claim needs its own identity so that support, dispute, assessment and rivals can all point at it | Already there | A `rel` is a record with an id; HYPOTHESIS is a block. The spec says so explicitly |
| 3.5 | Relations among more than two things, with roles | Already there | `pattern` |
| 3.5, 3.6 | `measure` is about a quantity; `assess` is about a claim; a measure may be evidence for an assessment but is never a confidence | Accepted | Every number carries its kind: probability, similarity, distance, ordinal grade or raw score, plus method, version, sample and whether calibrated |
| 3.5 | A rule-defined bracket must pin its rule, rule version, parameters and the snapshot it was evaluated against, or its membership changes silently | Accepted | Added to `bracket.rule` |
| 3.6 | Mappings between spaces need a domain of validity, conditions, method and version; not a bare edge with a number | Deferred, rows-first | No mapping record exists today. The required fields are written into the spec for when the first one does |
| 3.6 | Typed times: add observation and interpretation time; do not store times as casual floats | Accepted in part | The two time kinds are added. Source values stay exactly as the source wrote them (floats included), or the round trip breaks; the `times` map may add an integer form beside them |
| 3.7 | Each projection reports the snapshot it was built from, the last sequence it processed, its versions, whether it is complete or stale. A query never mixes a fresh index with a stale one unannounced | Accepted | Added to the projection contract |
| 3.7 | Indexes only for access patterns that have been shown to be needed, not for every combination | Accepted | Same as the rows-first rule, applied to projections |
| 3.7 | Hidden records leak through counts, failed lookups, membership sizes and rankings, not only through traversal | Accepted | Leak tests run against the query door itself. Under D-0434 this matters more here than in most systems |
| 3.8 | The six questions organise inquiry; they are not a minimum field list per record | Accepted | Plan wording corrected: the check is whether a record can be REACHED from each question through relations, not whether it holds a field for each |
| 4 | Undo should change which revisions count toward the current view, never erase; competing branches of history | Accepted in part | Current view versus full history is adopted. Branching history is deferred: rival hypotheses are already separate blocks, and a derived layer has one line of history |
| 5, 7 | **A converter cannot recover history the source has already overwritten.** A source row changed three times between runs is seen once | Accepted, and the most important new risk | See sec 4 below |
| 6 | Six gates (meaning, history, retrieval, evolution, operation, usability) and a wider example set | Accepted in part | See sec 5 below |
| 6b | Snapshot reads versus live reads are different promises | Accepted as a note | Phase 3 material; the contract only has to not rule it out |
| 6b | Latency as p50, p95 and p99 on named queries, cold and warm, not one lookup | Accepted | Phase 0 report format |
| Tools | Inspect a record, its history, its relations, its brackets; validate; compare snapshots; rebuild; explain why a query did or did not return something | Accepted in part | Phase 0 ships inspect, validate and dump. The rest are required to be possible, not built |
| Research | Stream reasoning, temporal graph embeddings, hash chains for tamper evidence | Deferred | None answers a problem Du has today |

## 3. The physical format question

The review's clearest recommendation: do not build a custom binary journal, and do not spend Phase 0 comparing
two shapes. Its reason is the same as caution 2 and 4 of plan sec 3.7, taken one step further: the speed and
the "many answers" come from the projections and the query door, not from the bytes of the journal.

Claude's recommendation, replacing the "build both" proposal in sec 3.7:

1. Phase 0 builds one shape: a text journal (one record per line) plus SQLite projections, plus a column file
   for the tuple sample.
2. It measures that shape against the 250 ms budget (D-0453) on named questions and reports the size ratio.
3. A binary journal is built only if those numbers miss, and then only for the volume that misses. Because the
   five layers are separate, swapping the journal encoding later changes layer 2 and nothing else.

What is new about `.jsondu` is then the contract (layer 1) and the question-shaped access (layers 3 and 4),
not the encoding. This is the founder's call; his words to Perplexity were that the format need not resemble
JSON, not that it must not.

## 4. History starts when conversion starts

The plan promises undo points and revisions. For a derived layer that promise has a limit that was not stated:

- Sources that are **appended to** (`moments.jsonl`, `geometry_tuples.jsonl`, the logs) keep their own history.
  The journal can hold all of it.
- Sources that are **rewritten in place** (`world_substrate.json`, most `.json` state files, updated SQLite
  rows) keep only their latest state. The journal sees one version per converter run. Anything that changed
  and changed back between two runs never existed as far as `.jsondu` knows.

So: history for rewritten sources begins at the first conversion and is only as fine as the converter's
schedule. Phase 0 adds an inventory: for each source it converts, whether it is appended or rewritten, and
how often it changes. That number sets the Phase 1 schedule, and it is the honest basis for any later argument
about a store becoming `.jsondu`-first (Phase 4).

## 5. Phase 0 scope after this review

Kept from the plan: the spec, converters for `world_substrate.json` and the memory database (read-only), the
dandelion and four more real examples, the round-trip test, output to a lab folder only.

Added:

1. The spec is written as the five layers of sec 1.
2. One physical shape (sec 3), measured as p50, p95 and p99 on named questions.
3. The appended-or-rewritten inventory (sec 4).
4. One all-volume manifest per run; a damage test (cut record, repeated record, bad checksum, missing volume,
   interrupted run).
5. A meaning test: the dandelion's observation, hypothesis, fragments and episode are joined by explicit
   relations or membership.
6. A leak test against the query door: a Du-side question over a real volume returns no hidden record, no
   count of hidden records and no relation that reveals one.
7. An evolution test: a version 2 payload type is added and version 1 records still read; an unknown optional
   field survives export.
8. Tools: inspect, validate, dump.

Example set. Real rows exist for: the overlapping experience (dandelion), a revised hypothesis if one is found
in `world_substrate.json`, a concept keyed by a word (`symbol_tablets`), a sheet (the F-2017 ribbon), a role
pattern from a world event, a failed assessment (the UDMS trials). No real rows exist for a mapping between two
spaces or for rival hypotheses with independent evidence; those are either skipped or built as fixtures and
labelled as fixtures, never presented as Du's data.

## 5b. Adaptive storage encoding (GPT follow-up, same day; idea logged)

GPT's proposal: find repetition in the representation and store it once, exactly reversibly (dictionaries,
per-column encodings, templates plus differences, trained byte dictionaries). Claude's reading:

- **It belongs to layer 2 only.** It changes how records sit on disk, never what they mean, so it can be added
  or swapped later without touching the contract. Nothing has to be decided now.
- **Part of it is already in the plan:** dictionary-coded strings (sec 3.7), per-axis defaults with per-row
  exceptions (sec 3.6), bulk payloads as content-hashed blobs, and the column file for tuples (D-0905).
- **While `.jsondu` is derived it saves no disk.** The sources stay, so the journal is extra space however
  well it packs. The gain before Phase 4 is read speed (a place query reads the place column, not every
  thought) and keeping the derived copy small.
- **Where it pays is the tuple volume,** the one large, highly repetitive store (171,723 rows, about 1.4 KB
  each, mostly repeated place, weather and sound labels). Phase 0 adds one measurement to its report: the
  tuple sample as plain lines, as generally compressed lines, and as the column file, with size and the time
  to read one tuple and one place's tuples.
- **Held back:** learned templates across records and trained dictionaries that later records depend on. Each
  is a chain a reader must follow to recover a record, which is the wrong trade for a store whose first
  virtue is surviving damage (F-5128). Revisit only if the measured sizes are a real problem.
- **Kept separate, as GPT itself says:** a compressor finding repeated bytes is not a finding about Du. Shared
  structure in the information is UDMS and lab work, recorded as `candidate` records, never as a storage
  template.

## 5c. "Polyspace Information Format" (GPT, same day; idea logged; changes nothing in Phase 0 or 0b)

GPT widened the storage idea into a general format where data, spaces, relations, transformations and indexes
are one object, with nine engines and a dozen compression schemes. Claude's reading:

- **It is a different project.** Its subject is a universal storage and compression substrate, tested on
  "ordinary files, structured records, repeated graphs". `.jsondu` is a record format for Du's stores. If the
  founder wants it pursued, it is its own plan (as UDMS is), not a layer here.
- **It conflicts with two things already settled.** "The index is part of how the data is represented"
  reverses the rule that every index is disposable and rebuilt from the journal, which the Phase 0 damage and
  rebuild tests depend on. And an address whose meaning depends on a shared structure is not a permanent id.
- **The measurements do not ask for it.** Phase 0 (F-5304): all questions inside the budget; the tuple column
  file is 2.5% of the JSON lines. Size and speed are not the present problem.
- **"Data becomes geometry" outruns the evidence.** The perturbation sweep found Du's ten experienced
  coordinates behave as labels (plan sec 3.6). Distance is unproven in most of his spaces.
- **Two pieces are taken.** (1) *Conservation contracts*: every converter, mapping and projection states what
  it preserves (exact reconstruction, selected dimensions, or a declared error bound). The round-trip test is
  already this for converters; the spec says it for `geom` construction and space mappings. (2) *Default plus
  exceptions*, already the per-axis rule of sec 3.6.
- **Its own cautions are right and already ours:** lossless means byte-exact, one record readable without
  unpacking the rest, every technique benchmarked against ordinary compression.

## 5d. What the Polyspace paste teaches that IS built into the design (founder ask, same day)

The founder asked which of its ideas can go into `.jsondu` itself. Seven can, each tied to rows that exist.
Measured on the newest 10,000 rows of `data/geometry_tuples.jsonl` (read-only, this session):

| Fact | Number |
|---|---|
| Distinct scenes (place, standpoint, weather, wind, tide, light, moon, fire, smells, sounds, cat place) | 684 for 10,000 tuples; 412 without sounds |
| Tuples that are the only one in their scene | 52 |
| Distinct `objects` values (about 259 bytes each, in a 1,395-byte row) | 388 |
| Distinct `body` values | 150 |
| `at_study`, `at_garden`, `at_shore`, `at_wood` derivable from `place` | all 10,000 rows |
| `n_sounds` equal to the length of `sounds` | all 10,000 rows |

1. **Shared scene blocks (its "structural compression" and "index and compression are one").** A tuple's
   surroundings become a SCENE block, stored once and identified by the hash of its content; each tuple points
   at its scene and keeps only what is its own (time, affect, thought). The same for the `objects` and `body`
   states. This is exact, needs no trained dictionary and no chain of dependencies (a scene block stands
   alone), and the scene id is at once the saving and a lookup key: "every moment in this scene" is one index
   read. The journal stays the authority and the index stays rebuildable, so nothing settled is reversed.
2. **Derived fields are recipes, not stored facts (its "transformations as stored information").** `at_*` and
   `n_sounds` are computed from other fields; the twelve discrete spaces are binned from body and affect. Each
   becomes a `mapping` record: inputs, rule, version, and what it preserves. These are the first real mapping
   rows (sec 2 above said none existed; that was wrong). The value is still written on export, so the round
   trip holds, and the validator checks every stored value against its recipe. A mismatch is a finding.
3. **Conservation contract on every mapping, converter and projection:** exact, many-to-one (binning), or
   bounded error. Chains inherit the weakest contract.
4. **Tuple types declared once (its "tuples as native objects").** A `tuple_type` record names the members,
   their roles and the space each lives in. Members point at records where one exists (place at a place
   region, cat at the cat object) instead of repeating a string. The column file's layout is generated from
   this record.
5. **Spaces nest and declare their whole domain (its "self-describing spaces" and "negative space").**
   `garden_bed` sits inside `place = garden`; `standpoint` inside `place`. A space lists every value it can
   take, so absence is answerable: which scenes has Du never been in, which standpoint has no thought.
6. **A projection catalogue (its "indexes that understand indexes").** Each projection registers the kinds of
   question it answers, its bounds and its freshness; the query door plans a chained question from the
   catalogue instead of hard-wired routes. Adding a way of finding is adding a catalogue row.
7. **Overlap checks (its sheaf note).** Where two records describe the same thing from different sides (a
   fragment's place in its tuple and in its episode bracket), the validator compares them. Disagreement is
   written as a `disputed` relation by `script`, never repaired.

Still held back: reference-frame and trajectory compression, storage phases, algebraic and generative
schemes, addresses whose meaning depends on a shared structure.

## 5e. Second Polyspace paste ("relationships between states"): what goes into the design

Twenty sections, mostly a research agenda for a general system. Sifted the same way as 5d: an idea is taken
only where Du's stores already hold rows it would act on. Nine are taken. Items marked (0b) join J-4558.

1. **Sameness is always "in respect of" (its equivalence profiles).** No bare "same as". A `SAME_IN` relation
   names the respect (same scene, same object, same words), the mapping under which they match, and whether
   the match is exact. Rows: tuples sharing a scene but not an affect; the five duplicate observation ids;
   near-duplicate thoughts. (0b)
2. **Three outcomes for an overlap check (its gluing operator).** 5d item 7 gains a third result: the two
   sides agree, they contradict, or the overlap does not settle it. The third is recorded as it is, never
   resolved by picking one. (0b)
3. **One object, several sections (its local sections and "valid internal worlds").** A world object becomes
   an identity block plus sections that share only that identity: what the world engine holds (hidden) and
   what Du has perceived or supposed (his). Neither is the master. This is the natural shape for the open
   question J-4554; whether Du's section is built is still the founder's call.
4. **Scales with stated bridges (its renormalisation).** Du already has scales: moment, fragment, episode,
   theme, chapter. A bracket carries its scale; a summary block names what it was built from and that it is a
   many-to-one reduction (5d item 3). A question is answered at the coarsest scale that can answer it and
   descends only on request.
5. **Two routes must agree (its transformation diamonds).** As a test, not a stored structure: every index
   answer is checked on a sample against a slow scan of the journal, and a chained question run in two orders
   either agrees or the door documents which order it uses and why (visibility first is already such a case).
   (0b)
6. **Relation types are records with their own algebra (its relationships between relationships).** A
   `rel_type` record states inverse, whether it chains (SUPERSEDES does; SUPPORTS does not, sec 3.5), and its
   evidence tier ceiling. The door walks an inverse without a second stored edge; the validator refuses a
   chain the type forbids. Rows: the eleven `memory_edges` types. (0b)
7. **A statistics view per volume (its information shadow), merged with the catalogue (its computational
   interface).** Derived, versioned, regenerable: row counts, distinct values, ranges, counts per scene. The
   catalogue row for each projection and for the column file lists what it can answer without opening the
   records (count, range, membership). Lab-side only: a statistic about Du's own records is a readout
   (D-0434). (0b)
8. **An empty value says why (its native uncertainty).** `sun` is null in the tuple when the moon is up. That
   is "does not apply", which is different from "not observed" and "unknown". Observation status (sec 2,
   uncertainty row) is recorded per field where a source writes null, and a field may hold a range or a set
   of alternatives where the source gives one. (0b)
9. **The format describes itself in its own records (its self-hosting).** Types, tuple types, spaces,
   mappings, relation types and the catalogue live in a `schema` volume as ordinary records, with revisions
   and checkpoints like any other. The fixed core is small: the header, the record envelope, the checksum.
   Adding to the vocabulary is appending records, which is the growth rule of sec 1.

Also noted: a saved chained question is a rule-defined bracket (sec 2), and must say whether its result is
exact or a candidate filter.

Held back, with the reason: storing interiors as boundaries and rules, reconstruction networks with several
parents or cycles, adaptive coordinates and curvature, a representation discovery engine, a lattice of
representations (no rows, or lab analysis for UDMS, not format). Declined: "no single underlying
representation". The journal is the one authority, and that is what the damage and rebuild tests rest on.

**A note on the run of pastes.** The yield is falling: the engineering review changed the design; the first
Polyspace paste gave seven additions; this one gives nine smaller ones and a longer list of things with no
rows. The next useful information comes from building 0b and reading what the real data does, as Phase 0's
six schema surprises showed.

## 5f. Third Polyspace paste ("Mosaic", distributed identity): what goes into the design

Its centre (an object with no stored form, defined only by the agreement of partial views) is declined for
the same reason as before: the journal is the one authority. Its own reality check is right and kept: exact
recovery needs all the information to be stored somewhere; gains come only from real repetition and from not
reading what a question does not need. Five pieces are taken. All join J-4558.

1. **Every answer carries a status (its global reconstruction status).** One of: `unique`, `multiple` (rival
   answers, all returned), `partial` (some of it, with what is missing named), `inconsistent` (the records
   contradict; the contradiction is returned), `insufficient` (nothing stored settles it). This replaces the
   three outcomes of 5e item 2 and is the concrete form of "an answer says what is missing" (plan sec 3.8).
   To the `du` reader, hidden and nonexistent still look identical: `insufficient`, never "withheld".
2. **Obstruction records.** When an overlap check or a join fails, the reason is stored: which records, which
   field, what each says, how far the disagreement reaches. It is a `disputed` relation by `script` with that
   body. Rows: the five duplicate observation ids are the first.
3. **Depth of read (its progressive reconstruction).** The door takes a depth: `id` (does it exist),
   `envelope` (type, author, times, status), `body`, `full` (with blobs and shared blocks expanded). The
   index holds the envelope, so the first two never open the journal.
4. **A question names what it needs (its reconstruction topology, reduced to what is useful here).** Each
   catalogue row lists the volumes and projections a question kind depends on. The door opens only those,
   and if one is missing or quarantined it answers `partial` and says which part, instead of failing whole.
   This is damage tolerance per question.
5. **Relations given by a rule are not stored pair by pair.** "This tuple is in this scene" is implied by the
   scene pointer; "within ten minutes of" by the times. A `rel_rule` record states the rule, its version and
   its exceptions, and the door evaluates it locally. Stored `rel` lines are kept for what a source asserted
   or a script found. A rule-defined bracket (sec 2) is the same thing for groups.

Worth a separate lab job later, not format: **a recoverability map of Du's stores.** Its distinction between
repeated and complementary information, applied to `data/`: for each store, how much of it could be rebuilt
from the others, and what exists nowhere else. After the 11-20 wipe (F-5128) that is the list of what most
needs backing up.

Held back: erasure coding, reconstruction caches, route geometry and Pareto fronts, self-reorganising
representations, emergent axes beyond `mapping` records with status `candidate`.

## 6. Declined or held back

- **Branching history, stream reads, tamper-evident hash chains, a query language:** no present need.
- **A dependency on RDF, SHACL, GQL or Iceberg:** ideas borrowed, nothing imported.
- **"Du acquires new ways of finding":** live use, behind the Phase 3 ruling (plan sec 3.8 caution 3).
- **A fifteen-section specification before any code:** the five layers and the tests above are enough for
  Phase 0; the spec grows where the examples force it to.
