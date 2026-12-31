# DuX1 (formerly .jsondu) — a data format for Du's records: blocks, brackets, revisions (staged 2026-11-20)

**Status:** 🔵 STAGED — Phase 0 to 0c and converter fixes 1-3 built in the lab (nothing in Du reads it; see the plan-state block). Raised by the founder with GPT on 2026-11-20 (T-0162),
framed as idea I-0178, checked against the live stores the same session (F-5294, F-5295).
**Founder direction, 2026-11-20 (this session, verbatim):** "I want us to take the new data format more
seriously. We can do a lot of what we need script side from what we already get. ... What we can do is keep
undo points on some changes. We keep the llms doing what they know how to and then use scripts to convert it to
the new data format. This will make it super easy for everything that needs to happen to it whenever it needs
to. It can always be converted back to straight json if needed."
**Related plans:** [geometry_tuple_index](../shelf/geometry_tuple_index.md) (sec 2.2, the T-KGC quadruple; already
drifting toward an event-sourced graph), [tuples_in_a_new_light](tuples_in_a_new_light.md) (boxes, the
origin/availability/confidence triple), [object_epistemic_loop](object_epistemic_loop.md) (hypotheses and tests),
[perceptual_identity](perceptual_identity.md), [object_permanence](object_permanence.md),
[memory_as_a_service](memory_as_a_service.md), [transport_manager](../plans/transport_manager.md),
[data_store_hygiene](../plans/data_store_hygiene.md).
**Ledger:** T-0162 → I-0178 · I-0120 (evidence rule for relation types) · I-0121 (relations as first-class
records) · F-5294 (the dandelion hypothesis is unreachable from memory) · F-5295 (store inventory) · F-5128
(the 11-20 crash).

```plan-state
stage: designed
phase: Native filetype ruled 12-11 (D-1468, D-1470, D-1471, D-1472); spec (J-5945), lab reader/writer (J-5950), benchmark passed (J-5951) and live write door core/dux1n_door.py (J-5946, default-off switch) built. Du reads nothing yet.
verified: 2026-12-24
next: S4: J-6072 wires the night pair reading to dux1n_door.submit, record-only; J-5986 turns the dux1n_door switch on after the S4 go. D-1473 ruled (own models readings are his thought, J-5953).
history: docs/plan_history/jsondu.md
cluster: 0
```

## Current State — verified 2026-12-24
- 12-28 F-8063: [[project_boxes]] needs S5 early.
- **2026-12-24** (F-7679): J-4742 closed from dated snapshots (Du down): fragments and edges lose no rows; only hundreds of fragment rows change per interval lately. Sec 6c's memory_pool_changes.seq change feed does not work: ~90k no-op rows per init, log pruned to 10k, blind to importance. Use a full read or content_hash comparison (docs/lab/dux1_source_change_rate_2026-12-02.md addendum).

- **2026-12-15** (F-7289): J-6227: D-1550 (B) built, commit 2121a78b on jobrun/J-6227, awaiting the run's merge step: the SAME_IN exact key ignores punctuation; neardup write step refuses (no near-duplicate claims). Lab only; no stored volume rebuilt, the 12-02 MAY_BE_SAME lab claims are left as they were.
- **2026-12-15** (F-7277): J-6214 (D-1532): DuX1 proposed sources updated. 10 gate judges are now own, the other panel, left lane and commitment judges stay lab with the reason on each row (field d1532); no input carries unperceived simulated-world truth (F-7277). Commits de3e7035, 35ddaeaf. Still a proposal file: no SOURCE/1 is written. For the founder: (1) observer-only, switched-off and shadow judges were kept hidden by Claude's reading of "part of him"; (2) D-1532's defeater may already apply, since a follow-line judge verdict reaches him as the plain line "What you found did not settle it." (own_why flip, J-6046, would stop it); (3) a flow-switch change moves a judge between own and lab, so re-check before declaring sources.

- **2026-12-14** (F-7240): J-5406: the near-duplicate bands relabelled by falcon3 and gemma-4-26B under the strict reading (docs/lab/J-5406_dux1_neardup_readers_REPORT.md, F-7240). On pairs the exact rule misses at cosine 0.95 and over, 17% to 23% are the same thought; no band or surface rule reaches 80%. Measure and threshold now open as D-1550; no near-duplicate claims until ruled.
- **2026-12-14**: J-5858 (theme test, lab only): all 10 biggest v4 sub-clusters got model names (F-7203), but they are about 4 groups repeated; 95 leaves fall to 30 when leaves sharing most members are merged (F-7204). Follow-up J-6169. Nothing changes in DuX1 sections or D-1532.

- **2026-12-13**: J-5219 done 12-13: at up to 60 questions per cell no relation passes the held-out gain rule; TI|CH shrinks to +0.067, at random level (docs/lab/dux1_n60_REPORT.md).
- **2026-12-12** (F-7056): J-5953 mask (D-1473/D-1475) and J-5502 encoding measurement built on branch jobrun/w4-jsondu, not merged; K1 format gaps moved to J-6100; J-4742 sampler built there, sampling waits for Du running.

- **2026-12-11** (J-5951, F-6938): S2 benchmark done, PASS against 11.6 after a reader fix (the file format is unchanged; as first built it would have failed). At 5 million links: links on a record 35 microseconds (Du view 83) against 1,456 and 1,016 through the prototype door; Du read of 20 records with neighbour ids 4.7 ms, with 252 full link records 56 ms (budget 250 ms); 1,022 MB on disk against 4,051 MB. Cost of the fix: 549 MB of memory and a 1.1 s first lookup after opening. 79 tests pass. Report `docs/lab/J-5951_dux1n_benchmark.md`. Nothing live. J-5946 (S3) still on hold for the founder.
- **2026-12-11** (J-5950): S1 built in the lab: `scripts/dux1n/` (N1 writer, reader with Du and lab views, text view both ways, seal-time round trip, converter). 75 tests pass; prototype runner 126 of 126. Three prototype volumes converted to `docs/lab/J-5950_data/`. Measured: tail decode 1.33 s at 65,536 records (estimate 0.2 s), seal 20 s (14 s is the cold export). Deviations and open points: `scripts/dux1n/README.md`. Nothing live. Next S2.
- **2026-12-11** (J-5945): S0 written: format spec section 4, "DuX1 native format, version N1" (`docs/reviews/jsondu_format_spec.md`). No code. Next S1.
- **2026-12-11** (D-1468, D-1470, D-1471, D-1472, F-6934, F-6935): Founder rulings: new kinds born in DuX1; native binary file is the truth with text as a guaranteed view; name stays DuX1; Python first. Section 11 rewritten: link record (ends list, per-rater readings; Claude ruling D-1472), file layout, doors, build order S0 to S6. D-1473 open. Nothing built; next is the specification (S0, J-5945).
- **2026-12-11** (D-1468, D-1469, I-0237): Founder ruled the rollout: new record kinds are born in DuX1, existing stores stay and are mirrored. Section 11 added (write door, read door behind the memory service, record-only first, build order R1 to R6). First consumer: night pair reading (Claude ruling). Designed, nothing built.
- **2026-12-11**: J-5909 (F-6904) build items: relation polarity incl. does-not-bear, reference check on the second id, pair-read lookup and per-id counts, evidence_for over assessments (sleep_as_a_mode 3.8 has file lines)
- **2026-12-11**: Founder 12-11: no live reader only because none is built yet; missing features (do-not-repeat, novelty, relation polarity, has-this-pair-been-read) are build items; eventually everything native DuX1. First live-reader candidate: sleep_as_a_mode 3.8

- **2026-12-08** (F-6732): J-5710 (merge dade145d): lab join uses census_ts where present; place overlap check built and run (5,729 of 5,729 agree, 3,400 shuffled; same place reader, tests timing only); size routing specified, not built (D-1346); full DB conversion moved to J-5774 (needs a restart, then Du stopped). Spec docs/lab/J-5710_spec.md. 126 tests pass.
- **2026-12-08** (F-6643): J-5428: alias volumes manifest committed (b3f0c3c7), hashes match the volumes on disk (F-6643). The Phase 0 volume rebuild (D-1231) is not run; it moved to J-5711, gate Du stopped.

- **2026-12-08**: J-5204 done: mid/fid key (D-1138) was already built by J-5345 and is live (1,657 of 1,661 two-way since 12-01). Oldest-quintile unmatched moments explained: inner thoughts were not stored 07-04..07-08 08:57, so no fragment exists; D-1139/D-1140 stand. 08-30 01:00-09:16 block (second quintile) cause not established. A join on mid must allow repeats to resolve by fid.
- **2026-12-08** (F-6639): J-4734: Phase 0b batch 2 built in the lab (D-1322): fragment-to-tuple join, object sections, narrowing chain step, tuple thought words; 124 tests pass. Volumes not rebuilt (J-5428). Leftovers in J-5710.

- **2026-12-08** (F-6632): J-5531 done (merge 6db0004f): lab question StreamDoor.rollup_beside_ranking gives the factory ranking unchanged and beside it _think with its 25 parts; the roll-up would place 4th (split off) / 5th (split on), kept beside by D-1319.
- **2026-12-02** (F-6304): 2026-12-02: sec 3.4b rules built in the lab (KIND_OWNER V17, to_rev pin, to_vol, unresolved list, five unreachable reasons, Door.follow and Door.situation; 147 tests). Stream writer scripts/dux1/native_streams.py and door_streams.py. Where the format fell short: factory identity (299 hop spellings), no ordinal on links, no indexed body fields, assess validates no rater or method, by cannot name an agent.
- **2026-12-02** (F-6316, J-5385): those gaps closed in the lab (162 tests): MAY_BE_SAME/1 claims with ALIAS and CANONICAL links (no merge; 295 -> 278 factory identities on a stream by the one script rule, the rest needs an agent reading pass), `ord` on relations, `indexed` body keys, V18 assess validation, `by: agent`, uniform `du` answer for a missing volume. Open for the founder: `du` get at depth id/envelope when the volume file is gone. Detail: docs/lab/dux1_streams_REPORT.md.
- **2026-12-02** (J-5385 follow-up): `STANDS_FOR/1` built in the lab: one record may stand for several stations (COMPOSITE link to it, PART links with `ord`; modes sequence / alternatives / contains; a claim, no merge or split; validator V19; door `members_of`, `stands_in`, `factories_by_impact(split=True)`, off by default). 20 of the 22 multi-station factory spellings claimed by an agent reading pass; 257 identities become 238 with a record plus 26 named only. Three founder questions. Detail: docs/lab/dux1_alias_REPORT.md.
- **2026-12-02** (D-1226, F-6332): the 26 named-only stations: 25 got a FACTORY record (`by: agent`, `scripts/dux1/named_stations.py`), 1 is an existing record (MAY_BE_SAME claim), 0 not located; PART links resolve by id, none repointed. An `alternatives` hop counts at every branch (was built; now tested). Both leftover composites claimed. `split` on: 263 identities with a record, 0 named only. Open: an id space for function stations (a prose name and a function fell on one id).

- **2026-12-01** (F-6299): 2026-12-01 factory flow work (docs/staged/factory_flow_plan.md): prompts and scripts are factories, every product should be a DuX1 record with claim, confidence, provenance and typed links (made_by, derived_from, perceived_in moment, reading_of, judged_by hidden); 212 products, 98 script factories, 44 destinations, 148 prompts mapped; fragments carry no source or confidence today; stream harvest hooks (I-0223) write ambient percepts linked to the moment key; proposed writers W2 product records, W3 harvest, W4 readings; all of D-1138..D-1144 are ruled (the list above is stale); Phase 3 live reader still needs a ruling.
- **2026-12-01**: D-1138 mid/fid moment key built (commits 3a4e4b17, e3fdb0b1); live at next restart; after restart, join fragments on own_moment_mid instead of ts

- **2026-11-30** (F-6058): Pre-retest sort 2026-11-30 (rulings D-1129..D-1137, all founder, chat). Done: five spec changes applied in the lab (D-1130, F-6058; 95/95 tests; RFC 8785 for new volumes, format_version + requires, EMBEDDING/1 records, field ids, fsync order), history test restored (D-1133), moments prefix join validated (F-6053: 94.0% on a frozen held-out sample, 0 disagreements with own_moment_ts which covers only the newest 16,207 of 82,630 moments), plan trimmed to 36 KB (history in docs/plan_history/jsondu.md). Ruled: fix 4 parked as idea I-0218 (D-1129), moments fold waits for a real key (D-1137), pool-trigger guard needed at tier move (D-1132, J-5203), fix 5 asked later (D-1134), old lab dir kept (D-1135). Open for the founder: D-1138 tighter moment key on Du's side, D-1139 older-moments candidate layer, D-1140 moments.jsonl permanent, D-1141 refused-volume semantics, D-1142 field-id retrofit, D-1143 recall as Door question, D-1144 big-integer refusal. Job J-5206 validator quarantine gap. Held-out retrieval retest on the fixed conversion not yet run.
- **2026-11-30** (F-6052): Correction to the previous note: its finding is F-6052 (converter fixes 1-3), not F-6049.

- **2026-11-30** (F-6049): Converter fixes 1-3 built in the lab after founder approval (D-1126 memory_links, D-1127 part_of backfill 710 prefix + 282 minted, D-1128 dream_log bodies, J-5202). Full-copy run: validator 0 errors, round trip 0 mismatches, 76/76 tests, dream scenes with part_of 2,982/2,982, fragments with any relation 3.5% to 24.45%. Report docs/lab/dux1_converter_fixes_REPORT.md. Not done: ordinary-thought edge policy (fix 4), correspondence ids (fix 5), retrieval re-test, moments fold, five spec changes. Code is uncommitted.
- **2026-11-30** (F-6045): J-5197 closed (F-6045, docs/lab/dux1_conversion_completeness_REPORT.md) and the D-1023 conditions measured (F-6047), Du down, copies only. Converter reads memory_edges only: 0 of 42,685 links and 0 of 1,165 dream_log rows; 41,129 fragments have relations only in memory_links. part_of prefix rule agrees with the 1,990 existing edges (0 conflicts); 710 scenes (180 dreams) exactly backfillable, 282 pre-prefix scenes are not (their dream_log rows carry no dream_id). Hot file shrinks 438 MB (28.6%) when cold rows leave, volume is 478 MB (disk +40 MB), restore from the volume 22.7 s and table hash identical, 12 hard-kill trials tore 0 records; OS-crash and power-loss untested; memory_fragments triggers write memory_pool_changes (+178,020 rows for a delete plus restore). Nothing applied; the five converter fixes and five spec changes still wait for founder approval.

- **History folded 2026-11-30** (D-1136 size cap): the dated Current State bullets from 2026-11-20 to 2026-11-30 (GPT/Perplexity reviews, D-0905, Phase 0/0b/0c results F-5304 F-5404 F-5531 F-5588 F-5736 F-6021 F-6025 F-6036, validity jobs F-6037/F-6040, memory-tier rulings D-1022..D-1027, DuX1 rename D-1115..D-1121, fold rulings D-1122..D-1124) are verbatim in `docs/plan_history/jsondu.md`, section 'Current State — dated bullets'.


## 1. What the founder ruled, and what follows from it

1. **It is a real format, with its own files.** Not only a vocabulary over the existing database.
2. **The writers do not change.** The models keep producing what they produce now, and the existing code keeps
   writing its JSON, JSONL and SQLite rows. Scripts read those and produce `.jsondu`. So in every early phase
   `.jsondu` is DERIVED: if it is wrong or lost, it is rebuilt from the sources. This also satisfies the
   additive-only rule for base systems.
3. **It converts back to plain JSON.** Round trip is a hard requirement and a test, not a hope (sec 5).
4. **Undo points.** Changes are appended as revisions; named checkpoints mark states that can be returned to.
5. **The Windows crash is not this plan's problem to solve.** One thing falls out for free anyway: every
   block carries a checksum, so a damaged file is detected on load instead of being read as empty (on 11-20
   Du loaded 19 blank files with no warning, F-5128).
6. **The purpose (founder, 2026-11-30, in chat).** The dandelion was the spark, not the reason. It showed we could not do what we
   wanted with the tools (JSON) available, so we build our own that lets us do it, and more: writers for things we never could,
   and new ways to link things. Not just memories: knowledge, confidence, relationships, pretty much everything. So the plan is
   judged by what it lets us WRITE and LINK that no old store could, not by recall gain. First native writer: cat sightings as
   claims with plural, never-averaged assessments (`scripts/dux1/native_sightings.py`, F-6108, report docs/lab/dux1_native_cat_REPORT.md).

### Candidate native writer #2: readings of thoughts (proposed 2026-12-01, from `docs/staged/deed_reading.md`; founder said add it, not yet picked as the next writer)

A readings writer for the deed_reading plan. Its fit with the 2026-11-30 purpose: it writes a thing no old store holds (several readings of one thought, never averaged) and a link no old store holds (thought to the deed that followed). It is judged by what it newly allows, not by recall.

- **Claims.** One claim per reading of a thought, never overwriting another: class (will / wish / memory / narration / metaphor / negated / hypothetical / other-person), the verb-and-object phrase quoted verbatim from the thought, a confidence, and provenance (which reader: the keyword grammar, a model gate with its prompt-registry id and model, a judge, the forward-looking labeller, or a person). A label by Travis is a claim by Travis. A Claude label is a separate claim and is never merged into his (the rule from the labels already in the ledger).
- **Links.** `reading_of` (claim to thought) and `led_to` (thought to a deed row, with the delay). Declare an edge type only when rows exist for it (the rows-first rule, sec 3.3); `follows` between a thought and a later thought on the same theme waits for the commitment-trace test (T10).
- **Text.** The thought is stored whole in its block, not the 200-character trace field (F-6246: 26,967 of 73,078 trace rows are cut). Old rows are rebuilt from `nascence.log` text where it exists.
- **Derived rule.** Like the converter, it reads the old sources and writes `.dux1`; nothing in Du reads it. The live faculty does not read it either; the idiolect table (L1 in deed_reading section 10) would stay a separate review-gated store for now.
- **Shape.** Follow `scripts/dux1/native_sightings.py` (the first native writer, plural never-averaged assessments). Block syntax comes from sec 3, not from this note.
- **What it newly allows (the pass line).** One query, no custom script, that returns thoughts where reader A said will, reader B said metaphor, and a deed followed within an hour, per stratum. Second: restating every reading after a reader changes, with the earlier readings kept. If the same answers need a hand-written join across `hands_trace`, `fieldcraft_ledger` and `literal_will_shadow` anyway, the writer has not earned its place.
- **Limits.** A reading is a claim, not a fact. A deed that follows a will is evidence, not proof (a blocked will leaves nothing). Needs the moment key (D-1138) live after restart for clean thought-to-moment joins.

## 2. The problem it answers (measured)

On 2026-11-11 Du formed a hypothesis about a dandelion. It is stored nested inside its object in
`data/world_substrate.json`. The 13 thoughts within ten minutes that mention the dandelion are in
`memory_fragments` with no edge to the object or the hypothesis. Objects, observations and hypotheses are not
kinds the edge table can point at (F-5294). One experience cannot today be said to belong to an object, a
hypothesis and an episode at once. The limit is the stores as built (nesting, and an edge table that cannot
point at these kinds), not JSON itself, which can carry a graph through ids and references.

## 3. The format

> **Moved 2026-12-02 (D-1246 travis, amends D-1136; J-5407):** the format detail of this section, sub-sections
> 3.1 to 3.8, now lives whole and unchanged in [`docs/reviews/jsondu_format_spec.md`](../reviews/jsondu_format_spec.md)
> under the same heading numbers. Every "sec 3.x" reference in this plan, the lab reports and the ledgers means
> that file. What follows here is a summary only: open the spec before building or ruling on anything in it.

| Spec section | What it settles, in one line |
|---|---|
| 3.1 Physical shape | One text journal, one JSON record per line, append-only, with rebuildable SQLite projections and a column file for tuples (D-0905); example lines |
| 3.2 Record kinds | `block`, `rel`, `bracket`, `member`, `rev`, `checkpoint`. Brackets never own their members; nothing is overwritten |
| 3.3 Rules the format carries | Author, process, source and visibility on every record; uncertainty is a state; relation tiers are never silently upgraded; validator invariants; types added only when real rows exist |
| 3.4 Volumes | Several cooperating files (world, memory, faculties, dynamics, learning, relationships) with global ids |
| 3.4b Links across volumes | Rules 1-8 (D-1192): a link lives in its asserter's volume, one owning volume per kind, revision pins, stated unreachable reasons (one answer for reader `du`), no global clock, visibility only narrows, ratings by others hidden from Du |
| 3.5 The relational layer | UDMS is the geometry engine and DuX1 is the contract between the projects; `assess`, `pattern`, `concept`, `bracket.rule`; script finds are candidates; five places the layer is weak |
| 3.6 Spaces, geometry, time and evidence | `space`, `geom`, `measure` and the typed `times` map; a discrete space declares no metric until a measure supports one |
| 3.7 A native physical format | Record model, journal, projections, query door; adopted items (sequence number, manifest, tombstone, visibility field, payload versions, quarantine undo, damage and meaning tests); the binary journal is superseded in part by D-0905 |
| 3.8 Six questions | Who, what, why, where, when, how as a check on the record model; retrieval methods are open-ended projections that compose; an answer says what is missing |

## 4. Undo points

> **Amended (amendments doc sec 2, 3.7 above, 4 there):** undo quarantines a run's range of sequence numbers or appends a compensating record, and changes which revisions count toward the current view; it does not "ignore every line after X". It also covers only what the journal has seen: a source rewritten in place has history only from the first conversion, as fine as the converter's schedule.
- Every change is a `rev` line; the old revision stays in the file.
- A `checkpoint` line names a state. "Undo to checkpoint X" means: read the file ignoring every line after X.
  Applying an undo appends a new checkpoint that says so; it does not delete lines.
- Each converter run writes a checkpoint at its end, so a bad conversion is undone as one unit.
- Which changes get undo points (founder: "on some changes") is an open question, sec 8.

## 5. Conversion both ways

- `to_jsondu`: one small reader per source (world_substrate.json, memory_fragments, memory_edges,
  geometry_tuples.jsonl, ...), each emitting blocks with `src` naming the source row.
- `to_json`: rebuilds the source-shaped JSON from the blocks.
- **Round-trip test:** source → jsondu → json must equal the source (parsed-equal, key order aside) for every
  record converted. A converter that fails this is not used.
- Bracket and relation lines that have no home in the source are written to a separate JSON file on the way
  back, so nothing is dropped.

## 6. Phases

- **Phase 0 (lab, no live store touched):** the spec as a short document; converters for two sources
  (`world_substrate.json` and the memory database, read-only); five real worked examples starting with the
  dandelion; the round-trip test; a list of questions that are answerable in `.jsondu` and not today. Output
  goes to a lab folder, never `data/`.
- **Phase 1:** a nightly or on-sleep converter that keeps derived `.jsondu` volumes current, with checkpoints.
  Still read by nothing in Du.
- **Phase 2:** brackets built by script from what is already logged (same time window, same object, same
  episode), each with its author and evidence. First reader is a lab query tool.
- **Phase 2b (lab experiments on the relational layer, sec 3.5; each pre-registered with a shuffle null):**
  (i) *Concept footprints*: for the six tracked symbols and the 37 themes, the distribution of tuple
  coordinates of their fragments, against a null of random fragments of the same origin and period. Asks
  whether a concept has a footprint at all. (ii) *Role patterns from world events*: `pattern` records built
  from engine event logs, compared across channels, scored against the engine-rule baseline. (iii) *Transfer
  as the judge*: a pattern counts only if it predicts held-out rows better than the null. Order is (i), (iii)
  wired in, then (ii); thought-side analogy mining waits for a role source the founder accepts.
- **Phase 3 (needs a founder ruling):** a first live reader inside Du, behind the memory service door.
- **Phase 4 (needs a founder ruling):** any store becoming `.jsondu`-first instead of derived.
  - **Named first subject: the cat** (founder, chat, 2026-12-01). Its plan is [cat_dux1_subject](cat_dux1_subject.md): named now,
    built at Phase 4. Format rules that came out of it and bind every volume: the entity's records are the only copy and Du's
    side is a thin reference that pins a revision; several ratings per record, one per rater, never averaged, hidden from Du
    unless his own; a mistake is a claim with a hidden rating against it; a situation is a bracket of references across volumes.
    Links across volumes are sec 3.4b (D-1192, ruled).

## 6b. Built so Du can use it later (founder, 2026-11-20)

**Founder, verbatim:** "I also want to factor in to this data format the ability to use it in Du eventually,
maybe if useful. I think it could be." Live use is still Phases 3 and 4 and still needs a ruling, but the
format is designed from Phase 0 so that nothing has to be redone to get there:

- **Ids are permanent.** A block's id never changes across revisions, conversions or volumes, so anything Du
  later holds a reference to stays valid.
- **One record can be read without loading the file.** The sidecar index gives byte offsets by id, bracket and
  time, so a live reader fetches a handful of lines. Phase 0 measures lookup time against the recall budget
  (250 ms, D-0453).
- **Du-readable and not-Du-readable are separable by a field.** Author (`world` / `instrument` / `du` /
  `script`) and candidate status are on every record, so a Du-side reader can be given only what he may see:
  no hidden world truth, no script-found candidates, no assessments (D-0434).
- **One door.** Any live read goes through the memory service, as recall does now; no faculty opens a
  `.jsondu` file itself. Doses stay with the Transport Manager.
- **One writer per volume.** If Du ever writes `.jsondu` directly, each volume has a single owning process and
  the others read; this is settled before Phase 4, not during it.
- **His own records first.** The likely first live use is Du's own side of the format: his hypotheses, their
  supporting observations and what came of them, linked to the thoughts that made them (the gap in F-5294).

## 6c. Phase 1 design: the scheduled converter (J-4731, design only; Du down, nothing wired)

> **Moved verbatim to `docs/plan_history/jsondu.md`, section '6c. Phase 1 design: the scheduled converter' (D-1136 size cap, 2026-11-30).** Summary: source classes (appended, rewritten whole, mutable rows, unique-key rows), a coverage field (tail/full/pinned) so a run tombstones only what it fully read, stop guards, one checkpoint per run, on-sleep trigger with nightly fallback; its founder questions (derived-volume folder, full reads while Du awake) are in the history file.


## 7. Risks

- **Two copies drifting.** Held off by the derived rule: sources stay the authority until Phase 4.
- **Size.** `moments.jsonl` is 702 MB and `geometry_tuples.jsonl` 266 MB; text blocks with checksums grow
  that. Phase 0 measures the ratio on a sample before any full conversion.
- **Concurrency.** Du runs several processes. While volumes are derived, one converter writes and everything
  else reads, so there is no contention. Live multi-writer use is a Phase 4 question.
- **An ontology designed ahead of the data.** The edge table already has a declared type with 0 rows
  (`contradicts`). Hence the rows-first rule in 3.3.

## 8. Open questions for the founder

1. Which changes get undo points: every converter run only, or also named kinds of change (a hypothesis
   revised, a bracket split)?
2. One-JSON-object-per-line as the physical shape (sec 3.1), or a custom bracket syntax that is not itself
   JSON? The first keeps every existing tool working; the second reads more like the idea but needs a parser.
3. Does the format name stay `.jsondu`?
4. **ANSWERED 2026-11-20, D-0905 (founder): one shape, measure first** (the third option below; caution 4 of
   sec 3.7's "both shapes" is superseded). (sec 3.7) The journal's physical shape. Three options: native binary from the start; both shapes built in
   Phase 0 and compared; or (Claude's recommendation after the GPT engineering review) one text journal with
   SQLite projections, measured against the recall budget, with binary built only for a volume that misses.

## 9. Engineering amendments (GPT review, 2026-11-20)

Taken point by point in `docs/reviews/jsondu_engineering_amendments_2026-11-20.md`; read it with this plan
before Phase 0. The three that change the design most:

- **Five layers** (information contract, history and persistence, projections, query door, outside engines).
  The spec is written in that order, and a change in one layer must not force a change in another.
- **History starts when conversion starts.** A source that is rewritten in place gives the journal one version
  per converter run; earlier states are gone. Sec 4's undo covers only what the journal has seen.
- **Uncertainty is several fields, not one list** (origin, observation status, claim status), and every
  number says what kind of number it is. This replaces the single list in sec 3.3.

## 10. Memory tiers, thoughts as memories, many embeddings (founder, 2026-11-22, I-0205)

Detail in `docs/reviews/jsondu_memory_tiers_2026-11-22.md`; read it with this plan. Founder: a thought is a
memory; junk goes cold and is never thought about again, important ones get ruminated on; the database is too
large; memories should carry many embeddings (text, emotion, weather, place) and end up richer than the
experience. What it changes here:

- **How the database works and what it costs** is written down there (pages, inline blobs, indexes, why `cold = 1`
  frees nothing). `nascence.db` is 1.43 GB; `memory_fragments` is 742 MB, two thirds of it embeddings.
- **Embedding inventory done** (the precondition in sec 3.7 caution 5): two fixed columns per fragment, plus
  copies in `moments.jsonl`, `light_events` and `shadow_events`. The vector projection is now in scope.
- **Design (proposal, not ruled):** a thought is one record (fold `moments.jsonl` in); an embedding is a record
  naming its space, model, origin and visibility, with vectors in array files per space; cold is a physical
  archive volume with stubs left in the hot file.
- **Tension with sec 1 / D-0905:** derived-only cannot shrink anything. The cold archive as the first
  authoritative volume needs a founder ruling. New lab-only Phase 0c (read-only) comes first.

## 11. Rollout: DuX1 as a standing live part of Du, as a native filetype (founder, 2026-12-11)

**Designed, nothing built.** Rewritten the same day after four rulings. Rulings: D-1468 (travis) new record kinds are
born in DuX1, existing stores stay and are mirrored; D-1470 (travis) the native binary file is the truth, text is a
guaranteed view, the name stays DuX1 (reverses D-0905); D-1471 (travis) Python first, with a byte layout that does not
depend on Python; D-1472 (Claude, not the founder) the link record of 11.2; D-1469 (Claude) first consumer is the night
pair reading. Open for the founder: D-1473 (the standing of a link Du asserts himself).

**Founder, chat 2026-12-11:** "I think we are ready to roll this out as more commonplace. ... I think we need to make
it a full fledged part of this." "Yes, new kinds first." "We were designing a new filetype. We had a prototype, dux1.
We have learned quite a bit from it. ... can we make it better so it can do all this and potentially still be able to
beat other file types by having parts of our data compressed and indexed so it is retrievable super quick as part of
the reader/writer??" On text as the truth: "The problem with compiled with text is we lose our functionality. Can we
do both?" "Yes, native is the truth." "We will keep it dux1 as it is still experimental as such." "Yes, Python first."

### 11.1 What was found first (F-6934, F-6935)

- Nothing in `core/` or `nodes/` reads or writes DuX1. `scripts/dux1/door.py` is a lab reader; `core/memory_service.py`
  has one public read, `ask()`, with no DuX1 path.
- The record kinds are enough (`rel`, `assess`, `pattern`, `bracket`, `member`, `geom`, `space`, `rev`). The link is
  too thin: `scripts/dux1/journal.py:46` requires `from`, `to`, `tier`; `schema.py:22-41` registers 18 types.
- Gaps that repeat across 16 plans and about 25 live link stores: no number on a link (12 live stores); about 25
  unregistered types; no verdict by a named rater and no several-raters-on-one-pair; only two ends (no one-to-many,
  no order, no data per end); no weight that changes and decays; no against / partly / does-not-bear; no pin to the
  end's version; an end that is text or a hash; no mark on a link; no rating on part of a record; no delay on a link;
  no rater on a group membership.
- Of the old multidimensional work, three structures have tested support: text-embedding closeness as a proposer,
  co-recall spring weights (F-1316, D-0215), stored measured shapes. Situation coordinates behave as labels, not
  distances (F-3366, F-5898). The format hosts many spaces and never combines them into one distance.
- Python speed (F-6935, synthetic, 5M links): filtered links-on-one-record 5.1 microseconds, two hops 14, index build
  0.70 s, 34 MB; a per-record Python loop decodes about 150 times slower than a bulk array read.

### 11.2 The link record (D-1472, Claude)

1. A link is a claim with a list of two or more ends. Each end has a role, an optional order, an optional pin to a
   version, and small data of its own. An end may be a whole record, a part of a record (a span or a field path), or
   another link. Text is minted as a record first, so every end has an id.
2. Scores and verdicts are readings about a link, not fields on it: one reading per rater, the rater named (which
   model and lane, or which person), the method and its version, a verdict from that link type's own vocabulary
   (including against, partly, does-not-bear, unclear), and for a number the space it was measured in. Never averaged.
3. A multidimensional link is one link with readings in several named spaces.
4. A changing weight is stored as periodic snapshot readings; raw updates are kept cold. Decay is a rule in the
   computation of the current value, not a stored fact.
5. Membership of a group is a link, so it has raters and confidence.
6. The type registry stays strict: a type declares its roles, its verdict words and its inverse. An unregistered type
   stays a candidate.
7. Not built until a test needs it: validity intervals, region footprints, cyclic time coordinates, per-coordinate
   confidence.

### 11.3 The file (D-1470)

- **Native is the truth.** A live tail (append-only, each record framed and checksummed) and sealed segments (sorted,
  column-encoded, compressed, indexed, never changed, memory-mapped by readers).
- **Text is a guaranteed view.** Nothing may exist in the native file whose meaning the text form cannot express.
  At seal time a segment is exported to text, read back, and its content hash compared; a segment that fails is not
  sealed. Each sealed segment keeps a compressed text export in cold storage.
- **Proving period.** Every record is written to the native file and to a plain text journal beside it, with a nightly
  agreement check. The founder ends the period by ruling.
- **Techniques to specify and measure, not yet chosen one by one:** integer ids with a name dictionary; per-column
  encodings; a sorted link list per record in both directions; bitmap sets for type, rater and visibility, with
  visibility applied by the reader itself; a per-segment filter for "these ends, this rater"; text compressed with a
  dictionary trained on Du's writing; vectors in per-space files at one byte per number with the full version cold;
  content hashes as ids for unchanging blocks; a sequence number on every record (read-as-of, undo points); smallest
  and largest time per chunk; periodic rollups of a changing weight; a chained hash over segments.
- **Python rules (D-1471):** no per-record Python loop on a read path; bulk work through arrays, the compressor and the
  bitmap library; nothing long on Du's event loop; the byte layout is specified independently of Python.

### 11.4 The live doors (unchanged in intent from the first draft)

1. One live write door in `core/`, one owning process per volume. Every record carries author, source and confidence,
   never 1.0. It fails open and sits behind a switch that defaults off.
2. One read door behind the memory service. No faculty opens a volume. Visibility decides what may be returned to Du:
   no hidden ratings, no script candidates, no world truth (D-0434).
3. Record-only first. A consumer's first reader is switched on by its own ruling after its rows have been read.
4. Existing stores are mirrored by the scheduled converter (sec 6c).
5. Planning guideline (D-1469): a plan that stores a claim, a link or a rating says whether it uses DuX1, and if not, why.

### 11.5 Build order

| step | what | needs |
|---|---|---|
| S0 | The specification: the link record of 11.2 as record definitions, and the byte layout of 11.3, what carries over from the prototype and what is retired (J-5945). **Written:** `docs/reviews/jsondu_format_spec.md` section 4 (N1) | none (founder waived the read) |
| S1 | Reader and writer in the lab: tail, sealing, text round trip, link lists, bitmap sets; converter from prototype volumes | S0 |
| S2 | Benchmark against the text-plus-SQLite prototype on a synthetic volume of a few million links and on real converted volumes: links on one record, has-this-pair-been-read, visibility-filtered read inside 250 ms, size on disk, cold-disk read, forced-to-disk writes | S1 |
| S3 | The live write door, switch off, both forms written (J-5946) | S2 passing; Du down to wire, restart to run |
| S4 | First consumer: night pair reading, record-only (D-1469) | S3; the Phase 4a re-run passing its bar |
| S5 | The read door in the memory service | S4 rows read |
| S6 | Follow Line structured links, ask_back links; then the scheduled converter for mirrored stores | S3 |

### 11.6 Kill and revisit conditions

- The native writer loses or corrupts a record in the proving period, or the seal-time round trip cannot be made
  lossless: back to text as the truth (D-1470 defeater).
- S2 shows lookups no faster than the prototype: the layout is reworked before any live door.
- A live write slows a cycle or a write failure stops one: the write door goes off.
- A record Du should not see is returned: the read door goes off and the visibility filter is audited.
- A real-volume read misses 250 ms, or DuX1 work blocks Du's event loop: the compiled-core question reopens (D-1471).

### 11.7 Not decided here

- D-1473: the standing of a link Du asserts himself.
- How many links "lots" is; S2 uses a few million until the founder names a figure.
- Segment size, where live volumes sit on disk, and how they are backed up.
- Whether the prototype's lab volumes are rebuilt (J-5711) or converted straight into the native form.
- Open questions 1 to 3 of sec 8.
