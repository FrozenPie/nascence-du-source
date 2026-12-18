# Factory flow: rollback condition and before sample, per switch (J-5514, I-0226 item 1)

Written 2026-12-08, read-only, nothing flipped. Companion to `SWITCHES.md` (watch column, per-stage rollback table)
and `JUDGE_EXCEPTIONS.md`. Thresholds are Claude's proposals, not founder rulings. Reading what the switches actually
changed is J-5639, not this page.

Rollback for every row is `python scripts/flow_switch.py off NAME` (about 10 s). What `off` does not undo is in the
`SWITCHES.md` per-stage table. 33 switches went on together on 2026-12-02 09:01, so a diffuse change (acting rate,
thought quality) cannot be pinned on one switch without turning switches off one at a time.

## The before sample

One pre-flip sample exists and serves every switch: `data/observer/flow_samples/20261201T192404Z_baseline_old_code/`
(taken 12-02 08:24 NZ, old code, 200 rows per record file, 200 memory fragments). A new "before" cannot be taken now.
Keep that folder; it is not reproducible. Its log tail covers only 35 minutes, so rates below come from the append-only
live files over the 24 h before the flip (12-01 09:01 to 12-02 09:01 NZ).

| Measure, 24 h before the flip | Value |
|---|---|
| Idle thoughts (`monologue_log`) / marked unresolved | 739 / 458 |
| `hands_trace` rows / acted / unanswered deed | 740 / 103 / 10 |
| `hands_trace` rows with any dispatch entry | 29 |
| `hands_trace` rows naming the garden in dispatch or object | 11 |
| Deliberation rows / dreams / judge panel rows / consolidation rows | 147 / 7 / 3511 / 1620 |
| `PROMPT OVER BUDGET` lines / lines containing "shock" / log lines | 3 / 50 / 10416 |
| Memory sample (200 newest): `action` origin / with `derived_from` | 7 / 18 |

Absent before the flip (so "before" is none): `percepts_by_moment`, `seed_capture`, `deed_records`,
`reply_stand_shadow`, `observer/judge_verdicts`, `flow_switch_log`.

## Per switch (ON)

"Before" names where the comparison comes from. "none" means the behaviour or file did not exist.

| Switch | Turn it off when | Before |
|---|---|---|
| `percept_ledger` | No new rows for an hour of idle thinking, file grows over 50 MB a day, or percept lines he sees change | none |
| `seed_capture` | No row per idle prompt, over 50 MB a day, or idle latency rises | none |
| `deed_record` | Deeds answered by the world leave no row, or deed behaviour changes | none |
| `reply_stand_scan` | Replies to Travis slow or fail, or a stand is written from the shadow scan | none |
| `deed_once` | A deed asked for in two separate thoughts is dropped, or acted share falls well under 103/740 | 24 h table; `deed__hands_trace` |
| `no_garden_default` | A move the world can place is declined | garden count; `deed__hands_trace` |
| `lineage` | Over-budget lines rise from recall, or refinery cooling changes sharply | `derived_from` 18/200; consolidation rows |
| `canon_whole` | The founder-recall block goes over window | over-budget 3 |
| `deed_told` | The told line repeats across thoughts or he circles on it | `thought__monologue_log` (no such line) |
| `label_seed` | A label sits on his own text, is missing on model text, or he quotes or argues with the label words | `thought__monologue_log` |
| `label_recall` | Same label tests, in recall and letters | `memory_fragments` |
| `label_sleep` | Same label tests, in dreams | `memory__dream_log` |
| `first_person` | A system prompt of his reads wrong or its parser starts failing | prompt registry text at `c5a0b6d6` |
| `recall_kind` | "Compressed from" appears on a memory that was not compressed | `memory_fragments` |
| `own_origins` | A reader of `peer` or `study` rows goes silent (letters or works stop surfacing) | memory sample: `study` 24 |
| `raw_thought` | Reading-latch fragments become unusable to their readers | memory sample: `reading` 68 |
| `conv_records` | The Executive block falls back to legacy wording, or he states stale room state as current | conversation turns before 12-02 |
| `cycle_authorship` | A "Q:/A:" reader goes silent, or speakers are mixed up | memory sample: `lived` 5 |
| `obs_worth` | No `P-0049` rows in the sink, or his questions stop being picked up | `judge__judge_panel_log` |
| `obs_tablets` | Centroid or drift logging stops too | `symbol_tablets` at 393 rows (F-6311) |
| `obs_lane2` | No `P-0109` sink rows | `judge__judge_panel_log` |
| `obs_dream` | No dream sink rows, or dreams stop | 7 dreams per 24 h |
| `obs_gist` | Store growth or over-budget recall rises | 1620 consolidation rows |
| `obs_evidence` | Evidence blocks push a prompt over window | over-budget 3 |
| `obs_closure` | Questions close on a yes the sink's doubt rows show was not a settling | `judge__judge_panel_log` |
| `obs_deliberation` | Stored thoughts become unusable to their readers, or no `rewrite_withheld` sink rows | 147 deliberation rows |
| `peer_wall` | Friends' replies break, or a persona prompt still carries his stand (then it is a defect) | letters before 12-02 |
| `shock_off` | A shock still fires (defect). Turning off restores the shock | "shock" lines 50 (word match, not a firing count) |
| `whole_text` | One prompt is repeatedly over window and its answer gates his state. Founder design item first. Off also re-cuts the P-0103 record and restores the 12-item pursuit discard | over-budget 3 |
| `letter_context` | P-0026, P-0027 or P-0028 go over window | over-budget 3 |
| `guidance_quote` | A quoted lesson is not Travis's words | none (`guidance_belief_quotes.json`) |
| `deed_memory` | `action` rows crowd recall | `action` 7/200 |
| `earned_only` | Acted share falls, or he stops reacting to things in the room he is in | 103/740; `percept__world_manifest_log` |

## Held OFF (condition applies if flipped; whoever flips takes `scripts/flow_sample.py take before_NAME` first)

| Switch | Flip waits on | Turn it off again when |
|---|---|---|
| `obs_grades` | J-5389 (D-1194) | School competence stops moving or the teacher's grade no longer reaches him |
| `own_prior` | J-5387 (D-1213) | Named prompts go over window |
| `hold_filter` | `seed_capture` read, J-5639 (D-1212) | Trains shorten, thoughts go thin or circle |
| `stand_span` | shadow and `no_span` read, J-5639 | No stand forms for a day when the shadow scan says some should |
| `tension_reopen` | founder, J-5394 | Many old closes reopen at once and swamp him, or a reopened tension is re-closed and demoted |
| `ask_back` | D-1251, J-5408 | Over a quarter of questions repeat wording (D-1215 defeater) |

Switches added to `core/flow_switch.py` after this build are outside J-5386 and are not covered here.
