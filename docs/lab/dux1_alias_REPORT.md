# DuX1 alias reading pass, 2026-12-02

Lab only. No model call, nothing in Du reads this, nothing under `data/` touched. Rater
`agent:claude-alias-pass-2026-12-02`, method `reading`.

## What was done

1. `scripts/dux1/alias_dump.py` lists every factory record with its streams, hop file:line strings, code symbols and
   any rule claim: `docs/lab/dux1_alias_data/spellings.tsv` (460 records, 464 distinct spellings, 295 records and 299
   spellings on a stream) and `changes_unresolved.tsv` (the 76 changes with no factory).
2. I read all 295 on-stream spellings and the 76 changes. A claim needed the same file:line, the same function, the
   same prompt id, or text in the stream or census record. Line numbers were checked with `git show c5a0b6d6:<file>`
   (the tree the streams were traced on; the working tree has moved 100+ lines since).
3. `scripts/dux1/alias_claims.py` holds the claims as tables and writes them through `journal.run_conversion` as run
   `alias-reading-1` into a COPY of the stream volumes at `docs/lab/dux1_alias_data/volumes`. The source folder
   `docs/lab/dux1_streams_data` is byte-for-byte unchanged (the test checks its digests).

The claims sit in the copy's `factory_review` volume, not a fourth volume: the schema volume gives `MAY_BE_SAME`,
`ALIAS`, `CANONICAL` and `CHANGES` to `factory_review`, and a new volume writing them fails V17. The run only
appends: 147 new lines, 0 revisions, 0 tombstones.

## Numbers (the door, `factories_by_impact`)

| | identities on a stream | changes with no factory |
|---|---|---|
| each FACTORY record as written (`same=False`) | 295 | 76 of 232 |
| with the 17 symbol-rule claims | 278 | 76 |
| with the 24 reading claims added | 257 | 17 |

Reading claims: 15 fairly sure, 8 somewhat sure, 1 unsure. 17 say two script spellings are one function or one
line range (for example `look gate`, `Orchestrator (look gate)` and `orchestrator keyword look gate`, all
`core/orchestrator.py:653-676`). 7 say a spelling with no prompt id is a registered prompt site (for example
`voice_fidelity shadow judge` is P-0120, `scholar.consult` is P-0081, the idle thought prompt is P-0022).

Changes: 59 of the 76 now name a factory (75 `CHANGES` links, `by: agent`, reason and confidence in the link body:
35 changes fairly sure, 22 somewhat sure, 2 unsure). 17 stay without one: 12 are a new helper or store that does
not exist yet, 2 are not a station (a comment, the launcher), 3 are a constant or loop no hop traces.

Validation passes on the output folder (V18 included); the 60 unresolved cross-volume links are the same 60 the
source folder has (changes touching files no hop names). Biggest factories after merging: `wandering.render`
(11 streams, 3 spellings), P-0022 idle thought (11 streams), `wandering.perceive` (10 streams, 30 losses).

## Left unclaimed: 151 on-stream script spellings

- 118 have no second spelling that shares a file:line, function or prompt id. As far as reading shows they are
  distinct stations.
- 21 name two or more stations in one hop (`look gate / self_facts gate`, `core.moment.record + store_fragment`).
  One record cannot be an alias of several. This is the real remaining gap and it is a format question, not a
  reading one: a hop needs to run at several factories, the way a hop naming several prompt ids already does.
- 6 share a function with another spelling but are a different branch, or a caller the tracer kept apart from its
  callee in the same stream.
- 6 look like a prompt site or judge with nothing to tie them to a registered prompt. Resemblance only, not claimed.

The full list with reasons is in `docs/lab/dux1_alias_data/claims.tsv`.

## Nine of the 17 symbol-rule claims look wrong to this reader

They are not rejected in the output (that would revise another writer's records); `alias_claims.DOUBTED` lists them.

- `_write_output gates` and `_write_output` are in different files (ConsolidationNode and CuriosityNode).
- Seven lump blocks of `_think` that sit hundreds of lines apart; the shared symbol is the 3,598-line function.
- `_route_act (kind == observe)` and `(kind == move)` are two branches that do different things.

With those nine rejected (simulated in a temp copy) the count is 266, not 257. A reader or the founder should
decide whether "a block of a giant function" counts as the function; this pass assumed it does not.

## Limits

- One agent, one pass, not calibrated; the confidence words are the reader's own.
- The 98 census script factories (file-level, off-stream) were not matched to hop spellings: a function is part of
  such a factory, not the same thing, and `MAY_BE_SAME` would be the wrong claim.

## Tests

`python -m pytest tests/test_dux1_alias_pass.py`: 11 passed. The four DuX1 pytest files together: 55 passed.
`python scripts/dux1/run_phase0_tests.py`: 118 tests, 118 passed, 0 failed.

Rebuild: `python scripts/dux1/alias_dump.py`, then `python scripts/dux1/alias_claims.py` (a second run writes nothing).

## Second part, same day: one record that stands for several stations (STANDS_FOR/1)

The 21 unclaimed spellings above are 22 in `alias_claims.DECLINED` (one, `look gate / self_facts gate`, was already
the canonical of a symbol-rule claim, so `unclaimed()` did not count it). The founder's instruction was to upgrade
the format so one record can name several stations. Rater and method as above.

### The shapes in the 22

| shape | n | example |
|---|---|---|
| sequence: all run in the hop, in a known order | 14 | `record_reply + store_fragment` |
| alternatives: one of them, by branch | 5 | `peer reply / first letter / Travis letter prompts` |
| a caller (or holder) with what it calls | 3 | `store_from_cycle -> store_fragment` |
| a true mislabel | 0 | |

Two names give the parts in the reverse of execution order (`core.moment.record + store_fragment`,
`store_fragment(inner_thought) + activity_memory.record`); the claim states the order read in the code.

### The format addition

- `STANDS_FOR/1`, an `assess` record in the review volume: `target` (the record that stands for several), `mode`
  (`sequence`, `alternatives`, `contains`), rater, method, confidence in words, reason. A claim, never a merge or a
  split: the FACTORY record and its hops stay as written. It is withdrawn by status `rejected` on the claim or on
  its COMPOSITE link; one part is disputed by `rejected` on that PART link.
- `COMPOSITE/1`: link from the claim to the record. `PART/1`: link from the claim to each station, with `ord` and
  `to_vol`. In `sequence` the `ord` is execution order; in `contains` the part with `ord` 0 is the holder. The
  links are not called MEMBER because `member` is already a record kind and brackets already give MEMBER_OF edges.
- A part with no FACTORY record yet is still linked. The validator lists it as unresolved (like any cross-volume
  link to a record not written yet) and it resolves if the record is ever written.
- With MAY_BE_SAME: a part is resolved through the sameness claims (a part may have a canonical); a part may itself
  be a composite and is opened in turn. A record that stands for several is not one station, so while splitting
  the door does not follow a sameness claim INTO a composite. `members_of` lists such a claim under `disagree`.
- Validator rule V19 (`scripts/dux1/validate.py` `_check_stands`): mode is one of the three; confidence is words
  and not "certain"; exactly one COMPOSITE link, to the target; at least two PART links; no part is the record
  itself; `sequence` needs a distinct `ord` on every part; the other modes refuse the same part twice; `contains`
  needs exactly one `ord` 0; a COMPOSITE or PART link must start at a STANDS_FOR claim; no cycle. Rater, method
  and target were already V18; a part that does not exist inside one volume was already V06.
- Door (`scripts/dux1/door.py`): `members_of(record)`, `stands_in(station)`, `stations_of(record)`.
  `factories_by_impact(split=True)` (`door_streams.py`) counts a hop at a composite toward each of its stations.
  `split` is off by default and the answer is then identical to before, key for key.
- No projection change was needed: `edge` already holds every relation with `ord` and `to_vol`. `mode` is a
  declared indexed key, so `count_by("STANDS_FOR", "mode")` works.

### The claims

`scripts/dux1/stands_claims.py` (table `STANDS`) writes run `stands-for-1` into the same copy,
`docs/lab/dux1_alias_data/volumes`: 20 claims, 20 COMPOSITE links, 50 PART links in `factory_review`, and 8 schema
records (type, owner, relation type) in the copy's `schema` volume. 98 new lines, 0 revisions, 0 tombstones.
`docs/lab/dux1_streams_data` was not written. List with reasons: `docs/lab/dux1_alias_data/stands_claims.tsv`.

- 20 of 22 claimed: 13 sequence, 4 alternatives, 3 contains; 10 fairly sure, 9 somewhat sure, 1 unsure.
- 23 of the 50 parts are existing FACTORY records. 27 (26 distinct stations) are functions with no record, linked
  under the id the map writer would give the symbol. Three free-text parts with no record and no symbol are kept
  as text in the claim (`parts_unlinked`), not linked.
- `per attempt: whole deed pipeline` stands for three hop records that tile its lines; two are composites.
- Left unclaimed, 2: `retrieval + library + founder route` (only `founder route` has a record; the other two are
  free text) and `concerns.current_concerns / peers._du_world_context` (the symbol's id is already the file-level
  census factory for `core/concerns.py`, and a function is not that factory).

### Numbers (the door)

| | identities on a stream | changes with no factory |
|---|---|---|
| as written | 295 | 76 |
| with the symbol claims | 278 | 76 |
| with the reading claims (`split` off, also after this part) | 257 | 17 |
| `split` on: stations that have a record | 238 | 17 |
| `split` on: stations named by a claim, no record yet | + 26 (264 in all) | |

The 20 composites stop being identities; `orchestrator self_facts gate` becomes one again (the symbol rule had
folded it into the composite). 44 stations gain hops through the claims, 18 of them existing records:
`store_fragment` 5 to 14 hops, `dispatch.dispatch` 6 to 8, P-0009 5 to 6, P-0007 4 to 5, `look gate` 3 to 4,
P-0026 / P-0027 / P-0028 1 to 3 each. Changes with no factory stay 17: no change names a composite.

Top five by streams with `split` on: `store_fragment` (14 streams, 30 losses), `wandering.render` (11),
P-0022 idle thought (11), `wandering.perceive` (10, 30 losses), `dispatch.dispatch` (7 streams, 8 hops). Before:
`wandering.render`, P-0022, `wandering.perceive`, `InnerMonologueNode._think` (6), and the composite
`store_fragment(inner_thought) + activity_memory.record` (5).

### Limits and questions for the founder

- One agent, one pass, not calibrated. Call order was read at commit c5a0b6d6 for each sequence; whether two
  `alternatives` can both run in one thought was not read (said in each reason).
- Q1. For `alternatives` a hop is counted at every alternative, because the record does not say which branch ran.
  Should it count at each (built), or at none until a branch is known?
- Q2. 26 stations are named by a claim and have no FACTORY record. Should the map writer create a record for a
  function a claim names, or do they stay named-only until a stream traces them?
- Q3. Is a block of `_think` that holds several latches ("legacy phrase latches") one station or several? It is
  kept as text here, the same open question as the nine doubted rule claims above.

### Tests

`python -m pytest tests/test_dux1_stands_for.py`: 38 passed. All DuX1 pytest files: 111 passed (73 before).
`python scripts/dux1/run_phase0_tests.py`: 118 tests, 118 passed, 0 failed.

Rebuild: `python scripts/dux1/alias_claims.py`, then `python scripts/dux1/stands_claims.py` (a second run writes
nothing).

## Third part, same day: records for the stations a claim names (founder ruling D-1226)

Ruling, verbatim: "Count at every branch, give the 26 their own records." Rater and method as above.

### Count at every branch

Already how the door counted. `stations_of` (`scripts/dux1/door.py:600-618`) opens a composite the same way for all
three modes, and `factories_by_impact(split=True)` (`scripts/dux1/door_streams.py:106-127`) adds the hop to every
station it returns. No test pinned it for `alternatives`; `tests/test_dux1_named_stations.py`
(`test_an_alternatives_composite_counts_its_hop_at_every_branch`) now does. No code change.

### The 26

`scripts/dux1/named_stations.py` writes run `named-stations-1` into `docs/lab/dux1_alias_data/volumes`
(`docs/lab/dux1_streams_data` not written): 40 new lines, 13 revisions, 0 tombstones. List:
`docs/lab/dux1_alias_data/named_stations.tsv`.

- **25 got a FACTORY record** (`by: agent`, in `factory_map`) under the id the PART links already name, so the
  links resolve by themselves; no link was repointed or revised. Each record holds `source` (file, symbol, the
  `def` line range at commit c5a0b6d6, checked with `ast` by `verify_sources`), `named_in` and a note with the call
  that ties the stream's name to the symbol.
- **1 is an existing record under another spelling**: `activity_memory.record` is the function the record
  `activity_memory.record('unpack', 'the parcel from Travis')` calls (its hop cites the call,
  `core/care_package.py:330-334`). No record written; one `MAY_BE_SAME/1` claim (somewhat sure) from the named id
  to that record. The door now counts the composite's hops at the existing record.
- **0 could not be located.** Two names needed reading: `set_down` is `goal_offer.set_down_later` (called at
  `nodes/inner_monologue_node.py:6436`; `frontier.set_down` is another function, not called there), and
  `work_grade_shadow` is `work_grade_shadow.grade_and_record` (awaited at `:7032`).
- The 13 revisions are the earlier STANDS_FOR claims whose `parts_not_written` list is now shorter (a `rev` line
  each; the first line stays in the file).
- Kept apart, no sameness claim: `_route_act` and its three branch records; `follow_line.board` and
  `follow_line.board_async` (wrapper and callee); `follow_line.settle` and the prompt records P-0131 / P-0062 inside
  it; a function and the file-level census factory of its file.

### The two composites left unclaimed

- `retrieval + library + founder route`: claimed, `sequence`, somewhat sure, four parts in line order of
  `core/orchestrator.py:959-1068`: `Orchestrator._retrieve_memory` (new record, def :2102-2187, awaited :960),
  `scholar.consult` (existing record; it cites :2305-2318, the head of `_consult_library`, awaited :983), the
  guidance note `relevant_belief_with_id + _phrase` (existing, :1010-1027; the hop adds `guidance_note` though its
  name does not say so), `founder route` (existing, :1041-1052). Affective, epoch/theme and symbol retrieval and
  the guidance shadow task are kept as text.
- `concerns.current_concerns / peers._du_world_context`: what collides is the id. `native_streams.slug` drops every
  mark, so `concerns.current_concerns` (a function) and `concerns (current concerns)` (the census name of the file
  `core/concerns.py`) both give `fac:s:concerns_current_concerns`. Smallest fix, built: the function's record is
  written under its module-qualified name, `core.concerns.current_concerns` (`fac:s:core_concerns_current_concerns`,
  def `core/concerns.py:120-164`), as the map already does for `core.moment.record`. No format change. The claim is
  `alternatives` (somewhat sure) with `_du_world_context` (existing record, `core/peers.py:919-947`).
  Not built, a design choice for the founder: whether function stations should have their own id space (for
  example `fac:fn:`) so a prose name can never fall on a function's id, and whether a function should be linked
  to the file-level census factory it is part of.

### Numbers (the door, `split` on)

| | before | after |
|---|---|---|
| station identities with a record | 238 | 263 |
| stations named only | 26 | 0 |
| identities in all | 264 | 263 |
| composites opened | 20 | 22 |
| changes that resolve to no factory | 17 | 17 |
| unresolved cross-volume links | 87 | 63 |

264 becomes 263: one named station is an existing record (-1), two composites stop being identities (-2), two new
records come from opening them (+2). Top five by streams, the same before and after: `store_fragment` (14 streams,
30 losses), `wandering.render` (11), P-0022 idle thought (11), `wandering.perceive` (10, 30 losses),
`dispatch.dispatch` (7 streams, 8 hops). Validator: ok, no errors.

### Limits

- One agent, one pass, not calibrated. Line numbers are those of commit c5a0b6d6; the working tree has moved.
- Nothing is said here about blocks of `_think` (Q3 above stays open; a separate pass is reading that function).

### Tests

`python -m pytest tests/test_dux1_named_stations.py`: 17 passed. All DuX1 pytest files: 128 passed (111 before).
`python scripts/dux1/run_phase0_tests.py`: 118 tests, 118 passed, 0 failed.

Rebuild: `python scripts/dux1/alias_claims.py`, `python scripts/dux1/stands_claims.py`,
`python scripts/dux1/named_stations.py` (a second run writes nothing).

## Fourth part, same day: the founder rulings applied (J-5405)

Rulings D-1227 A, D-1232 C, D-1233 D, D-1234 A, D-1235 B, D-1231 A, D-1228 A. Lab only, no model call, nothing under
`data/` written. One append-only run, `factory-rulings-1`, on `docs/lab/dux1_alias_data/volumes`
(`scripts/dux1/factory_rulings.py`): 517 new lines, 112 revisions, 0 tombstones. Every earlier byte is still there
and `docs/lab/dux1_streams_data` was not written. Validator: ok. Lists: `docs/lab/dux1_alias_data/rulings.tsv`,
numbers: `rulings_measure.json`.

### D-1227: function stations have their own ids

- A function station's id is now `fac:fn:` and the symbol as written (`fac:fn:dispatch.dispatch`,
  `fac:fn:InnerMonologueNode._think`). `slug` dropped every mark, which is how a function and a census name met on
  one id; the new id keeps dots and case.
- 91 records re-keyed: 27 from `named_stations.py` and 64 map records whose name is exactly one code symbol. Left
  alone: census factories, composites, and a record that a sameness claim calls a spelling of another (4, for
  example `core.wandering.perceive`).
- "By revision": the old record gets a `rev` line with `rekeyed_to`; a record is written under the new id with
  `rekeyed_from`; one claim (`MAY_BE_SAME/1`, method `rekey_fn_v1`, status established) says the old id is the new
  one. No link was repointed: all 353 RUNS_AT, 239 CHANGES and 60 PART links (56 earlier, 4 new) are at revision 1
  and resolve through the claim. No two functions gave the same new id (the writer refuses if they do).
- Not done: the stream writer (`native_streams.factory_ids`) still writes `fac:s:` for a function. Changing it
  would tombstone on a rebuild instead of revising. `factory_rulings.py` re-keys after any rebuild.

### D-1234: the seven lumped `_think` claims are withdrawn

- The seven same-symbol claims are status `rejected` (claim and both links, by revision, `withdrawn_by: D-1234`).
- The 25 stations of the block map each have a FACTORY record, `fac:st:think.<station>`, with its line ranges and
  blocks (`docs/reviews/think_stations_2026-12-02.tsv`).
- Eight block spellings have a claim from the block map. Each hop range (lines at commit c5a0b6d6) was mapped line
  by line to the tree the block map read and looked up in `think_blocks_2026-12-02.tsv`; `verify_blocks` redoes it.
  Six lie in one station (`MAY_BE_SAME/1`, respect "station of _think"): commitment scan, pursuits and `_think
  trigger` are `observers`; the resolved-thought block is `valence_bridge`; "seed part" is `seed_invitations`;
  "caller" is `correspondence`. Two lie in two stations (`STANDS_FOR/1`, sequence): "seed assembly" is
  `seed_place_senses` then `prompt_build`; "replace + store" is `deliberation` then `store_thought`.
- `_think trigger` was the canonical side of three of the seven and is itself a block, so it got a claim too.

### D-1235: part-of

- 89 `PART_OF/1` links: 64 function stations to the file-level census factory of their file, 25 stations of
  `_think` to `_think`. A census `file` field that names several files is read file by file.
- Not linked, 27: 23 functions whose file has no census factory, 4 whose hops cite several files with no module
  name to pick one (`store_fragment`, `recall_chapter`, `retrieve_founder_memories`,
  `SymbolEvolutionEngine.observe`).
- The door never follows a part-of link when it counts. New question `parts_of(factory)` lists the parts with
  their hops and gives the totals, so a census script's activity can be read without adding it to the ranking.

### D-1233: both counts, and the doubted claims by name

- A doubt is a record now: `DOUBT/1` with a `DOUBTS/1` link to the claim. Two written, for the two doubted
  symbol-rule claims that still stand (`_write_output gates` and `_route_act (kind == observe)`).
- `factories_by_impact` always gives `identities` (every claim not rejected), `identities_without_disputed` and
  `disputed_claims` (claim, both ends, each doubt with rater and reason). `same_as` marks a doubted claim.

### D-1232: reader du and a volume file that is gone

- `get` for reader du answers `not found` at every depth when the volume file is gone, before any file is tried.
  The lab reader keeps the projection's answer at depth id and envelope, now with status `partial`, the volume
  named and a `note`. The Phase 0 test that asserted the old answer is changed.

### Numbers (the door)

| | before | after |
|---|---|---|
| identities, each record as written | 295 | 295 |
| identities through the claims, `split` off | 257 | 262 (264 without the two doubted claims) |
| identities, `split` on | 263 | 270 (272 without the two doubted claims) |
| changes with no factory | 17 | 17 |
| unresolved cross-volume links | 63 | 63 |

Top five with `split` on, the same before and after: `store_fragment` (14 streams), `wandering.render` (11),
P-0022 (11), `wandering.perceive` (10), `dispatch.dispatch` (7). With `split` off the top five changes:
`InnerMonologueNode._think` was fourth with 6 streams, four of them through the withdrawn claims; it now has 2 and
`dispatch.dispatch` (5 streams) takes the place. D-1234's defeater names a change in the top five, so this is put
to the founder (see the job's decision).

### D-1231 and D-1228 (Phase 0b)

- D-1231: `phase0b_batch1.conversion_records` puts chapter scale and exact same-text SAME_IN into the conversion,
  and `build_phase0.gather` calls it. A full build into a temp folder (the lab volumes were not rebuilt): 183
  CHAPTER records and 774 SAME_IN links (445 groups over 10,000 tuple thoughts) in `links`; validator ok; every
  round trip 0 mismatches, chapter scale included. The lab volumes get them at their next build.
- D-1228: `scripts/dux1/ribbon_f2017.py` ran `extract()` on `data/music/Heavyweight.mp3` (md5 as in F-2017; the
  result equals the features cache), built the ribbon and wrote it as one `RIBBON/1` record to
  `docs/lab/dux1_ribbon_data/volumes`; export `docs/lab/dux1_ribbon_data/ribbon_heavyweight.json`. Against F-2017:
  520 s both; width mean 0.298 (0.294); p90 0.569 (0.569); twist 62.2 deg/s (62.7); narrowest section 8 at 0.113
  (0.113); widest section 20 at 0.634 (0.632); last three 0.51 / 0.44 / 0.63 (the same). The original script is
  gone, so its exact normalisation is a reading (energy over the loudest section, brightness over 4000 Hz, onset
  over 8 per second, clipped); the small differences are not explained.

### Tests

`python -m pytest tests/test_dux1_*.py` from a worktree: 191 passed, 1 skipped (180 before: 176 passed, 3 failed on
a CRLF checkout of the `.dux1` files, 1 skipped). `python scripts/dux1/run_phase0_tests.py` with
`DUX1_REPO=C:/Nascence`: 118 tests, 118 passed. `.gitattributes` now keeps `*.dux1` byte-exact.

Rebuild: the three commands above, then `python scripts/dux1/factory_rulings.py` (a second run writes nothing).

## D-1254: the `_think` roll-up beside the ranking (J-5531, 2026-12-08)

New lab question `StreamDoor.rollup_beside_ranking(factory, limit=5, split=False)` in `scripts/dux1/door_streams.py`.
Its items are the ranking as `factories_by_impact` gives it; `rollup` is the factory plus its PART_OF parts, as
unions. Nothing is added to the ranking. Read on `docs/lab/dux1_alias_data/volumes` for `InnerMonologueNode._think`
(25 parts):

| | `split` off | `split` on |
|---|---|---|
| streams / hops / losses | 8 / 8 / 9 | 10 / 10 / 11 |
| place if it were ranked (its parts taken out) | 4 | 5 |

So the ranking is unchanged, but counted as one unit `_think` would be inside the top five in both modes.
