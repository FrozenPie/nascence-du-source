# Evidence reads 2026-12-26, group K2 (six plans)

Read-only. No model calls, no code or data edits. Scripts and samples are in the session scratchpad (`K2_*.py`,
`K2_doing_sample.txt`, `K2_follows_sample.txt`). Each plan's state block was updated with `plan_state.py set`
(`evidence_read: 2026-12-26` and `next`); `stage` was not changed.

## noticing_and_doing (F-7903 inferred, D-1694 open, J-6642 spawned)

- Read: `data/idle_prompt_capture/*.jsonl` (6,883 prompts, 12-13 to 12-25) joined to the next `inner_thought`
  fragment within 240 s.
- The line "I am on my way to X." is in 367 of 5,364 prompts since 12-19 (0 of 1,519 before), 38 distinct walks.
- Next thought uses a walking word: 191 of 367 (52%) with the line, 500 of 4,740 (10.5%) without. Names the place
  walked to: wood 75% vs 8%, study 45% vs 3%, shore 64% vs 25%, garden 54% vs 27%. Confounded with being on a walk.
- "When I set out I thought" words: missing on 203 of 367 lines (55%); on 11 of 34 walks with words, the words do
  not name the place walked to (`nodes/idle_thought/seed_part_doing.py:38-49`, fallback to the stated intention).
- Hand read of 24 pairs (Claude; sample index in `K2_doing_sample.txt`): knows he is walking 0, 1, 2, 4, 12, 16, 18,
  20, 21, 22, 23 (11); re-decides whether to set out 7, 8, 19 (3); does a deed from another place 13, 14 (2); the
  rest (8) do not mention the walk.
- The plan states no pass mark for part 1. D-1694 proposes one and asks whether to start part 2.

## provenance_labels (F-7904 verified, no decision, J-6640 and J-6641 spawned)

- Read: `written_by` in `data/memory/nascence.db`, 11,537 rows, 12-11 to 12-25.
- Confirmed: 1,601 rows hold the ollama blob file path as the model name. All are hot lane (:11433), written 12-11
  08:31 to 23:55 UTC, before the J-5966 fix (`core/source_record.py:120-137`) loaded. First good hot-lane row 12-12
  22:24 UTC; none wrong since. A one-off backfill (J-6640, lab), not a code fix.
- Coverage of fragments written since the first row: 11,481 of 17,764. Model-written kinds are nearly whole
  (inner_thought 6,428 of 6,431; study 1,283 of 1,284; dream 122 of 122; teacher 12 of 12). Partial: action 1,534
  of 2,326, essay 130 of 200, lived 389 of 2,365. Reading and sense fragments are 0 by design.
- Switch `assessment_events` is on since 12-13 but `data/assessment_events.jsonl` does not exist (J-6641).
- No founder question: phases 3 to 5 are already ruled builds (D-1467, D-1493).

## sleep_as_a_mode (F-7905 verified, D-1695 open)

- Recount of `docs/lab/J-5653_data/runs.jsonl` (84 seeds per arm): V5 first word "the" 32 of 84 (lab figure
  39.3%, limit 40, pass); quiet/silence/dust 25 of 84 (lab 28.6%, limit 25, fail). V4 offline: "the" 75 of 84.
- Live V4 since 12-09: 237 night thoughts, 205 open with "The" (86.5%), quiet/silence/dust words in 40% (wider
  word list than the lab's; the 12-08 read had 30.1%).
- V5 is built and off (`core/night_mind.py:52`). The "reword or accept" question is now D-1695.

## strings_and_sheets (F-7906 verified, D-1696 open)

- `python scripts/soundscape_mix_shadow_read.py --capped-only` on all 12,569 capped rows: FAIL. masked_share 0.5377
  (band 0.10-0.50), n_audible p90 4 (pass), tick step 0.0 < place step 0.257 on 223 place changes (pass).
- The 844-row PASS (F-6877) covered two quiet days. Masked share is over 0.50 on 7 of 12 days; by place garden
  0.61, wood 0.64, shore 0.56, study 0.26.
- 87% of the masked count is the cap of 4 audible; the masking law alone removes 0.071 of active sounds.
- Phase 2 (J-6545) and P5 (recordings) are unchanged.

## cat_hole (F-7907 inferred, D-1697 open)

- `data/logs/cat_hole_shadow.jsonl` does not exist five weeks after Phase 1. `cat_hole_live` is off.
- This is the plan's first defeater (section 8). Only evidence: `docs/reviews/cat_hole_replay_read_2026-12-08.md`.
- Cause (door open) is taken from F-6180, not re-measured.

## follow_line (F-7908 verified, no decision, J-6644 spawned)

- Follows verdicts since the 12-19 01:08 boot (`data/judge_panel_log.jsonl`): 246 yes of 348 decided, 70.7%; per day
  64% to 85%. D-1563 defeater first half (under half) not met.
- Bias: all 349 judged runs were queued on 12-12 and waited 7.6 to 13.2 days (`data/logs/follow_line_shadow.jsonl`
  `night_wait_s`). The drain is oldest first (`core/follow_line.py:1887-1929`), about 55 a day; 3,795 wait. No run
  made by the 12-19 code has been judged under v3. Not a selection by content, but one day and one code version.
- 39 more returns had no consequence to judge (246 of 387 returns carry a yes, 63.6%).
- Paraphrase half: partial hand read of 20 yes rows; of 5 claim rows with consequences shown, 0 and 12 restate the
  claim, 11 contradicts it, 2 and 14 are real. Too few to rule; J-6644 does 40 on post-boot runs.
- J-6630 owns the queue backlog itself.
