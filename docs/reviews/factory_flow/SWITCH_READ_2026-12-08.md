# Factory flow switches: what the records show (J-5639, 2026-12-08)

Read-only on Du's stores. Switches set 2026-12-02 09:01, none flipped since. First boot with them 12-03 02:13 (brief),
then live from 12-06. The only before sample is `baseline_old_code`; all 33 went on together, so only effects with their
own signature can be tied to a switch.

## Per switch

| Switch | What the records show |
|---|---|
| `percept_ledger` | Working: 2,948 rows 12-06 to 12-08, 2,657 earned. |
| `seed_capture` | Working: 943 rows. About 70% of parts are `unclassified`; `mid` and system-prompt hash are null on every row. |
| `deed_record` | Working: 173 rows (look 149, cat 11, move 5, other 8). |
| `reply_stand_scan` | Working but thin: 4 rows, all would-form with a matching span. |
| `lineage` | Visible: `derived_from` filled on 767 of 2,595 newer memories, 310 of 3,405 in the nine days before. Cold share 2% against 8%, confounded by age. |
| `deed_memory` | `origin=action` 250 of 2,595 rows, 55 of 3,405 before. Recall crowding not measured. |
| `no_garden_default` | Visible: "ACT move declined: no place the world can resolve" lines. |
| `deed_once`, `deed_told` | Cannot be told apart. No drop rows found. Some seed rows hold "I meant to" / "I could not", not confirmed as the told line. |
| `label_seed` | Visible: "(suggested to me, not checked)" in 365 of 943 seed rows. No `provenance.seed` sink row. |
| `cycle_authorship` | Visible: sidecar 118 rows; no new memory starts "Q:" (105 before). |
| `own_origins` | 1 `work` row; no `my_letter` row in the newer rows. |
| `raw_thought` | No newer memory starts "I opened" (6 before). |
| `obs_worth` | Visible: 40 sink rows; `curiosity_worth_scores.json` unchanged since 12-02. |
| `obs_tablets` | Visible: 12 `tablet_due_not_written` sink rows. |
| `obs_lane2` | Visible: 7 sink rows. |
| `obs_dream` | Visible: sink rows from the dream judges (P-0107, P-0141). |
| `obs_gist` | Visible: 102 sink rows. |
| `obs_evidence` | Visible: 402 sink rows. |
| `obs_closure` | Visible: P-0131 32 rows (18 no, 13 unavailable, 1 yes), P-0062 31 rows (30 objected). These closed on his yes. The rollback rule asks whether those doubts show a non-settling: not judged here. |
| `obs_deliberation` | Visible: 157 `rewrite_withheld`; `deliberation_log.jsonl` stopped 12-02 08:02. |
| `guidance_quote` | File written (last 12-07 23:04). |
| `whole_text`, `letter_context` | See over-budget table. |
| `canon_whole`, `label_recall`, `label_sleep`, `recall_kind`, `first_person`, `conv_records`, `peer_wall`, `shock_off`, `earned_only` | Not told apart: no own record, or not checked. |

## hold_filter gate (D-1212)

Rows read. 633 of 944 prompts had a held train, and none had a recognised carry, so the filter as built would have
changed nothing. Fixed in 0ce9a9ce (takes effect at the next restart; switch stays off). Applying the fixed typing to
the captured rows: a held prompt would go from about 13.3k to 7.2k characters, about 3 parts held back (mood, opener
notes, open questions). Two points to settle before any flip: the wandering trail (about 6.0k, mixed sources) is kept
as a percept, and no support line is ever recognised, so "one support line" is in practice none.

## stand_span gate

Not met as evidence. 4 reply rows, all would pass. `no_span` sink rows cannot exist while the switch is off, and the
idle-thought scan does not ask for a span while off, so nothing shows what it would reject there.

## Prompt registry

Of the rows SWITCHES.md names, stale: P-0011, 0026, 0027, 0028, 0035, 0037, 0038, 0049, 0062, 0068, 0069, 0072, 0083,
0089, 0090, 0100, 0103, 0109, 0137. Not stale: P-0041 (done), P-0131, P-0152, P-0153. Whole registry: 111 of 167 stale.

## PROMPT OVER BUDGET since 12-03 (88 lines; design items, never cuts)

| caller | port | cap chars | lines | min | max | last |
|---|---|---|---|---|---|---|
| _gen_json | 11441 | 12288 | 50 | 14774 | 25451 | 12-06 |
| ? (unlabelled) | 11442 | 24576 | 18 | 24708 | 27639 | 12-08 |
| _judge_defeater (P-0037, live gate; J-5628) | 11440 | 24576 | 9 | 33134 | 111525 | 12-08 |
| consolidate | 11441 | 12288 | 5 | 17329 | 24850 | 12-08 |
| compose_letter | 11442 | 24576 | 5 | 103812 | 103850 | 12-08 |
| InnerMonologueNode._think (not truncated, F-6551) | 11433 | 73728 | 1 | 85023 | 85023 | 12-08 |

The hubs on 11440 and 11442 are running with `--ctx 8192`. What happened to the 104k and 111k prompts there (refused,
failed or shortened) was not established.
