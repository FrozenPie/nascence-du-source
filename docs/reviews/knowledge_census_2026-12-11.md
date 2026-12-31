# Knowledge census, 2026-12-11 (J-5954)

Read-only census for section 1 of the plan "knowledge" (I-0240, I-0241; D-1476 to D-1478). Du was down. No model calls,
no code edits. Counts: scripts using `sqlite3.connect('file:...?mode=ro', uri=True)` and `json.load`, counts only. Live database: `data/memory/nascence.db`; `data/memory.db` and `data/nascence.db` are 0-byte stubs.

One slip: a count script printed truncated `scope` text of about 12 stands to tool output, not to a file.

## 1. Stores that hold something claim-like

| Store (file or table) | Rows | Writer | Source field | Confidence | Evidence link | Conviction-like signal | Reaches a prompt via |
|---|---|---|---|---|---|---|---|
| Object hypotheses: `world_substrate.json` -> `inferences` | 11 on 6 of 729 objects | `core/world_substrate.py:563` `record_du_inference`, from `nodes/inner_monologue_node.py:7113` | none (always his own) | number 0..1 (10 rows 0.3, 1 row 0.6) | yes: `supporting_observations` (11 of 11); observation ids, not memory ids | `outcome` (all UNOBSERVED), `superseded_by` (5) | read-back `core/buses.py:155`, `NASCENCE_LEDGER_HYPOTHESIS_READBACK` default OFF |
| Stands: `commitment_active.json` (+ `commitment_ledger.jsonl` events) | 205 active; 17,639 ledger events (formed 4,266, dissolved 1,737, reaffirmed 814) | `core/commitment_ledger.py:1427` | `cycle_id` only | none | `evidence` only on achieved events (2,250) | yes, richest: `reaffirmed` (149 stands, 1,271 total), `drop_denied` (53 stands, 89 total), `held_since`, `scans`, `load_bearing` | `core/concerns.py:133` ("a stand I took"), scan prompt batches, estate projection |
| What Travis told him: `guidance_beliefs.json` | 244 (tentative 190, promoted 41, superseded 13) | `core/guidance_learning.py:744` `_new_belief` | yes, `source` (all "Travis") | number, 0.8 to 0.95 = how well he understood it (`:755`) | `captures` (244 of 244, quotes); fragment link file has 3 rows | yes: `entrenchment` 0.30 +0.20 per repeat, max 0.90 (`:413-415`), `corroboration_count` (45 rows > 1), `conflict_history` (179 rows) | `core/orchestrator.py:1023` -> `state.guidance_note`; words at `:262`; 2,585 injections logged |
| Identity estate: `identity_estate.json` | 677 nodes (value_earned 283, stand 203, history 139, other 52) | `core/identity_estate.py:309` `seed`, `:573` `sync` | yes, `source` (guidance 244, commitment 203, consolidation 139, ...) | none; `weight` 0.2 to 1.0 | `evidence` list on all 677 (median 1 item); 139 history nodes name a memory id | `weight`, `first_ts` / `last_ts` | `core/identity_projection.py:152` `project`; estate-ask `core/identity_estate_ask.py:48` `ESTATE_ASK_LIVE = False` |
| Wisdoms: `memory_fragments` origin `consolidation` | 1,524 | `nodes/consolidation_node.py:397` | origin; `source_state` for new rows | none | `distilled_from` links to source cycles | none (support judge is shadow, `:225`) | ordinary recall |
| Gists, understandings, standing insights, guidance understandings | 2,273 / 630 / 467 / 45 | `core/memory_levels.py:310`, `core/refinery.py:565`, `guidance_learning.py:1126` | origin | none | `distilled_from` (27,306 links, 2,781 parents) | none | recall; tier index |
| Study notes: `memory_fragments` source_type `study_note` | 5,265 (origin `study` 6,766) | `core/study_note.py:602` `store_note` | book title + sittings (`:599`) | none on the note | yes, to book and sitting | `source_pass` (times re-read) | recall, study prompts |
| Theme stances: `memory_themes.current_stance` | 46 | `nodes/subconscious_node.py:3709-3791`, `core/memory/store.py:4188` | none | none | `member_epoch_ids` | `evolution` text, `epoch_count` | theme recall (not traced) |
| Self-competence: `capability_beliefs.json` | 17 domains | `core/competence.py:110`, `:732` | none | number 0..1 `confidence`, plus measured `accuracy` | counts only (`positive`, `negative`, `calib_pairs`) | `evidence_count`, `stability` | `core/self_claims.py:51` `held_claims` -> `core/self_implication.py:109`, `:232`; self-efficacy block `core/self_efficacy.py:273` |
| Skills he holds: `procedures.json` | 19 (occurred 10, persisted 9) | `core/procedures.py:163`, `:184` | none | number fixed by rung word (`:39`, see section 5) | `evidence`, `defeaters` | yes: `rung`, `durability`, `successes`, `failures`, `days_ok` | `known_text_gated` `procedures.py:544`, called `nodes/inner_monologue_node.py:2985`; arm flag default off |
| Questions and findings: `frontier.json` | 1,422 questions, 437 with a finding (846 resolved) | `core/frontier.py:760` `attach_finding` | `source`, `asked_by` | none | 100 questions name a memory id; edges `answers` 3,165 | `encounters`, `offers` | frontier seed lines |
| Pursuits: `pursuits_active.json` | 1,274 (2 active, 100 saturated); 3,067 `established` items | `core/pursuits.py:843` | `open_source` on 396 | none | none to memory | `advances`, `restates`, `heat` | `core/pursuits.py:914` (labelled seed line) |
| Tensions: `subconscious_state.json` -> `tensions` | 290 | `core/tension_ledger.py` | none seen | not checked | none to memory | not checked | `tension_ledger.identity_block` `:613` |
| Epistemic grade per reply: `provenance_log.jsonl` | 3,738 (+3,137 pre-assess) | `core/epistemic_state.py:309`, `:418`; `core/orchestrator.py:1949`, `:1572` | `dominant_source`, `source_count` | grade word + `self_reported_confidence` number | `evidence_present` flag | none | logged; I did not find a prompt reader |
| Source records: table `source_state` | 1,016 (792 fragments) | `core/source_record.py:193`, `:308` | yes: `writer`, `source_kind`, ordered `sources` | number, 0.8 or 0.95 only: sureness of the RECORD, not of the content (`:21`) | `made_from` edges | none | none ("record only", `:4`) |

Small stores, counted only: object graph `lane2/graph.json` 1,777 referents (derived from the hypotheses, `core/object_graph.py:436-497`); room-item beliefs `belief_ledger.jsonl` 5 (observer only, `core/belief_ledger.py:61`), `retractions.jsonl` 1, garden species 26 known and 1 binding with a 0.05 to 0.98 number (`core/garden_knowledge.py:367`), axiom values 5 kept and 0 earned, symbol tablets 393 over 6 symbols. The stand tier (candidate / held / standing, `core/stand_view.py:65`, from reaffirms >= 1, refused drops >= 2, age >= 7 days and a judged deed link) is derived, not stored, and is OFF (21 shadow rows).

Not checked: peer models (8), sound knowledge (20), affections (109), teacher grades, conversation records, recall wager (924 shadow rows), goals (243; 205 mirror stands). "Wisdom" has no store of its own.

## 2. Share of memories tied to a claim

207,637 memory fragments. Join: every string inside every row of the claim stores, tested for exact equality with a
`fragment_id`, plus `memory_edges` rows from a fragment to a `question` or `frontier`.

| Tie | Fragments | Share |
|---|---|---|
| Named by an identity estate node (the 139 history nodes) | 139 | 0.07% |
| Named by a frontier question | 100 | 0.05% |
| Named by a hypothesis, stand, guidance belief, procedure, pursuit, goal, tension or ledger event | 0 | 0 |
| Edge to a question or frontier (`answers`, `resolves`, `made_from`) | 780 | 0.38% |
| **Union** | **1,019** | **0.49%** |

About 1 memory in 200 ties to anything claim-like, nearly all to questions. No stand, guidance belief or hypothesis
names a memory: F-5294 holds for all 11 hypotheses, 205 stands and 244 guidance beliefs.

Weaknesses: exact id match only (an id cut short or held in another id system is missed); a question is not a claim;
wisdoms and gists ARE fragments (4,939 rows) and link down to sources by `distilled_from`, which I did not count as a
tie to a claim; stands share `cycle_id` with `light_events` (1,439 cycles overlap) but `memory_fragments` has no
`cycle_id` column, so that join is by time only; 45 `understanding_from_guidance` fragments equal the 45 materialised
guidance beliefs by count, but no id joins them.

## 3. What is known at creation, per kind

Already written down in one place: `core/source_record.py:51-61` (`ORIGIN_SOURCE_KIND`, origin -> source kind) and
`on_write` (`:308`), run on every store write while switch `source_record` is on (on since 12-10; 792 fragments recorded). The writing model is to go to table `written_by`
(`:46`, D-1467, built today); it does not exist in the live database yet.

| Kind | Origin value (fragments) | Source kind today | Known at creation | Missing |
|---|---|---|---|---|
| Percept | thermal 1,195, sound 1,151, smell 356, light 254, listening 48 | percept, state `primary` | sense, place, world tuple (`fragment_context`, 148,248 rows) | nothing |
| Idle thought | inner_thought 84,687 | own_thought | seed parts (`made_from` -> seed_part 1,183), model once `written_by` exists | which seed parts were used (confidence 0.8 = given, not checked) |
| Reading | reading 66,470 | outside_text | book, offset, pass (`source_id`, `source_offset`, `source_pass`) | author trust |
| Reading note | study 6,766 | own_note | book + sittings (`study_note.py:599`) | - |
| Dream | dream 3,064 | dream | `dreamt_from` edges (5,342), scenes | - |
| Reply to founder | lived 6,546 (57 with `input_type` human) | unknown: `lived` holds several kinds (`:49`) | `store_founder_utterance` (`store.py:4599`) marks said_to_me (3 rows) | his own reply vs the founder's words inside one origin |
| Deed | action 8,194, activity 701 | own_act | activity event id (18,766 events) | outcome |
| Letter | letter 177, peer 178 | unknown | person edges (`wrote_to` 229, `received_from` 124), `core/letters.py:59` | sent vs received kind |
| Wisdom, gist | consolidation 1,524, gist 2,273, understanding 630 | retelling | source ids (`distilled_from`), faithful flag at `memory_levels.py:310` | support verdict (shadow only) |
| Hypothesis | not a fragment | - | object id, observation ids, his own number | any tie to memory |

Every fragment also has `grounding` (grounded 194,299, derived 13,338) and `abstraction_level` (0: 194,273, 1: 12,792,
2: 572): free inputs to a starting confidence. 135,890 fragments have no `source_type`.

## 4. Existing box-like groupings

| Grouping | Where | Groups | Members | Size (min / median / max) | Confidence on membership |
|---|---|---|---|---|---|
| Chapters | `memory_fragments.chapter_id` | 1,983 | 86,593 | 1 / 1 / 1,845 | none |
| Epochs (sessions) | `memory_epochs` | 799 | 166,295 | 4 / 118 / 1,455 | none |
| Themes | `memory_themes` | 46 | 181 epochs | 2 / 2 / 25 | none (centroid) |
| Encounters (reading) | `encounter_id` | 22,112 | 70,847 | 1 / 3 / 5 | none |
| Sources (book, note, essay) | `source_type`, `source_id` | 5,662 | 71,577 | 1 / 1 / 3,666 | none |
| Gist parents | `memory_links` distilled_from | 2,781 | 27,306 | 2 / 10 / 1,596 | link `weight` |
| Dreams | edge `part_of` | 621 | 2,072 | 1 / 4 / 6 | none |
| Places | `fragment_context.place` | 4 | 148,248 | 8,762 / 40,064 / 62,150 | none |
| Symbols | `symbol_centroids`, `symbol_tablets` | 6 | 393 tablets | 45 / 63 / 96 | `drift`, sample_count |

Also: 39 estate parent nodes over 231 leaves; 181 essays. Place sessions and "essay boxes" as stored groupings: not found. The Lens 2 box script (J-5297,
tuples_in_a_new_light) is lab output only. No grouping stores a confidence for the box or for membership.

## 5. Confidence scales already in the code

| Scale | Where | Values | Shown to him? |
|---|---|---|---|
| Label words | `core/provenance.py:48-53` | fairly sure >= 0.8, somewhat sure >= 0.55, unsure >= 0.3, very unsure; aliases high / medium / low | yes: `label_seed`, `label_recall`, `label_sleep` all ON |
| Epistemic grade | `core/epistemic_state.py:252` | NO_BASIS, GUESS, SUSPECT, THINK, KNOW | not found in a prompt |
| Observation value | `core/observation.py:349-506` | none / low / moderate / high | in percept text (not traced) |
| Procedure rung | `core/procedures.py:39` | occurred 0.40 ... held_under_pressure 0.90 | arm off by default |
| Stand tier | `core/stand_view.py:65` | candidate / held / standing | off |
| Guidance | `guidance_learning.py:413-415`, `:755` | confidence (understanding) and entrenchment 0.30 to 0.90, two numbers | words via the label table |
| Source record | `core/source_record.py:38-40` | 0.95 code held the id, 0.8 given, cap 0.99 | never |

Other word sets: object property SUSPECTED / KNOWN (`core/object_graph.py:477`); hypothesis outcome, 6 words (`core/world_substrate.py:52-58`, off). Also numeric 0..1: capability (`core/competence.py:289`, seed 0.50), recall wager (`core/recall_wager.py:39`, live), teacher grade with spread (`core/teacher.py:159`).

Collision to settle first: D-1478's five rungs ("I doubt this" ... "I am sure of this, though I could be wrong")
overlap the four live label words in `provenance.py`, which the founder already ruled as the one wording table.

## 6. Already decided, and already built but off

Ledger records with the word (findings, decisions, jobs): belief 156, 31, 64; conviction 3, 2, 2; confidence ladder / word / label / scale 3, 2, 4.

- D-1191 (12-01): outside or model text reaches him only with source and confidence. Built: `core/provenance.py`.
- D-1467 (12-11): record the writing model everywhere, carry it in DuX1. Built today; `written_by` table not yet created live.
- D-1341 (tuples_in_a_new_light): no per-coordinate confidence columns until a named reader wants them. This plan is that reader.
- D-0465 (object_epistemic_loop): hypothesis evaluator outcomes stay founder-only until 80% agreement with hand labels.
- Guidance already keeps the two readings D-1477 asks for (understanding confidence, entrenchment). Nothing else does.

Built and off, which this plan would otherwise rebuild:
1. Hypothesis read-back on re-encounter: `core/buses.py:136-155`, `NASCENCE_LEDGER_HYPOTHESIS_READBACK` default off.
2. Stand conviction ladder: `core/stand_view.py`, both switches off; the `standing` rung waits on the deed-link judge.
3. Estate ask (a claim-relevant identity block for the Executive): `core/identity_estate_ask.py:48`, False.
4. Skill line arm: `NASCENCE_KNOWN_TEXT_ARM`, `core/procedures.py:534`, default off.
5. Wisdom support judge: `nodes/consolidation_node.py:225`, shadow only.
6. Source record: on, read by nothing; the natural input for a starting confidence.

The eight named plan cards were read; plan bodies were not.
