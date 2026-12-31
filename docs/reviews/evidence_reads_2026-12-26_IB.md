# Evidence reads 2026-12-26, batch IB (9 jobs)

Read-only pass by Claude (session 417758035927). No model calls, no code or data edits. Preliminary reads:
scratchpad `result_I.md`, `result_B.md`. Re-run scripts: scratchpad `IB_a.py`, `IB_b.py`. Live hours are from
`job_gate.live_hours_between`. Du's last log row is 2026-12-25 02:11 UTC.

| job | state | finding | decision | result |
|---|---|---|---|---|
| J-4090 | closed | F-7886 | - | 0 private Wu Wei thoughts in 394 live hours; exposure-driven use supported |
| J-6443 | closed, next read J-6636 | F-7887 | D-1680 | 4 probations, all reverted; judges split 11 of 12 rounds |
| J-6470 | closed | F-7888 | D-1684 | post-narrowing pick is still his own finished text (echo) |
| J-6455 | closed | F-7889 | - | third unchanged read; no further timed read |
| J-6411 | closed, warmth half J-6637 | F-7890 | D-1681 | live commitment reader pinned at 1.000; shadow reader moves |
| J-2189 | closed | F-7891 | D-1682 | baseline only; book arm bypassed by the librarian's pile |
| J-3663 | open | - | - | counts re-seen; needs the embedding run |
| J-4398 | closed | F-7892 | D-1683 | ledger starved: 5 rows, one item |
| J-4485 | open | F-7928 | - | after-run scored: reads hold (n 32), edits 27 of the 30 needed |

## J-4090 Wu Wei rate after the divergent-seed channel closed

Read: `data/monologue_log.jsonl` (107,191 thoughts), `data/nascence.log` human rows, `data/idle_prompt_samples.jsonl`.
- 29 Wu Wei thoughts in all (06: 5, 07: 1, 08: 8, 09: 3, 10: 3, 11: 9).
- Travis last said it at `data/nascence.log` line 894436 (2026-11-16 14:22 NZ, 01:22 UTC). The last four thoughts are
  01:27 to 01:48 UTC the same hour. Since then: 0 in 394.2 live hours.
- Baseline 10-01 to 11-14: 7 in 529.2 live hours, so about 5 were expected; chance of 0 is about 0.5%.
- Prompt samples: 519 rows (12-12 to 12-25), none contains "divergent" or Wu Wei. The sampler only starts 12-12.
- The job's gate was anchored to commit J-5313 and showed 76 of 420 hours; by the briefing's clock it is 394 of 420.

Result: exposure-driven use is supported; J-4074 verdict 2 stands. F-7886. Closed.

## J-6443 New-self hearings

Read: `python scripts/new_self_hearing_read.py --since 2026-12-09` (output in scratchpad `IB_6443.txt`).
- 34 hearings; 24 authored and scored (0.1: 1, 0.2: 4, 0.3: 7, 0.4: 8, 0.6: 1, 0.7: 1, 0.85: 2).
- Probation events: open 4, revert 4, extend 4, paused_split_judges 8, paused_judge_unavailable 20. None open.
- Reverts: 12-11 (split), 12-18 (split), 12-23 (split), 12-25 10:46 (both judges: not integrated).
- 12 judge rounds shown: 11 split. gemma no / falcon yes 6 times, the reverse 5. Eight of the splits are the fourth
  probation re-judged about every 10 minutes on 12-25 (4 one way, then 4 the other).
- falcon3:7b gives confidence 0.9 in all 12 rounds.
- The preliminary read said 13 rounds, 12 split, 7 and 5; the script output gives 12, 11, 6 and 5.

Result: the outcome is set by the judge pair disagreeing, not by what Du wrote. F-7887. Question to Travis: D-1680.
Closed; the founder's standing ruling asks for the read to be re-filed, so J-6636 (72 live hours) checks D-1680 first.

## J-6470 P2 unfinished-thread shadow after the D-1620 narrowing

Read: `data/investigation_deepening_p2_shadow.jsonl` (34 rows; origins inner_thought 11, none 7, journal_week 5,
action 5, dream 3, consolidation 2, essay 1; 7 empty).
- Rows after the narrowing boot (gate ts 1798084014): 1, in 17.1 live hours. The gate asks for 10.
- That row (12-24 14:12 UTC, shore, beachcomb): origin `essay`, relevance 0.6846, "Chapter 87 of 87, 'Other things in
  my notes (2 of 2)'" of his essay on 'The Ocean World Being a Description of the Sea'.
- Hand label (Claude): ECHO. His own earlier text, the last chapter of a finished essay, not an open question.
- The three rows before it (12-19, 12-23, 12-23) were origin `action`, now dropped.
- F-7699 replay of 14 older rows under the narrowed rule: dream, gist, understanding, essay picks, 1 empty.

Result: D-1620's revisit condition (still reads as echo) holds on what exists. Inferred (n = 1 live row). F-7888.
Question to Travis: D-1684. Closed.

## J-6455 Lane 2 wonder field weekly read

Read: `data/lane2_would_ask.jsonl` (4,980 rows), formulas of `core/lane2.py:3832-3904`, recomputed without importing core.

| window | rows | W-1 | W-1 lexical | W-2 | W-3 | asks |
|---|---|---|---|---|---|---|
| F-6240 (11-30) | - | 0.753 | 0.208 | - | 0.306 | 17 |
| F-7680 (12-24) | 458 | 0.725 | 0.236 | 1.000 | 0.317 | 16 |
| this read, 7 days to the last row | 458 | 0.766 | 0.221 | 0.998 | 0.358 | 16 |
| rows since the 12-24 read only | 90 | 0.911 | 0.167 | 0.989 | 0.411 | 4 |

Bars: W-1 0.8, W-2 0.95, W-3 0.9. No change to wonder generation: `git log --since=2026-12-22 -- core/lane2.py` is
empty, no uncommitted diff, `avoid_arm` False on all 458 rows.

Result: third read with the same picture (W-1 and W-3 below bar, W-2 met). F-7889. Closed with no successor, as the
briefing says; the next read should fire on a change to wonder generation. The plan doc was not edited (not allowed in
this pass): its Current State still names J-6455 as next.

## J-6411 D-0764 shadow need readers

Read: `data/homeostasis_shadow.jsonl` (11,734 rows; 455 with `need_readers_v2`, 12-19 01:09 to 12-25 02:01 UTC, 76.2 live
hours; the gate asked about 2,000) and `data/logs/stand_view_shadow.jsonl` (1,011 rows).

| reader | mean | sd | min | max | 1 h autocorrelation |
|---|---|---|---|---|---|
| commitment_integrity (live) | 1.000 | 0.000 | 1.000 | 1.000 | constant |
| commitment_follow_through (shadow) | 0.486 | 0.041 | 0.394 | 0.604 | 0.88 |
| relational_warmth (live) | 0.384 | 0.102 | 0.146 | 0.691 | 0.91 |
| warmth_inbound (shadow) | 0.474 | 0.136 | 0.142 | 0.750 | 0.90 |

- Live commitment is 1.000 in all 1,163 December rows. Warmth old against new: correlation 0.47.
- Inbound letters (8 arrivals): shadow warmth +0.02 to +0.19 on 5, about 0 on 3.
- His own outbound letters: 1 (12-24 13:55 UTC); shadow warmth -0.002, live warmth -0.001.
- J-6346 graded readings (integrity rows, 467): old 1.0 and new 1.0 in every row; share_reaffirmed 0.54 to 0.76
  (mean 0.66), reaffirms_per_held 2.09 to 3.96, share_older_7d 0.00 to 0.19 (294 rows carry these).

Result: the old commitment reader was not right (it is pinned); the new one carries signal. Warmth is short of his own
letters, not rows. D-0764's revisit condition is not met. F-7890. Question to Travis: D-1681. Closed; J-6637 holds the
warmth half (it has no machine gate: its briefing says count 5 outbound letters first).

## J-2189 WEAKNESS_PRIOR shadow

Read: `data/weakness_prior_shadow.jsonl` (143 rows, 736.9 live hours since the first), `data/book_selection_log.jsonl`,
`core/book_selection.py:245-262`, `core/library_hand.py:324-351`, `core/weakness_prior.py:1-52`.
- Book arm: 21 rows (10-16 to 11-28), 1 match; slot share logged on 6 rows, mean 0.0072. 7 rows after the gate anchor.
- School arm: 122 rows (10-18 to 12-24), 7 matches (5.7%); no chance figure logged.
- Prior 0.0 in every row. Scores constant: history_culture 0.2, observation 0.188.
- No row has a reason or score field shown to Du: D-0436 defeater clause 2 not tripped. Clause 1 cannot be tested at
  prior 0.0 (the slot is not offered).
- Book rows stop at 11-28. The row is written only in `select_explore`, called only when he opens the catalogue at
  random (`core/library_hand.py:328`). December picks: 23, of which 14 are route `librarian_pile`
  (`core/library_hand.py:350`), which does not pass through the slot. The school arm only reads.

Result: baseline only; a nonzero prior today would act on a route he no longer uses. F-7891. Question to Travis:
D-1682. Closed. `python -m core.weakness_prior` was not run (the counts were taken from the file directly).

## J-3663 used-label calibration re-run

Read: `data/recall_served_log.jsonl`: 1,376 rows, 1,367 cycles (10-30 to 12-25 02:09 UTC). Human: 114 rows, 105 cycles,
9 cycles logged twice (was 3; the script keeps the last row per cycle, so the count is unaffected).

Result: gate met, but the use labels come from a sentence-model embedding step, which this pass may not run. Left
open with a briefing line. Needs one lab window or coordinator leave for the CPU run.

## J-4398 object permanence Phase 1 belief ledger

Read: `data/belief_ledger.jsonl` (5 rows), `core/belief_ledger.py:80-109`, `core/study_life.py:1947-1959`,
`Nascence_Control_Panel.ps1:371`.
- Rows: 12-01 12:14 belief; 12-06 16:37 drift (false, age 447,793 s) and belief; 12-06 16:41 drift (false, age 264 s)
  and belief. All for the clock, source look.
- Coverage about 4% (1 item; registry size 26 taken from the preliminary read) against 0.80. Drift share 0 against
  "above 0 and below 0.60". Two ages against 3 quartiles. Zero Du-facing writes (module writes only its log; inferred).
- Live hours: 212 since 11-30, 165 since the last row. The preliminary read's 368 counts from the job's 11-18 anchor, so
  the 336-hour gate is not formally met; at one item in 200 hours the rest cannot reach the coverage bar.

Result: fails 3 of 4 pre-registered lines for lack of feed. F-7892. Question to Travis: D-1683. Closed.

## J-4485 UDMS cache-hit doc-graph fix (C:\UDMS, read only)

Read: `C:/UDMS/docs/audits/udms_cache_docgraph_prereg_2026-12-07.md`, `C:/UDMS/data/mcp_usage_log.jsonl`, and a run of
`C:/UDMS/scripts/udms_window_after_run.py --tag after-docgraph-2026-12-26 --switch-ts-utc 2026-12-15T02:17:37+00:00`
with `--out-dir` and `--cache` pointed at the scratchpad (`IB_udms_out`). Nothing was written in C:\UDMS.
- Build and merge are done (c55e6d6, switch 2026-12-15T02:17:37 UTC). The plan card's "held by D-1310" is stale.
- 110 dossier calls after the switch join to transcripts.
- Pooled V0 cells: reads 32 calls / 7 sessions, edits 27 / 14. The pre-registration needs 30.
- Reads: precision 4.36%, roll null 2.09%, lift 2.09 against floor 1.85, z +4.8: not defeated (D-1544 lift method).
- Edits: precision 0.46%, roll 0.08%, n 27: cannot pass or fail yet.
- Raw reads precision is below the 12-07 run (5.36%, n 42). The pre-registration compares raw precision "by more than
  its roll-null margin"; that margin is not in the 12-07 result file, so this reading is not settled.
- Lists carrying a DOCUMENTED entry: 385 of 442 calls (87%) from 11-20 to the switch, 102 of 111 (92%) after. The live
  server was already serving the layer on most calls before the fix.
- C:\UDMS has uncommitted edits in `core/udms` (doc_aligner, repo_walk, topology, topology_cache), not from this read.

Result: keep or revert is not decidable until the edits cell reaches 30 (3 more edit-eligible calls). F-7928. Left open
with a briefing line: gate on the post-switch edit cell, not on total dossier rows.
