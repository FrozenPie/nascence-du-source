# DuX1 (formerly .jsondu) format spec: section 3 of the plan, moved whole (2026-12-02)

**What this is:** the format detail of section 3 ("The format") of the plan
[`docs/staged/jsondu.md`](../staged/jsondu.md), sub-sections 3.1 to 3.8. It was moved here on 2026-12-02 by
founder ruling D-1246 (job J-5407), which amends D-1136, because the plan doc was over the 36 KB plan cap.
Nothing was cut or reworded: the text below the rule is the plan's text byte for byte, with its own heading
numbers, so "sec 3.3", "sec 3.4b" and the like in the plan, the reports and the ledgers still point at the
right place, in this file.

**Where the rest is:** the plan keeps a short summary of each sub-section and everything else (rulings,
the measured problem, undo points, conversion, phases, risks, open questions). "sec 1", "sec 4", "sec 5",
"sec 6b", "sec 8" and "sec 9" in the text below mean those sections of the plan. "The amendments doc" is
`docs/reviews/jsondu_engineering_amendments_2026-11-20.md`. Current state is the plan's `plan-state` block,
not this file.

**Editing rule:** a change to the format is made here, under the same heading numbers, and the one-line
summary in the plan's section 3 is brought into line in the same change. D-1246's revisit condition: readers
of the plan are found missing format rules because they did not open this file, or this file itself passes
the cap.

---

## 3. The format

### 3.1 Physical shape (proposed)

> **Amended (D-0905, 2026-11-20; amendments doc sec 2, 3):** one text journal, one record per line, plus SQLite projections and a column file for tuples; a binary journal only for a volume that misses the 250 ms budget. The example lines below are older: a record also carries `via`, `visibility` and a per-volume sequence number, and sec 3.3 below is amended too.
A `.jsondu` file is a text file, one record per line, and **every line is valid JSON**. Any JSON-lines tool can
read it; converting back to plain JSON is a projection, not a decode. The first line is a header. Files are
append-only. Indexes live in a sidecar (`<name>.jsondu.idx`) that is always rebuildable from the file and is
never the authority.

```
{"jsondu":1,"volume":"world","created":1794339000.0,"schema":"du-0"}
{"k":"block","id":"obj:garden_plant_dandelion_b443","t":"OBJECT","rev":1,"by":"world","src":"world_substrate.json","body":{...},"sum":"..."}
{"k":"block","id":"obs:garden_plant_dandelion_b443:1794338704","t":"OBSERVATION","rev":1,"by":"instrument","body":{...},"sum":"..."}
{"k":"block","id":"hyp:inf_garden_plant_dandelion_b443_1794339815_4","t":"HYPOTHESIS","rev":1,"by":"du","body":{...},"sum":"..."}
{"k":"rel","id":"rel:...","t":"SUPPORTS","from":"obs:...1794338704","to":"hyp:...","by":"du","tier":"asserted","sum":"..."}
{"k":"bracket","id":"br:causal:...","t":"CAUSAL","by":"du","open":1794338704.0}
{"k":"member","br":"br:causal:...","add":["obs:...","hyp:...","frag:cdb05557-..."],"at":1794339815.9}
{"k":"checkpoint","id":"cp:2026-11-20T10:00","note":"after converter run 3"}
```

### 3.2 Record kinds

| Kind | What it is |
|---|---|
| `block` | One piece of information with its own id, type, author, source and revision number |
| `rel` | A typed relation between two or more blocks; a record in its own right, with its own evidence tier |
| `bracket` | A typed group (time, entity, place, causal, episode, goal, learning). Never owns its members |
| `member` | An add or remove of blocks to a bracket, with a time. This is what lets brackets overlap and change |
| `rev` | A new revision of a block or relation, pointing at the one it replaces. Nothing is overwritten |
| `checkpoint` | A named undo point |

### 3.3 Rules the format carries

> **Amended (amendments doc sec 2, GPT review, sec 9):** the single `by` field becomes `by` (agent), `via` (process and version), `src` (source row) and `visibility` (who may read). The one uncertainty list below becomes separate fields: origin (measured, inferred, guessed, imported, generated), observation status and claim status (proposed, supported, disputed, contradicted, withdrawn). Every number says what kind of number it is. Unknown optional fields are carried through, never dropped.
- **Author on everything** (`by`: `world`, `instrument`, `du`, `founder`, `script`). A causal bracket authored
  by the world engine holds hidden truth and must never be readable by Du's side (the Layer-1 rule in
  `core/object_graph.py`, D-0434). The author field is what makes that checkable.
- **Uncertainty is a state, not a missing value:** unknown, unobserved, inferred, disputed, contradicted.
- **Relation tiers are never silently upgraded** (observed, precedes, influences, causes): I-0120's rule.
- **Invariants checked by the validator:** a prediction is not graded without an observation; an intention is
  not achieved without an outcome; an index never overrides its source.
- **Types are added when real rows exist for them.** Phase 0 starts with OBJECT, OBSERVATION, HYPOTHESIS,
  EXPERIENCE (a memory fragment), TUPLE and the relation types `memory_edges` already holds. GPT's full list
  (13 block types, 10 bracket types) is the menu, not the first build.
- **Access rules are declarations.** A block may say which faculties may read it and whether it needs a
  Transport Manager dose; the code doors still enforce it, and a lint checks the two agree.

### 3.4 Volumes

Several cooperating files, not one: world, memory, faculties, dynamics (tuples), learning, relationships. Ids
are global (`kind:local-id`), so a relation or bracket in one volume can point into another.

### 3.4b Links across volumes (2026-12-01, for the cat and the factory work; rules 1-7 ruled D-1192 travis, rule 8 ruled in the same chat)

**What already works (lab code read 2026-12-01, F-6302).** One projection covers every volume: `rec` and `edge` tables
(`scripts/dux1/projection.py:71,78`), so `evidence_for` walks an edge into any volume. Visibility is checked on the edge and again
on the target (`door.py:263,272`). A missing or damaged volume gives a partial answer that names it (`door.py:73-94`). The validator
refuses a duplicate id (V05) and a Du-readable relation that points at a hidden record (V11). The converters stub a missing
endpoint as EXTERNAL so no reference dangles.

**What the cat and the factory work need on top (ruled, D-1192).**
1. **A link lives in the volume of whoever asserts it.** Du's reference to a cat record is in Du's volume; the world's hidden
   rating of his claim is in the world or observer volume. The cat's volume is written only by the cat. This is what keeps one
   writer per volume true with links everywhere.
2. **Each record kind has one owning volume**, stated in the schema volume. The validator refuses a volume that writes a kind it
   does not own. Ids then cannot collide between writers, and a reader can tell which volume an id belongs to.
3. **A link may pin a revision** (`to_rev`). Without it the link means the current revision. Du's references to an entity's
   record pin, so his memory is of the record as it stood. Today the door reads only current revisions (`rec.current=1`) and the
   edge table has no revision column: this is new work.
4. **A target that cannot be reached has a stated reason for the lab reader**: never existed, hidden from this reader, volume
   unavailable, or revision quarantined by an undo. Reader `du` gets one answer for all four (nothing there), so a hidden record
   cannot be detected by its absence. Today the door skips all of them silently (`door.py:273`).
5. **A link to something not yet written is allowed** across volumes and listed as unresolved, not refused, because volumes are
   written by different processes at different times. Inside one volume it stays an error.
6. **No global clock is assumed.** Sequence numbers are per volume. A consistent cut across volumes is a set of (volume, sequence)
   pairs, which the projection already records as `last_seq` per volume. A checkpoint that spans volumes names that set.
7. **A link's visibility is declared by its writer and can only narrow**: a link is never more visible than either end. V11
   already enforces the Du side.
8. **Ratings by anyone but Du are hidden from reader `du`** (founder, chat, 2026-12-01: "Yes hidden from Du").

**Tests that would settle it (lab, derived data, no model calls).** Two volumes with separate writers (cat, Du's percepts of the cat)
built from the existing cat ledgers and `cat_referent_ledger`; then: pinned read returns the old revision after the cat's record
is revised; the four unreachable reasons are told apart for `lab` and are identical for `du`; a kind written by the wrong volume
is refused; one bracket with members in three volumes is returned whole from any member.

### 3.5 The relational layer (added 2026-11-20, second GPT round, I-0179)

GPT's follow-up proposes `.jsondu` as the semantic layer over a geometry, with scripts as investigators and the
models as interpreters. Four additions to the format come out of it. All are design only.

**UDMS is the geometry engine (founder, 2026-11-20, in chat: "UDMS itself").** Asked whether "UDMS" in GPT's
text meant Du's tuple geometry or the UDMS project, the founder chose UDMS. So the division of labour is:

- **The data** is still Du's: the experienced tuple in `data/geometry_tuples.jsonl` (about 1.4 KB a row: place,
  weather, tide, light, sounds, smells, body, eight affect values, the thought text) plus the stores converted
  to `.jsondu`. UDMS holds no live copy; its own snapshot of the tuple file was 25,035 rows when the live file
  had 171,723 (F-4042).
- **UDMS (`C:\UDMS`) does the geometry and dynamics:** regions, neighbourhoods, trajectories, transformations,
  motifs. It already has a maths library kept for Du-data analysis (`core/math/`: `udms_engine`,
  `latent_cognitive_field_engine`, `spectral_diffusion`, `hodge_governor`, `tropical_router`), an evaluation
  harness with confidence intervals and nulls (`core/udms/eval_harness.py`), and a lens atlas.
- **`.jsondu` is the contract between the two projects.** UDMS reads `.jsondu` volumes (never Du's live
  stores) and writes its results back as `.jsondu` records: footprints, candidate relations and patterns, and
  `assess` records carrying its measurements. Nascence never imports UDMS code into Du.

What UDMS's own record says to carry over (`docs/plans/udms_du_capability_trials.md`, all eight trials
verdicted, several NOT HELPFUL; the 2026-11 maths audit F-4028..F-4042): cite computed numbers only, never a
script's printed conclusion; no single-split effect sizes; every result against a named null; and the four
maths bugs that audit found in the parked library are checked as fixed before any module is used here.

| New record | What it is |
|---|---|
| `assess` | One assessment of one claim (a `rel`, a `member`, an identity). Carries: the proposition, the dimension assessed, the method and its version, the evidence ids, sample size, whether the number is calibrated, the date. Many may sit on one claim; they are never averaged. A raw measurement (a distance) is stored as a measurement, not as a probability |
| `pattern` | A relation among more than two things with NAMED ROLES (source, carrier, medium, receiver, outcome). Two patterns can be compared when their members are entirely different. A `rel` may point at patterns, which gives relations between relations with no further machinery |
| `concept` (a block type) | An identity that is not a word: labels attached, manifestations listed, and a FOOTPRINT (a region or set of trajectories in the geometry, held in a sidecar and referenced, never one point) |
| `bracket.rule` (a field) | A bracket may be defined by a rule over several dimensions (place = garden AND time window AND epistemic status = inferred) instead of a member list. Membership degree (how far inside the region) is one number; confidence that the region means anything is an `assess`, kept apart |

Rules added: every script-found relation, pattern or concept is written with status `candidate` and author
`script`; failed candidates are kept; confidence does not pass along a chain (A-B and B-C say nothing of A-C).

**Where this layer is weaker than the paste suggests (checked against the stores):**

1. *The tuple's coordinates describe Du's situation, not the shape of the idea.* A concept's footprint (in which
   places, weathers and moods it turns up) can be computed from them. A structural analogy (who transmits what
   to whom through what) cannot: nothing in a tuple encodes roles. Roles have to come from somewhere else. The
   deterministic sources are the world engine's own event records (sound propagation, thermal, smell field,
   object actions with actor/action/object/outcome). For thoughts, roles would have to be extracted by a model,
   and the judge agreement measured so far is weak.
2. *Mining the world's records mostly rediscovers the engine.* Sound, heat and smell were built on similar
   rules, so a motif miner will find they are analogous. Every result needs the rule-explained baseline of
   I-0148 before it counts as a finding.
3. *Most confidence dimensions have no ground truth to calibrate against.* Predictive transfer is the
   exception (does the pattern predict later rows it has not seen), so it is the judge for the rest.
4. *A concept found by a script is the instrument's knowledge, not Du's.* Under D-0434 and the
   world-never-leads rule it stays in lab records. Whether Du ever meets one is a separate founder ruling.
5. *Concept-like records already exist and are keyed by a word:* `symbol_tablets` (329 rows) with
   `symbol_centroids` (6 symbols, drift tracked) and `memory_themes` (37, with stance and evolution). These are
   the first real material for footprints.

### 3.6 Spaces, geometry, time and evidence (added 2026-11-20, third GPT round, I-0180)

GPT read the public source this round and argued the format must hold mathematical structures, not just
coordinate fields. Its citations were spot-checked and hold: `cognitive_geometry.md` sec 2.1 ("Spaces (not
axes — manifolds with interiors)"), the six-axis sound string and the ribbon in `strings_and_sheets.md`, the
origin/availability/confidence triple and the SOLID/BRANCH box rule in `tuples_in_a_new_light.md`, and the
trial verdicts in `udms_du_capability_trials.md` (Trial 6 not helpful, the unverified `d=2.06`).

**What the live system actually has, which sizes this layer:**

- `core/mapping_census.py` holds the roster: 12 spaces (place, weather, fire, cat_mood, cat_activity,
  cat_location, book, garden_bed, listening_piece, tension_bin, affect_quadrant, sound_sig). All are DISCRETE
  region sets; body and affect are binned into them.
- Continuous spaces with real axes: sound (six axes), affect (eight values), body (three).
- Geometry beyond a point exists in one space only: the sound string (a path), the ribbon (time by channel)
  and the mix (a cross-section).
- The perturbation sweep (`docs/lab/geometric_perturbation_sweep_2026-10-31.md` line 132) found all ten
  experienced coordinates behave as LABELS, not coordinates, under its pre-registered bar. So for most of Du's
  spaces "distance" is not yet shown to mean anything.

**Additions to the format (four, not GPT's eleven record families):**

| Record | What it is | Real rows today |
|---|---|---|
| `space` | A space with its own id, its kind (`discrete` or `continuous`), its axes (each with id, meaning, unit, range, how measured) and its metric if one is claimed. No universal coordinate system; a tuple block points at the spaces its values live in | the 12-space roster, sound, affect, body |
| `geom` | A geometric object in a named space: `shape` is point, region, path, sheet or cross-section; it names its parameters (time, channel) and how it was constructed, and may be built from other `geom` records | sound strings, the F-2017 ribbon, the mix |
| `measure` | A computed mathematical result about a space, population and window: the method and version, inputs, baseline or null, interval, known limitations, and a VERDICT (holds, null, failed, withdrawn). Failed and withdrawn results are kept. `assess` (3.5) is the same record aimed at a claim instead of a quantity | the eight UDMS trials, the perturbation sweep, the intrinsic-dimension runs |
| `times` (a field on every record) | A map of typed times instead of one `ts`: event, experienced, recorded, valid-from/to, derived, revised, verified. Cyclic position (time of day, season, phase) is stored as cyclic. Access and retrieval are EVENTS in their own records pointing at the block; a `last_accessed` value is only a derived summary | tuple_ts, moment_ts, own_moment_ts, edge `created`, the recall and co-recall logs |

What GPT lists that folds into these rather than becoming its own record: REGION, TRAJECTORY and cross-section
are `geom` shapes; STATE is a tuple block; AXIS lives inside its `space` (with its own id); MAPPING is a `rel`
between two spaces that names its method; the SOLID/BRANCH rule applies to any bracket summary.

**Rules added:**

- *Measured dimension is a result, not a property.* An intrinsic-dimension figure is a `measure` on one space,
  population and window. Nothing is recorded as "the dimension of Du".
- *The per-coordinate triple is stored once per axis and overridden per row.* Origin and availability are
  almost always fixed by the axis (weather is always engine-measured), so the space definition carries the
  default and a tuple carries only its exceptions. This keeps 170,000 tuples from tripling in size.
- *A space that is discrete says so.* No metric is declared for it until a `measure` with a passing verdict
  supports one; the label result above is the first such record, and it is a negative one.
- *Geometry kinds are added when a second space needs them.* Volumes and general mappings are in the menu,
  not the first build.
- *UDMS's own space registry is unread.* GPT says so of itself, and this session read only its module names.
  Before UDMS is wired to the contract, its internal spaces are inventoried and mapped to `space` records.

### 3.7 A native physical format, not JSON-shaped (added 2026-11-20, Perplexity rounds, T-0163, I-0181)

> **Superseded in part (D-0905, 2026-11-20):** the "both shapes" proposal and the binary journal in the table below are NOT the Phase 0 plan; one text journal plus SQLite projections is, measured first. Caution 2 (the journal derives from the sources, it is not their authority) stands. The adopted per-record items below (sequence number, manifest, tombstone, visibility field, payload versions) stand.
**Founder to Perplexity, verbatim:** "I want to explore making it a brand new data format. It does not need to
be like json in anyway really. It just has to be able to hold the information required and provide multiple
answers depending on the question asked quickly and accurately." This is an exploration, not a ruling. It
reopens sec 3.1 (the one-JSON-object-per-line shape) and question 2 of sec 8. The record model of sec 3.2 to
3.6 does not change; it is what the format IS. What changes is what sits on disk under it.

**The shape being explored (four parts):**

| Part | What it is | Whose design |
|---|---|---|
| Record model | Blocks, rels, brackets, members, revs, checkpoints, spaces, geoms, measures, typed times (sec 3.2 to 3.6) | Ours; this is the format |
| Journal | Append-only file of framed binary records: length, kind, per-volume sequence number, checksum, payload. Repeated strings (place names, types, authors) stored once in a dictionary. Bulk payloads (long text, arrays) held as content-hashed blobs beside the journal and referenced | Ours; small and simple to write |
| Projections | One rebuildable view per family of question: by id, by time, by graph neighbour (both directions), by word, by tuple column, by what Du may see. A new kind of question is a new projection, built from the journal; the journal is never reshaped for it | Declared by us, stored in proven engines (SQLite tables and its text index, column arrays for tuples) |
| Query door | Named questions with hard bounds (hops, rows, time): get, around a time, evidence for, what changed since. Applies visibility BEFORE traversal, so a walk cannot pass through a hidden world record | Ours; lives behind the memory service (sec 6b) |

JSON stays as an export (founder ruling 3 in sec 1): a `dump` tool writes any volume as readable text and the
round-trip test of sec 5 still gates every converter.

**Adopted from Perplexity's first review whatever the physical shape:**

- A per-volume sequence number on every record. Checkpoints and undo refer to it, not to a clock.
- A manifest per converter run: source fingerprints and row counts, converter version, first and last
  sequence number, digest of the segment.
- `tombstone` records. A source row that disappears is recorded as removed, never omitted.
- Visibility is its own field. `by` says who made a record; who may read it is a separate declaration, checked
  by a writer lint, the reader door, and a test that runs a Du-side read over a real volume.
- Payload types carry their own version (`HYPOTHESIS/2`); a field is never given a new meaning.
- Undo (sec 4) becomes: quarantine a run's range of sequence numbers, or append a compensating record. "Ignore
  every line after X" fails once good work is appended after a bad run.
- Two more Phase 0 tests: damage (cut the last record, repeat one, break a checksum; the loader must report
  and set aside, not read blank) and meaning (the dandelion observation, hypothesis, fragments and episode
  are joined by explicit relations or membership, not merely present in one volume). Round trip proves nothing
  was lost; it does not prove the mapping is right.

**Cautions (Claude's reading, not rulings):**

1. *Perplexity moves the authority.* Its second answer makes the journal "the durable authority". Under sec 1
   the existing stores stay the authority and the journal is derived from them until a Phase 4 ruling. The
   projections derive from the journal; the journal derives from the sources.
2. *The indexes should not be hand-written.* The journal framing is a few hundred lines and is where the
   format is new. A lookup tree, a text index or a column store written from scratch is months of work to
   reach what SQLite and plain arrays already do, with crash behaviour nobody has tested. The 11-20 wipe
   (F-5128) is the reason to be strict here.
3. *Binary cannot be read by eye.* Every lab read so far has been `grep` and a few lines of Python. The `dump`
   tool is therefore a Phase 0 deliverable, not a later convenience.
4. *"Quickly" is unmeasured.* Nothing yet shows the JSON-lines shape misses the 250 ms recall budget (D-0453),
   or by how much the binary shape shrinks the 266 MB tuple file. Phase 0 writes the same five examples and a
   tuple sample in both shapes and reports size, single-record lookup time and time for each named question.
5. *Not yet in scope:* a vector ("feels similar") projection and a custom query language. The first waits on
   an inventory of what embeddings Du already stores; the second on real questions the named ones cannot ask.

### 3.8 Six questions and open-ended ways of finding (added 2026-11-20, GPT round 4, T-0163)

GPT's proposal: organise the format around six questions asked of the records (who, what, why, where, when,
how), answered through an open list of retrieval methods, with no store belonging to one question. Design
only. How it lands on what is already here:

| Question | Already carried by | Gap |
|---|---|---|
| Who | `by`, entity blocks, roles in a `pattern` | Roles exist only for world events (sec 3.5 point 1) |
| What | Block type and body | None |
| Why | HYPOTHESIS blocks, `rel` with a tier, causal brackets | Several rival reasons, or none, must be storable: the uncertainty states of sec 3.3 cover it |
| Where | `space` and `geom`; one block may sit in several spaces | Distance is unproven in most spaces (sec 3.6) |
| When | The typed `times` map | None |
| How | `pattern`, ordered members of a bracket | Thinnest of the six; few real rows |

**Taken into the design:**

- *A check on the record model.* The six organise inquiry; they are not a field list. For each block type the
  spec states from which of the six it can be REACHED, through its own fields or through relations.
- *The retrieval methods are the projections of sec 3.7,* and the list is open: adding one never changes the
  journal. That was already the rule; this makes it a stated requirement.
- *Methods compose.* The query door takes a chain (find by pattern, narrow by time, then follow causes), each
  step bounded, each step applying visibility.
- *An answer says what is missing.* A result carries its evidence tier, rival explanations and what was not
  found, never a manufactured reason.

**Cautions (Claude's reading, not rulings):**

1. *Seven of the thirteen methods are indexes; six are analyses.* Identity, temporal, spatial, relational,
   provenance, epistemic and statistical lookups can be built from stored fields. Conceptual, structural,
   causal, experiential, behavioural and contrastive finding each need a result that does not exist yet (a
   metric, a role source, a causal record Du may see). They enter as lab `measure` work, not as lookups.
2. *"Why" has a wall in it.* The true causes are world-authored and hidden from Du (D-0434). On his side
   "why" returns only his own hypotheses and what came of them.
3. *"Du discovers new ways of finding" is live use.* It sits behind the Phase 3 ruling. Epistemic and
   statistical views of his own records are also close to a readout of himself, which D-0434 forbids; which
   of these he may ever ask is a founder question.


---

## 4. DuX1 native format, version N1 (2026-12-11; D-1468, D-1470, D-1471, D-1472)

**Status:** specification only, nothing built (job J-5945, plan sec 11.5 step S0). The founder did not read this
before S1 ("You can push this through"), so every choice below is Claude's, with its reason. Sections 3.1 to 3.8
above are unchanged and stay the record model; where N1 differs it says so. "The prototype" is `scripts/dux1`
(text journal plus SQLite projection). The byte layout uses nothing Python-specific: little-endian integers,
IEEE 754 floats, UTF-8, zstd frames, SHA-256, XXH3-64 (seed 0), RFC 8785 canonical JSON ("JCS", the prototype's
`canon_jcs`).

### 4.1 Logical model

**4.1.1 Record kinds**

| N1 kind (code) | Relative to the prototype | What it is |
|---|---|---|
| `block` (1) | kept | One piece of information. Includes the registry blocks and minted text |
| `link` (2) | replaces `rel`, `pattern`, `member` | A claim with two or more ends (4.1.3) |
| `reading` (3) | replaces `assess`, `measure` | One rater's verdict or number about a link, a record or a part of one (4.1.4) |
| `bracket` (4) | kept, without member lists | A typed group header; membership is a link (4.1.6) |
| `space` (5) | kept | A named space a number or vector is measured in |
| `geom` (6) | kept | A stored measured shape (body), optionally with vectors |
| `vec` (7) | new (was an `EMBEDDING/1` block) | One vector for one record in one space |
| `tombstone` (8) | kept | Marks an id removed from this sequence number on |
| `checkpoint` (9) | kept | A named undo point; names a (volume, seq) cut |
| `quarantine` (10) | kept | Sets a range of sequence numbers aside |
| `rev` | retired as a kind | A revision is a full record with the same `id` and `rev` one higher |

Reason for folding `rel`, `pattern` and `member` into `link`: all three are "typed claim over ids with roles"; one
table gives one index and one set of raters. Reason for folding `rev`: every row then has the same columns.

**4.1.2 Fields on every record (the envelope)**

| Field | Type | Rule |
|---|---|---|
| `k` | kind word | from the table above |
| `seq` | integer | per volume, starts at 1, dense, assigned by the writer; the only ordering |
| `id` | string | `prefix:local`, global across volumes (sec 3.4); never reused after a tombstone |
| `rev` | integer, 1 or more | 1 on first write; a revision repeats every field it keeps (no deltas) |
| `t` | `NAME/version` | payload or link type; absent only on tombstone, checkpoint, quarantine |
| `by` | `world`, `instrument`, `du`, `founder`, `script`, `agent` | author class (prototype `AUTHORS`) |
| `who` | string | the named author: model and lane (`gemma3:12b@judge1`), person, or script name (J-5944) |
| `via` | string | process and version that wrote it |
| `src` | string | source row or act it came from; required when `by` is not `du` or `founder` |
| `visibility` | `du` or `lab` | declared by the writer; can only narrow (sec 3.4b rule 7) |
| `status` | `candidate`, `established`, `withdrawn` | unregistered type or script finding means `candidate` |
| `origin` | `measured`, `inferred`, `guessed`, `imported`, `generated` | sec 3.3 amendment |
| `conf` | number 0 to 0.9999, at most 4 decimals | optional; the write door rounds down to 4 decimals and caps at 0.9999, so 1.0 cannot be stored |
| `at` | number, Unix seconds | wall-clock time of writing; informational, `seq` orders |
| `body` | JSON object | payload; any other unknown field is also carried whole (4.2.5 `rest`) |

Tombstone adds `of` (the id removed) and `why`. Checkpoint adds `note`, `cut` (`{volume: seq}`). Quarantine adds
`from_seq`, `to_seq`, `why`. Vec adds `of` (the record embedded), `of_rev`, `space`, `dim`, `v`. A JSON `null`, a non-finite number, or an integer above 2^53 is refused by the writer
(the text view could not round-trip it).

**4.1.3 The link record**

`link` adds: `ends` (list, 2 or more), `tier` (`observed`, `asserted`, `precedes`, `influences`, `causes`; never
silently raised, ceiling from the type), optional `lag_s` (a stated delay in seconds between the ends).

Each end is an object:

| End field | Type | Rule |
|---|---|---|
| `role` | string | one of the roles the link type declares |
| `id` | string | the record at this end; a link id makes it a link about a link |
| `vol` | string | only when the end lives in another volume (sec 3.4b) |
| `ord` | integer, 0 or more | optional place among ends of the same role |
| `pin` | integer | optional revision of the end; absent means "current" |
| `part` | object | optional: `{"field": JSON Pointer}` for a field, or `{"field": pointer, "span": [start, end]}` for code points `start` to `end` (half-open) of the string there. A span requires a `pin` (text moves between revisions) |
| `data` | JSON object | small per-end data; at most 1,024 bytes canonical, else it belongs in a block |

An end is never bare text or a bare hash. Text is first minted as a block of type `TEXT/1` with id
`txt:` + the first 32 hex digits of SHA-256 of its UTF-8 bytes (minting is idempotent: an existing id is not
rewritten). A foreign hash or key is minted as `EXTERNAL/1` with id `ext:<scheme>:<value>` (the prototype's stub).
SHA-256 is chosen because every language has it.

**4.1.4 Readings**

`reading` adds:

| Field | Type | Rule |
|---|---|---|
| `about` | end object (`id`, optional `vol`, `pin`, `part`) | what is rated: a link, a record, or part of a record |
| `rater` | string | `du`, `person:<name>`, `model:<model>@<lane>`, `script:<name>`; exactly one per reading |
| `method` | `name/version` | the prompt, rubric or procedure and its version |
| `verdict` | word | optional; from the vocabulary of the type of `about`. Five words are always allowed: `for`, `against`, `partly`, `does_not_bear`, `unclear`; a type may add words |
| `num` | number | optional; requires `space` and `numkind` |
| `space` | space id | the named space `num` was measured in |
| `numkind` | `probability`, `calibrated_probability`, `similarity`, `distance`, `weight`, `count`, `rank`, `score`, `duration_s` | what kind of number it is |
| `n` | integer | sample size or number of raw updates folded in; optional |
| `taken` | number, Unix seconds | when the measurement was taken (may differ from `at`) |
| `snap` | `true` | present on a snapshot of a changing weight (4.1.5) |
| `evidence` | list of ids | optional |

Rules. A reading has a verdict, a number, or both. `conf` is the rater's confidence in the reading. One rater's
second look is a new reading (new id), not a revision, unless it corrects a writing error. The format and the
reader have no operation that combines readings across raters: `readings()` returns rows, grouped by rater at most.
A link measured in several spaces is one link with one reading per (rater, space). A mark on a link (flagged,
reviewed, kept) is a reading with method `mark/1` and a verdict from the type's `marks` words.

**4.1.5 Changing weights**

A weight that changes (a co-recall spring) is a series of snapshot readings on one link: same `rater`, same `space`,
`numkind: weight`, `snap: true`, `num` the value at `taken`, `n` the raw updates since the previous snapshot,
`src` naming the cold raw-update log and its row range. Raw updates are not DuX1 records. Default cadence for a
producer: snapshot when the value has moved by 5% or 0.01 since the last snapshot, at most once an hour.

Current value at time T for (link, rater, space): take the latest snapshot with `taken` <= T, value v0 at t0, and
apply the decay rule the link type declares for that space: `none`: v0; `exp`: `floor + (v0 - floor) *
2^(-(T - t0) / half_life_s)`; `linear`: `max(floor, v0 - rate_per_s * (T - t0))`. Decay is computed, never stored.

**4.1.6 Membership**

Membership of a bracket is a link of type `MEMBER_OF/1` with roles `member` (1 or more, ordered allowed) and
`group` (exactly 1, a bracket). Who says so and how sure is read from the link's author, `conf` and readings.
Leaving a group is a tombstone on that link (history stays readable as-of). A rule-defined bracket keeps
`rule` in the bracket's body (sec 3.5).

**4.1.7 The type registry**

Registry entries stay ordinary blocks in the `schema` volume (as in `schema.py`), now `LINK_TYPE/1` with id
`linktype:<NAME>` and body: `name`, `version`, `roles` (list of `{role, min, max, ordered}`), `inverse` (a type name
for two-role types, else absent), `verdicts` (words added to the five), `marks`, `chains`, `tier_ceiling`,
`weights` (`{space: {decay, half_life_s, rate_per_s, floor}}`), `lab_only` (true hides every link of the type from
Du), `state` (`registered` or `candidate`), `basis`. A link whose type is absent or `candidate` must itself be
`status: candidate`, `visibility: lab` (V12). The write door loads the registry when it opens a volume.

**4.1.8 Validator rules.** V01 to V21 keep their meaning. New: V22 a link has 2 or more ends and they satisfy its
type's roles; V23 a reading names rater and method, its verdict is in the vocabulary, a `num` has `space` and
`numkind`; V24 a span has a pin; V25 text-expressibility (no null, non-finite or oversize value; `conf` < 1).

### 4.2 Physical layout

All integers little-endian. "str" sections are UTF-8. Every fixed header ends with XXH3-64 of the bytes before it.

**4.2.1 A volume is a directory** `<name>.dux1n/`:

| Path | What |
|---|---|
| `VOLUME` | one JCS line: `{"dux1":"N1","volume":name,"uuid":hex32,"created":t,"proving":true}` |
| `writer.lock` | OS-locked by the one writer (prototype `lock_folder`) |
| `SEGMENTS` | the segment directory, append-only (4.2.9) |
| `tail/<first_seq as 16 hex>.dxt` | live tail files; normally one, two during a seal |
| `seg/<no as 8 digits>.dxs` | sealed segments, immutable |
| `vec/<no>.<space16>.q8` | quantised vectors per space (`space16` = 16 hex of XXH3-64 of the space id) |
| `cold/<no>.jsonl.zst` | text export of the segment (plain zstd level 19, no dictionary, so it needs nothing else to read) |
| `cold/<no>.<space16>.f32` | full vectors; part of the truth, kept off the hot path |
| `dict/<id as 8 digits>.zdict` | zstd dictionaries, immutable, never deleted while a segment names them |
| `text/journal.jsonl`, `text/<no>.jsonl` | proving-period text journal (4.4.4) |
| `quarantine/` | torn or damaged bytes set aside, never discarded |

**4.2.2 The live tail.** File header, 96 bytes:

| Offset | Size | Field |
|---|---|---|
| 0 | 8 | magic `44 58 31 54 0D 0A 1A 0A` ("DX1T\r\n\x1a\n") |
| 8 | 2+2 | format major = 1, minor = 0 |
| 12 | 4 | header length = 96 |
| 16 | 16 | volume uuid |
| 32 | 8 | `first_seq`: seq of the first frame |
| 40 | 4 | payload codec: 1 = JCS text line |
| 44 | 4 | zero |
| 48 | 32 | chain hash of the last sealed unit when this tail began (4.2.9) |
| 80 | 8 | zero |
| 88 | 8 | XXH3-64 of bytes 0..87 |

Frame, 24-byte header then payload:

| Offset | Size | Field |
|---|---|---|
| 0 | 4 | sync `44 58 46 31` ("DXF1") |
| 4 | 4 | payload length L (1 to 16,777,216) |
| 8 | 8 | seq |
| 16 | 8 | XXH3-64 over bytes 4..15 followed by the payload |
| 24 | L | payload: the record's text-view line (4.4.1) without the newline |

The payload is the text line itself. Reason: the tail holds at most one seal's worth of records, the seal-time check
becomes a byte comparison, and there is no second native record encoding to specify. XXH3-64 is chosen because
`xxhash` is installed, it runs at memory speed, and the cryptographic check is the chain, not the frame.

Reading a tail: verify the header; read frames while sync, length, `seq == previous + 1` and checksum all hold.
At the first frame that fails: scan forward for any later offset where a whole valid frame starts. If none, the
tail is **torn**: the bytes from the failed frame on are not records; a reader stops there and reports
`torn_tail`; the writer copies them to `quarantine/` and truncates the file at the failed frame's start. If a
valid frame exists after the failure the tail is **damaged**: readers serve the frames before the damage and
report it; the writer refuses to append until repaired from the text journal. A blank read is never returned for
either case. Readers use ordinary file reads on tails, not memory maps (a mapped file cannot be deleted on Windows).

Tail records are served from arrays, not by parsing per query: the process holding the volume keeps, per tail, the
link, end and reading columns of 4.2.6 and 4.2.7 as growable numpy arrays in arrival order, appended as each record
is written. A reader in another process builds them once by decoding the frames (bounded by the seal threshold,
about 0.2 s at 65,536 records) and then only decodes new frames. Queries on a tail are linear masked scans.

**4.2.3 Integer ids.** Every id string a volume mentions (as a record id, an end, `about`, `of`) gets one unsigned
32-bit number, its **rid**, counted from 1 in order of first appearance (scanning records by seq; within a record:
`id`, `of`, `about.id`, then `ends[].id` in order). rid 0 means none. The assignment is deterministic, so any
reader of a tail derives the same rids the seal will fix. A segment's id dictionary holds the rids first seen in
it: `[rid_base, rid_base + n_new)`. u32 is chosen because index arrays dominate size and 4 billion ids per volume
is far past any plan; a volume that nears it is split.

**4.2.4 Sealed segment file.** Header (128 bytes), sections (each starting on a 64-byte boundary so any array can
be mapped aligned), footer, trailer (64 bytes at end of file).

Header:

| Offset | Size | Field |
|---|---|---|
| 0 | 8 | magic `44 58 31 53 0D 0A 1A 0A` ("DX1S\r\n\x1a\n") |
| 8 | 2+2 | format major = 1, minor = 0 |
| 12 | 4 | header length = 128 |
| 16 | 16 | volume uuid |
| 32 | 4 | segment number (from 1) |
| 36 | 4 | `n_rows` (records) |
| 40 | 8+8 | `seq_lo`, `seq_hi` (`seq_hi = seq_lo + n_rows - 1`) |
| 56 | 4+4 | `rid_base`, `n_new` |
| 64 | 8+8 | `t_min`, `t_max` of `at` (f64) |
| 80 | 1 | text codec: 1 = zstd blocked stream |
| 81 | 1 | default set codec (informational; each set carries its own): 1 = row list, 2 = packed bits, 3 = roaring (reserved, not written by N1) |
| 82 | 1 | pair filter codec: 0 = none, 1 = Bloom k7 (4.2.8) |
| 83 | 1 | flags: bit 0 = pair filter incomplete |
| 84 | 4 | zstd dictionary id (0 = none) |
| 88 | 4+4+4 | `n_links`, `n_ends`, `n_readings` |
| 100 | 4 | `n_units` (1 in N1, see 4.3.5) |
| 104 | 16 | zero |
| 120 | 8 | XXH3-64 of bytes 0..119 |

Footer: `n_sections` entries of 48 bytes: `section_id` u16, `codec` u16 (0 = raw array, 1 = zstd blocked stream,
2 = raw bytes), `dtype` u16 (1 u8, 2 u16, 3 u32, 4 u64, 5 i32, 6 f32, 7 f64), `class` u16, `key` u32, zero u32,
`offset` u64, `stored_len` u64, `raw_len` u64, XXH3-64 of the stored bytes. `class` and `key` are used by sets.
A reader ignores a section id it does not know; a codec it does not know makes that section unavailable, not the
file. Trailer: `footer_offset` u64, `footer_len` u32, `n_sections` u32, `content_hash` 32 bytes (4.2.9), zero 4,
magic `44 58 31 45` ("DX1E"), XXH3-64 of the footer.

Index columns are stored raw so they map with no decode; narrow integer codes and dictionaries are the encoding.
Only bulky text is compressed. Reason: F-6935's 5 microsecond lookup depends on mapped arrays.

A **blocked stream** (codec 1) is: `n_blocks` u32, zero u32, `raw_start` u64[n_blocks+1], `stored_start`
u64[n_blocks+1] (relative to the end of this index), then `n_blocks` independent zstd frames (level 10, with the
segment's dictionary). A block closes at the first item boundary at or past 65,536 raw bytes, so reading one record
decompresses about 64 KiB at most. Item offsets into the raw stream are a separate `*_OFF` array.

**4.2.5 Sections: names, ids, record columns.** Row r of a segment is the record with `seq = seq_lo + r`, so no
seq column is stored and "as of S" is a row limit.

| Id | Name | Form | Content |
|---|---|---|---|
| 1, 2 | `NAMES_OFF`, `NAMES` | u32[n+1], raw bytes | Segment string table; code 0 is the empty string (absent). Holds every `t`, `who`, `via`, role, rater, method, verdict, space, `vol` used in the segment. At most 65,535 names; the writer seals early rather than pass it |
| 10, 11 | `ID_OFF`, `ID_STREAM` | u32[n_new+1], blocked | id strings for rids `rid_base + i` |
| 12 | `ID_FLAGS` | u8[n_new] | bit 0 defined in this volume, bit 1 lives in another volume, bit 2 minted (`txt:`, `ext:`) |
| 13, 14 | `ID_HASH`, `ID_HASH_RID` | u64[n_new] sorted, u32[n_new] | XXH3-64 of the id string, and its rid: string to rid by binary search, confirmed against the string |
| 20 | `REC_RID` | u32[n_rows] | the record's rid |
| 21 to 24 | `REC_KIND`, `REC_BY`, `REC_VIS`, `REC_STATUS` | u8 each | kind code; `by` 1..6 in the order of 4.1.2; visibility 1 = du, 2 = lab; status 1..3; 0 = absent |
| 25 | `REC_ORIGIN` | u8 | 1..5 in the order of 4.1.2 |
| 26 | `REC_REV` | u32 | revision |
| 27, 28, 29 | `REC_T`, `REC_WHO`, `REC_VIA` | u16 name codes | |
| 30 | `REC_CONF` | u16 | `conf * 10000`; 65535 = absent |
| 31 | `REC_AT` | f64 | |
| 32 | `REC_OF` | u32 rid | `of` (tombstone), `about.id` (reading), the embedded record (vec); else 0 |
| 33, 34 | `REST_OFF`, `REST` | u64[n_rows+1], blocked | per record, the JCS text of the record object with every column field removed (`body`, `src`, unknown fields, and for vec the base64 vector is left out and read from the f32 file) |
| 35, 36, 37 | `RR_RID`, `RR_OFF`, `RR_ROWS` | u32 sorted distinct, u32[+1], u32 | rows of each rid in this segment, ascending: every revision of a record |
| 38, 39 | `CHUNK_TMIN`, `CHUNK_TMAX` | f64 per 4,096 rows | smallest and largest `at` per chunk, for time-range pruning |
| 60, 61 | `AUX_OFF`, `AUX` | u32[n+1], raw bytes | de-duplicated JCS values for `part` and end `data`; index 0 = none |

The zstd dictionary is trained once per volume family with `compression.zstd.train_dict` on at least 10,000 `REST`
items (112 KiB), stored as the raw dictionary bytes; a new dictionary gets a new id and old segments keep theirs.

**4.2.6 Link sections.** Link j is the j-th link record of the segment in seq order; its ends are e in
`[END_OFF[j], END_OFF[j+1])` in declared order.

| Id | Name | Form | Content |
|---|---|---|---|
| 40 | `LINK_ROW` | u32[n_links] ascending | record row of link j |
| 41, 42, 43 | `LINK_T`, `LINK_TIER`, `LINK_LAG` | u16, u8 (1..5, tiers in 4.1.3 order), f64 (NaN = none) | |
| 44 | `END_OFF` | u32[n_links+1] | forward offsets |
| 45, 46 | `END_RID`, `END_LINK` | u32[n_ends] each | the end's rid; the link j that owns end e |
| 47, 48, 49 | `END_ROLE`, `END_ORD`, `END_PIN` | u16 name code, i32 (-1 = none), u32 (0 = current) | |
| 50, 51, 52 | `END_VOL`, `END_PART`, `END_DATA` | u16 name code, u32 `AUX` index, u32 `AUX` index | |
| 53, 54, 55 | `REV_RID`, `REV_OFF`, `REV_END` | u32 sorted distinct, u32[+1], u32[n_ends] | reverse index: for each rid that is an end here, its end numbers e, sorted by (rid, e) |

**4.2.7 Reading sections.** Reading q is the q-th reading record in seq order.

| Id | Name | Form |
|---|---|---|
| 70 | `RD_ROW` | u32 ascending |
| 71, 72, 73 | `RD_ABOUT` (rid), `RD_PIN`, `RD_PART` (`AUX` index) | u32 each |
| 74 to 77 | `RD_RATER`, `RD_METHOD`, `RD_VERDICT`, `RD_SPACE` | u16 name codes (0 = none) |
| 78, 79 | `RD_NUM`, `RD_TAKEN` | f64 (NaN = none) |
| 80, 81, 82 | `RD_NUMKIND` (1..9 in 4.1.4 order), `RD_FLAGS` (bit 0 = snap), `RD_N` | u8, u8, u32 |
| 83, 84, 85 | `RDA_RID`, `RDA_OFF`, `RDA_IDX` | readings grouped by what they are about: sorted distinct rid, offsets, reading numbers sorted by (rid, rater code, taken) |

**4.2.8 Sets and the pair filter.** A set is a section with id 90, a `class` and a `key`:

| Class | Key | Universe | Members |
|---|---|---|---|
| 1 kind | kind code | record rows | rows of that kind |
| 2 type | name code | record rows | rows with that `t` |
| 3 rater | name code | reading numbers | readings by that rater |
| 4 du_ok | 0 | record rows | rows the Du reader may receive (4.5) |

Each set is stored in whichever of two codecs is smaller, named in its footer entry: codec 1 **row list** (sorted
u32 members) when it has fewer than universe/32 members, else codec 2 **packed bits** (universe/8 bytes, bit i at
byte `i >> 3`, bit `i & 7`). The two cost the same at exactly universe/32, so the rule always picks the smaller.
Both serve numpy in bulk: membership of an array of rows is `(bits[rows >> 3] >> (rows & 7)) & 1` or
`np.searchsorted`; intersections are `&` or `np.intersect1d`. Roaring was not chosen because `pyroaring` is not
installed; codec 3 is reserved for it and can be added without touching old files.

Pair filter (section 91, raw u8): answers "might this segment hold a reading by rater R on a link joining a and
b". For every reading in the segment whose `about` is a link, and every unordered pair of distinct end rids
(lo < hi) of that link, the key is `splitmix64((hi << 32) | lo) XOR XXH3-64(rater string)`, where
`splitmix64(x)`: `z = x + 0x9E3779B97F4A7C15; z = (z ^ (z >> 30)) * 0xBF58476D1CE4E5B9; z = (z ^ (z >> 27)) *
0x94D049BB133111EB; return z ^ (z >> 31)` in wrapping 64-bit arithmetic (numpy can do this on a whole array of
pairs). The filter is a Bloom filter of m bits, m the smallest power of two at least 10 times the key count
(minimum 512), with 7 probes: `h1 = key & 0xFFFFFFFF`, `h2 = (key >> 32) | 1`, bit `(h1 + i * h2) mod m` for
i = 0..6. Target false-positive rate: at most 1%. A link with more than 8 ends is not entered and sets header flag
bit 0; a reader then skips the filter for that segment. A "maybe" is always confirmed on the exact path.

**4.2.9 Vector files, the directory and the chain.**

Vector file (`.q8` and `.f32` share a 64-byte header): magic `44 58 31 56 0D 0A 1A 0A` ("DX1V..."), major, minor
(2+2), codec u16 (1 = q8, 2 = f32), zero u16, `dim` u32, `n` u32, segment number u32, zero 4, XXH3-64 of the space
id (8), zero 16, XXH3-64 of the header (8). Then `VROW` u32[n] (record rows of the `vec` records, ascending), `VOF`
u32[n] (rid embedded), and: f32 file: `n * dim` float32; q8 file: `VSCALE` f32[n], `VNORM` f32[n], then `n * dim`
int8, each section 64-byte aligned. Quantisation: per vector, `scale = max(abs(x))`, `q = round(x / scale * 127)`.
Dot product of two vectors is approximately `scale_a * scale_b / 16129 * dot(q_a, q_b)`. Reason: one byte per
number with no training pass, so a segment stays self-contained; error per component is at most scale/254. The q8
file is a proposer only: exact scores are recomputed from the f32 file, which is the truth and what the text view
shows (base64 of the float32 bytes). Spaces are never combined into one distance.

`SEGMENTS`: 64-byte header (magic "DX1D\r\n\x1a\n", major, minor, entry size = 160, uuid, checksum), then one
160-byte entry per sealed unit: segment number u32, `n_rows` u32, `seq_lo` u64, `seq_hi` u64, `rid_base` u32,
`n_new` u32, `t_min` f64, `t_max` f64, `content_hash` 32, `chain` 32, `file_hash` 32, zero 8, XXH3-64 of the entry.
`content_hash` = SHA-256 of the unit's text view (every line plus `\n`, in seq order): the bytes of the cold export
before compression. `file_hash` = SHA-256 of the segment file up to its trailer. `chain_k = SHA-256(chain_(k-1) ||
content_hash_k || seq_lo || seq_hi)`, `chain_0 = SHA-256("DuX1-N1" || uuid)`. The chain is over content, not file
bytes, so a later re-encoding (roaring, a merge) does not break it. An entry is the commit point of a seal.

**4.2.10 How a reader answers.** Opening: read `SEGMENTS`, map each segment's sections, read the tails, and build
one array `cur` (u64 per rid: the seq of its current revision, 0 = none) by assigning `cur[REC_RID] = seq_lo + row`
segment by segment in order (later wins), skipping quarantined ranges, then zeroing `cur[REC_OF]` of tombstones.
All steps below are array operations; the only loop is over segments.

1. **All links on record r** (optional type, role): in each segment, `i = searchsorted(REV_RID, r)`; on a hit
   `e = REV_END[REV_OFF[i]:REV_OFF[i+1]]`, `j = END_LINK[e]`; keep where `LINK_T[j]` and `END_ROLE[e]` match and
   `cur[REC_RID[LINK_ROW[j]]] == seq_lo + LINK_ROW[j]` (the link is current). Tail: masked scan. Other ends:
   `END_RID[END_OFF[j]:END_OFF[j+1]]`.
2. **Readings on a link** l: in each segment `i = searchsorted(RDA_RID, l)`, slice `RDA_IDX`; optional mask on
   `RD_RATER`, `RD_SPACE`. Rows come back per rater; nothing is combined.
3. **Has this pair been read by this rater**: compute the key once; test each segment's filter and the tail
   arrays. All "no": answer no. Any "maybe": links joining a and b = intersection of answer 1 for a and for b;
   then answer 2 for those links with the rater mask.
4. **Visibility-filtered fetch**: rows = `cur[rids] - seq_lo` per segment; drop rows failing the view's mask
   (4.5); group surviving rows by `REST` block, decompress each block once, slice by `REST_OFF`, join the columns.
5. **Read as of S**: ignore segments with `seq_lo > S` and tail frames past S; in the segment holding S use only
   rows `<= S - seq_lo` (`searchsorted(LINK_ROW, limit)` bounds links and readings); the revision current at S for
   a rid is the last entry of its `RR_ROWS` slice not past the limit, in the newest segment that has one.

### 4.3 Writer rules

1. **One writer per volume**, holding `writer.lock` for its lifetime; a volume writes only the kinds it owns (V17).
   Readers take no lock. Appends are handed to a writer thread; nothing here runs on Du's event loop.
2. **Durability (fsync).** Each frame is written to the file at once (it survives a process crash). The writer
   thread calls fsync when 1 second, 256 frames or 1 MiB have passed since the last one, whichever is first;
   `commit()` forces it and returns when done. Reason: fsync per record costs milliseconds each and Du's records
   are re-derivable within a second; a power cut loses at most that second, and the loss shows as a seq the text
   journal has and the tail lacks, never as a silent hole. Checkpoints and seals always force fsync.
3. **When a segment seals.** A live tail seals at 65,536 records or 16 MiB of payload, whichever first, or on an
   explicit `seal()` (end of a converter run, before a checkpoint cut, clean shutdown with 4,096 or more records).
   A bulk writer (converter) seals every 1,048,576 records. Reason for 65,536: it bounds the unindexed tail (one
   decode of about 0.2 s for a fresh reader, masked scans of tens of microseconds) while 5 million links still fit
   in under 80 segments, about 0.4 ms for a lookup that visits every one. The size is writer policy, not format.
4. **How it seals.** (a) Start a new tail file and send appends there. (b) Build `seg/<no>.dxs.tmp`, vector files
   and the cold export from the old tail; fsync them. (c) Run the round-trip check (4.4.3); on failure delete the
   temporary files, keep the tail serving, log `SEAL REFUSED` and stop sealing that volume. (d) Rename into place,
   append the `SEGMENTS` entry, fsync it. (e) Delete the old tail. On Windows a directory cannot be fsynced; the
   rename is `os.replace` and the `SEGMENTS` append is the commit.
5. **Compaction: none in N1.** Segments are never rewritten or deleted. The layout allows a later merge (a merged
   segment would carry several units, `n_units` > 1, each with its own `content_hash`, so the chain still checks).
   Build it only when a volume passes 256 segments.
6. **Crash recovery (writer open).** Truncate a `SEGMENTS` entry that is short or fails its checksum. Delete
   `*.tmp` and any segment or vector file numbered past the last entry. Delete a tail wholly covered by an entry;
   seal a full tail that is not; apply the torn-tail rule of 4.2.2 to the newest. In the proving period, if the
   text journal runs past the tail, append the missing lines to the tail and log the recovery.

### 4.4 The text view

**4.4.1 Rendering.** One record per line, UTF-8, `\n`, each line the RFC 8785 canonical JSON of the record object
(keys sorted, shortest round-trip numbers). There is no `sum` field: one byte-identical form is used in the tail,
the journal, the export and the hash. Shapes (envelope fields of 4.1.2 shown once, then `...`):

```
{"at":1797000000.5,"body":{...},"by":"du","id":"hyp:x","k":"block","origin":"inferred","rev":1,"seq":41,"status":"established","t":"HYPOTHESIS/1","via":"door/1","visibility":"du","who":"du"}
{..."k":"link","t":"SUPPORTS/1","tier":"asserted","lag_s":2.5,"ends":[{"id":"obs:a","pin":2,"role":"from"},{"id":"hyp:x","part":{"field":"/body/text","span":[0,40]},"pin":1,"role":"to","data":{...},"ord":0,"vol":"world"}]}
{..."k":"reading","about":{"id":"link:7"},"rater":"model:gemma3:12b@judge1","method":"pair_read/2","verdict":"partly","num":0.41,"space":"space:text_embed_v2","numkind":"similarity","n":1,"taken":1797000001.0,"conf":0.6}
{..."k":"reading","about":{"id":"link:9"},"rater":"script:co_recall","method":"spring/1","num":0.73,"space":"space:co_recall","numkind":"weight","snap":true,"n":14,"taken":1797000100.0}
{..."k":"bracket","t":"EPISODE/1","body":{"open":1797000000.0}}
{..."k":"link","t":"MEMBER_OF/1","tier":"asserted","ends":[{"id":"obs:a","role":"member","ord":0},{"id":"br:e1","role":"group"}]}
{..."k":"space","t":"SPACE/1","body":{"kind":"vector","dim":768,"metric":"cosine","axes":[...]}}
{..."k":"geom","t":"MEASURED_SHAPE/1","body":{...}}
{..."k":"vec","of":"frag:1","of_rev":1,"space":"space:text_embed_v2","dim":768,"v":"<base64 of float32 little-endian>"}
{"at":..,"by":"script","id":"ts:1","k":"tombstone","of":"link:7","seq":90,"via":"..","visibility":"lab","who":"..","why":".."}
{..."k":"checkpoint","note":"before run 4","cut":{"memory":1200,"world":88}}
{..."k":"quarantine","from_seq":50,"to_seq":80,"why":".."}
```

**4.4.2 The rule.** Nothing may exist in a native file whose meaning the text cannot express. In practice: every
section is either rebuilt from the text (columns, dictionaries, indexes, sets, filter, q8 vectors, chunk times) or
is the text (`REST`, `AUX`, names, ids, f32 vectors as base64). A new section that carries information must first
get a text field.

**4.4.3 The seal-time round trip.** T1 = the tail frames' payload lines. T2 = the text rendered from the temporary
segment through the ordinary reader. Check 1: `SHA-256(T2) == SHA-256(T1)` (native to text loses nothing). Check 2:
encode T2 again in memory and require every section's XXH3-64 to equal the temporary file's (text to native is
deterministic and complete). Both must pass or the segment is not sealed. `content_hash` is SHA-256(T2).

**4.4.4 Cold export and the proving period.** `cold/<no>.jsonl.zst` is T2 compressed, written at every seal for
good. While `VOLUME` says `"proving": true`, every record's line is also appended to `text/journal.jsonl` (same
thread, same fsync timing); at seal the sealed lines move to `text/<no>.jsonl`. A nightly read-only script checks,
for each unit sealed since the last check and for the tail: record count and last seq agree; SHA-256 of the native
rendering equals SHA-256 of the journal lines; the chain recomputes from `chain_0`; the Du-view leak test of 4.5
passes. It appends one line to `text/check.log`. Any disagreement is the kill condition of plan sec 11.6 and goes
to the founder the same day. The founder ends the period by ruling; the flag is then set false and the journal
stops (the cold exports remain).

### 4.5 Visibility

1. **The mask is data.** `du_ok` (set class 4) is computed at seal, and per frame for a tail (D-1473, D-1475,
   J-5953). Hidden whatever else: `visibility` is not `du`; `by` is `world` (world truth he has not perceived) or
   `instrument` (instruments and gauges about him, D-0434); `status` is `candidate` and `by` is `script` or `agent`;
   kind is `quarantine`; the type is `lab_only`. Then a claim (`block`, `link`, `reading`, `bracket`, `geom`) shows
   only if it is **own** (`by` is `du`, a reading's `rater` is `du`, or the identity is declared own) or **outside**
   and carries both its source label (`src`) and a trust level (`conf`). Outside is: declared outside, a
   `person:` rater, or a record `by` `founder`. Declared `lab` and undeclared identities are hidden. A link also
   needs every end in this volume to be `du_ok`; a reading needs what it is about to be `du_ok` (checked again at
   read), and a reading about another volume shows only if its rater is `du`. The writer also refuses a record whose
   declared visibility contradicts these (V11), so a wrong mask needs two failures.
   **Declaring identities.** A `SOURCE/1` block in the `schema` volume: `{name, class: own | outside | lab,
   method?}`. `name` is the rater string; for a record that is not a reading it is `who` (`model@lane` reads as
   `model:model@lane`) and the method is `via`. An entry naming a method wins over the identity-wide one, because the
   same model on the same seat is his own in one prompt and a lab judge in another. The mask of a sealed segment
   does not change when a declaration does; the nightly leak test reports rows a later declaration would hide.
2. **Two reader classes.** `open_volume(path, reader)` returns a `DuView` or a `LabView`. `DuView` has no
   argument, attribute or method that widens what it sees; `LabView` lives in a module the live read door does not
   import (a lint test checks `core/` and `nodes/` never import it).
3. **Masked before traversal.** In `DuView` every row set passes through one private function that intersects it
   with `du_ok` before any column, `REST` block or vector is read and before any hop is taken. A link is returned
   only if every end resolves, through the same view (or the other volume's `DuView`), to a visible record at the
   pinned or current revision.
4. **One answer for absence.** Hidden, missing, quarantined and unavailable all return the same empty result to
   `DuView`; counts are taken after masking. Question 3 asked through `DuView`
   counts only readings the view may see.
5. **Leak test.** At every seal and nightly: run each `DuView` question over the whole volume and assert every
   returned row has its `du_ok` bit set and passes the test's own restatement of item 1 (no lab judge or undeclared
   source, no outside record without label and trust, no script candidate, instrument or world-authored record).

### 4.6 How N1 holds each gap of plan sec 11.1

| Gap | Held by |
|---|---|
| No number on a link | A reading with `num`, `space`, `numkind` (4.1.4) |
| About 25 unregistered types | Each gets a `LINK_TYPE/1` block with `state: candidate`; its links are candidates, lab-visible (4.1.7) |
| No verdict by a named rater; several raters on one pair | One reading per rater, `RDA_*` index and rater sets (4.2.7, 4.2.8) |
| Only two ends | `ends` list of 2 or more with roles; `END_OFF` (4.1.3, 4.2.6) |
| No order | `ord` per end |
| No data per end | `data` per end, in `AUX` |
| No weight that changes and decays | Snapshot readings; decay computed from the type's rule (4.1.5) |
| No against / partly / does-not-bear | The five verdict words every type has (4.1.4) |
| No pin to the end's version | `pin` per end and on `about` |
| An end that is text or a hash | Minted first as `TEXT/1` (`txt:`) or `EXTERNAL/1` (`ext:`) (4.1.3) |
| No mark on a link | A `mark/1` reading with the type's `marks` words |
| No rating on part of a record | `about.part`: field path or span, span pinned |
| No delay on a link | `lag_s` stated on the link; a measured delay is a reading with `numkind: duration_s` |
| No rater on a group membership | Membership is a `MEMBER_OF/1` link, so it takes readings (4.1.6) |
| Many spaces, never one distance | One reading per space; one vector file per space; no combining operation |

### 4.7 Carry-over and conversion

| From `scripts/dux1` | N1 |
|---|---|
| `journal.canon_jcs`, id grammar, `AUTHORS`, `VISIBILITY`, `TIERS`, `TYPES` and type versions, upgrade functions | Carried over unchanged |
| `journal.lock_folder`, damage quarantine, fault-injection hook (`FAULT`) | Carried over; reused by the N1 writer |
| `validate.py` V01 to V21, kind ownership (V17), Du-side read test | Carried over; V22 to V25 added |
| `schema.py` registry as blocks in the `schema` volume; spaces | Carried over; `REL_TYPE/1` becomes `LINK_TYPE/1` with roles and verdicts |
| `door.py` named questions, bounds, five unreachable reasons for `lab`, one answer for `du` | Question names and semantics carried over; rewritten over arrays |
| Converters (`convert.py`, `native_streams.py`, `cat_volumes.py`) | Kept as sources; their output passes through the mapping below |
| Text journal as truth, per-line `sum`, `manifest.json` / `commit.json` / `run.inprogress.json` | Retired: tail frames, `SEGMENTS` and the chain replace them |
| `projection.py` (SQLite `rec` and `edge` tables) | Retired for N1 volumes; kept as the S2 benchmark baseline |
| `colfile.py`, `tuples.py` column file | Retired; tuple rows become blocks with columns in `REST` (see limits) |
| Kinds `rel`, `pattern`, `member`, `assess`, `measure`, `rev` | Retired as kinds (below) |

| Prototype record | N1 record |
|---|---|
| `block`, `space`, `geom`, `bracket`, `checkpoint`, `quarantine`, `tombstone` | Same kind; `who` = `by` if no name is known; `bracket.add` lists are dropped in favour of links |
| `rel` (`from`, `to`, `tier`, `to_rev`, `from_vol`/`to_vol`, `ord`) | `link`: ends `{role:"from"}`, `{role:"to", pin: to_rev, vol, ord}`; same id, `t`, `tier` |
| `rel.chain` | Stays in `body.chain` (V13 unchanged) |
| `pattern` (named roles in body) | `link` of the same type, one end per role member |
| `member` with `add` / `remove` | One `MEMBER_OF/1` link per added id (id `mem:<bracket>:<member>`); a remove becomes a tombstone on that link |
| `assess` (body: target, rater, method, dimension, number) | `reading`: `about` = target, `rater`, `method`, `num` + `space` = the dimension's space, `verdict` if stated; the rest stays in `body` |
| `OWN_CONFIDENCE/1` | `reading` with `rater: du`, words kept in `body` (V21 unchanged) |
| `measure` | `reading` about the measured record, `numkind` from the body |
| `rev` (`replaces`, `of_kind`) | A full record of kind `of_kind`, same id, `rev` + 1 |
| `EMBEDDING/1` block | `vec` record plus the space's vector files |
| `REL_TYPE/1` block | `LINK_TYPE/1` with roles `from` (1..1), `to` (1..1), `state: registered` |

A converted volume gets new sequence numbers; the prototype seq is kept in `body._p0_seq` so undo ranges can be traced.

### 4.8 Limits, things not built, open points

**Limits.** rids and rows are 32-bit per volume and per segment; 65,535 names per segment; one frame at most
16 MiB; `conf` has 4 decimals; a span counts Unicode code points; times are float64 Unix seconds. Tuple-style rows
with many numeric fields get no typed columns in N1: they live in `REST` and are slow to scan (measure in S2).

**Deliberately not built (plan 11.2 item 7):** validity intervals on a link, region footprints, cyclic time
coordinates, per-coordinate confidence. Also not in N1: compaction, a roaring codec, a word index, a vector index
beyond a bulk scan of one space's q8 file, cross-volume transactions, encryption, any reader that combines raters.

**Open points for the builder (S1 and S2 decide by measurement, and write the result back here):**

1. Whether a fresh reader's one-time tail decode (about 0.2 s estimated, not measured) is acceptable, or the
   seal threshold should drop to 16,384.
2. zstd output must be byte-identical for check 2 of 4.4.3 within one process; if a library version breaks that,
   compare decompressed bytes for blocked streams instead.
3. `cur` costs 8 bytes per rid at open (40 MB at 5 million); cache it in a rebuildable sidecar if open time matters.
4. Where live volumes sit and how they are backed up (plan 11.7): proposed `data/dux1n/<volume>.dux1n/`, backup by
   plain copy of the immutable files plus the journal; the lab uses a scratch folder. Not a ruling.
5. D-1473 is ruled (2026-12-11): a link or reading by Du or by one of his own models has the standing of his own
   thought (4.5 item 1).
6. Dictionary training material and whether one dictionary serves all volumes.
7. Pair filter sizing rounds m up to a power of two (10 to 20 bits per key); S2 reports the real false-positive rate.
8. Timing differences between "hidden" and "absent" are not equalised.

### 4.9 Gaps found by K1, and their design (J-6100, 2026-12-13; lab code only)

K1 (F-6939) mirrored the claim-like stores and proposed links between them and memory rows. It met six gaps. None
needs a new kind or a change to the physical layout.

| Gap | Design | Built in `scripts/dux1n` |
|---|---|---|
| 1. No claim record kind | No new kind: a claim is a `block` of type `CLAIM/1`, and the door checks its body: `kind`, `text`, and `home` with `path`, `key`, `id` (V26). What is thought of a claim stays in links and readings | yes |
| 2. A link end must be a record, so 42,583 `EXTERNAL/1` stubs were minted | An end `ext:<scheme>:<value>` needs no record. A registry block `EXT_SCHEME/1` `{name, class: du or lab}` says who may follow it; an undeclared scheme stays hidden from the Du view. A pinned external end with no record is hidden (there is no revision to resolve). If a record with that id is written it decides as any record does, also after its tombstone. A reading's `about` still needs a record | yes |
| 3. "Proposal" and join strength have no field | A proposal is `status: candidate` (already there; no new field). Links and readings may carry `join`: `A` exact id or existing edge, `B` same cycle or moment, `C` time window or text (V27). The rule that joined them is the reading's `rater` and `method` | yes |
| 4. A custom verdict needs a registered type, and candidate types' roles go unchecked | The vocabulary comes from the `LINK_TYPE/1` declaration, and a `candidate` declaration is enough. A declared candidate type now has its roles and tier ceiling checked (V22, V09). Only a type never declared is unchecked | yes |
| 5. Ends in another volume are not checked | A writer may be handed the other volumes (`peers`); an end or `about` naming one of them must have a live record there (V28). A volume not handed in stays unchecked at the door and is resolved, fail closed, at read time as before | yes |
| 6. Nulls are refused | Stays refused: the text view cannot round-trip them. A producer omits the field; `drop_nulls` removes null object members and returns their pointers so the loss can be logged. A null inside a list is still refused | yes |

The K1 builder is not changed: it still writes its stubs and its `body.class`.

**Declared sources (proposed, not written).** `scripts/dux1n/sources_proposed.json` lists the 113 prompts that are
live, provisional or shadow in the prompt registry: 70 own, 3 outside (peer letters and the two teacher prompts), 33
lab (judges, gauges, shadow arms, lab replays), 7 that are text fragments or a dispatcher and rate nothing. The other
prompts stay undeclared and so hidden. A producer declares one as `SOURCE/1` `{name: the rater string at call time,
method: "<prompt id>/<n>", class}`, because one model on one seat serves prompts of different classes.

**Gate judges (D-1532, founder 2026-12-15).** A judge that is part of him and gets no knowledge he is not entitled to
(the simulated world) is his own thought. Checked by Claude (J-6214) for the panel, left lane and commitment judges:
none of their inputs carries unperceived simulated-world truth. Claude's reading of "part of him": the verdict decides
something in him today. Own: P-0037, P-0091, P-0092, P-0093, P-0100, P-0102, P-0103, P-0116, P-0125, P-0128.
Shadow, switched-off and observer-only judges stay lab; each row's `d1532` field says which. A flow-switch change
moves a judge between the two, so re-check the list before the sources are declared. External schemes proposed:
`memory` and `epoch`, both `du`.
