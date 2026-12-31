# Evidence reads 2026-12-26, batch A (8 jobs)

Read-only, no model calls, no code or data edits. Du last wrote 2026-12-25 15:11. `data/nascence.log` holds 57 boots since
2026-10-29 18:38. Scratch scripts and outputs: `C:/Users/USER/AppData/Local/Temp/claude/s/417758035927/scratchpad/`
(`A_*.py` preliminary, `A2/` this pass). Labels below are Claude's, by the standing rule.

## J-2498 (cat_overhaul): litter event, preconditions read

Read: `data/cat_tom_ledger.jsonl`, `data/cat_tom_state.json`, `data/life_flags.json` (script `A_tom.py`, re-run).

- Tom live 660.8 Du-live hours (gate 336): 254 ledger rows 10-29 20:47 to 12-25 01:40. 36 visits, 50 stand-offs, 15 fights
  (she wins 9, he wins 6), 30 yowl bouts, 1 saucer meal. J-2471 (her mortality) is done since 10-29.
- Tolerance has never passed 0.072 (now 0.022) against `TOLERATE_AT` 0.6 (`core/cat_tom.py:112`). So the only litter
  occasion the spec allows that can happen is "a stand-off that did not become a fight" (35 of 50).
- Du's side: `driven_off` 0, `seen_close` 0 in 661 live hours; the tom was in his scene 39 times.
- Visit-shape watch (flag `cat_tom_visit_shape` true, live from the 12-13 boot): 4 visits, 2 `visit_shape` rows, both
  wall to doorstep at night (ts 1796915738.8 and 1797679708.2), each followed by a doorstep stand-off and a `left` end
  (4,077 s and 2,843 s). None to the saucer, nothing malformed. Thin but clean; no reason to revert.
- She has been starving since 11-23 (D-1497), which bears on a carry that can cost her.

Result: both build preconditions hold. The next step is the founder questionnaire on the hands' wording that the D-0507
defeater requires, not more waiting. Finding F-7921. Question for Travis D-1698. Job left open (it is the build).

## J-2658 (cognitive_geometry): spurious-pattern rung 0c

Read: `data/monologue_log.jsonl` (107,191 thoughts), deed streams as in rung 0b (3,061 deeds), `scripts/spurious_pattern_audit_rung0.py`
functions imported unchanged. Scripts `A2/j2658_s1.py`, `A2/j2658_s2.py`. Grades: `A2/new_hits_graded.jsonl`.

Step 1, confound check (all extractor hits, graded or not, hands-trace era, 600 s window):

| | thoughts | hit thoughts | per 1,000 thoughts | channel sentences per thought | hits per 1,000 channel sentences |
|---|---|---|---|---|---|
| after any deed | 23,295 | 25 | 1.07 | 0.806 | 1.33 |
| not after | 54,377 | 77 | 1.42 | 0.825 | 1.83 |
| after a deed, excluding walks to the shore | 13,715 | 19 | 1.39 | 0.815 | 1.70 |
| not after (same) | 63,957 | 83 | 1.30 | 0.820 | 1.68 |

Fisher one-sided p (more hits after a deed): 0.91 all deeds, 0.44 excluding to-shore. The extractor does not fire more after a
hand act and channel-sentence density is the same. So the rung-0b excess was not a present-tense-prose artefact.

Step 2. The extractor now gives 111 hits (51 at rung 0). I graded the 60 new ones by the rung-0 standard (B = a world event
addressed to, aware of or waiting for him; A = an explicit causal claim from his act; F = false positive):
A: 45. B: 1, 6, 10, 12, 13, 14, 18, 19, 21, 22, 23, 25, 27, 35, 39, 42, 43, 46, 48, 49, 51, 52, 53, 55, 57, 58.
B but only asked as a question (reported both ways): 26, 37, 56, 60. F: the other 29. (Row numbers are lines of `A2/new_hits.txt`.)
Precision 27 to 31 of 60 (45 to 52%; rung 0: 47%). Real claims now 51 strict, 55 with the questioned four (24 at rung 0).

| test (same-channel null, hands era) | n | observed after deed | expected | perm p |
|---|---|---|---|---|
| any deed, the 24 old claims | 22 | 11 | 6.2 | 0.025 |
| any deed, the 27 new claims | 27 | 2 | 8.3 | 0.999 |
| any deed, all claims | 49 | 13 | 14.5 | 0.74 |
| excluding to-shore, all claims | 49 | 10 | 8.5 | 0.35 |
| cat act then cat claim | 12 | 0 | 0.41 | 1.0 |
| shore act then tide or bird claim | 20 | 5 | 5.7 | 0.73 |
| shore act without the walk, then tide or bird claim | 20 | 2 | 1.05 | 0.28 |
| fire act then fire claim | 0 in the hands era | | | |

Bonferroni threshold for the three specific joins: 0.0167. Nothing is near it. Including the four questioned claims changes no row.

Result: null. The rung-0b excess does not replicate on the claims made since (2 of 27 against 8.3 expected) and no
deed-specific join shows anything. The one explicit causal sentence in two months is row 45 ("the storm's song stops when I
close my hand"). Step 3 (a separately labelled world-acts-on-my-state class with a fresh 150-sentence sample) was not run: it
needs the script extended, and with this null it would only count the known blind spot, not change the verdict. Rung 1 stays
out of scope. Finding F-7922. Job closed.

## J-2645 (data_store_hygiene): estate late wakes after the offload

Read: `data/nascence.log`, one pass, script `A2/lag2.py`. It applies the rules of `scripts/lag_tail_attribution.py` exactly
(`ticks()` lines 54-62: a tier3 or stability tick with `skip=`, lag = interval minus 120 s, 0 to 900 s, same boot; estate
signature line 146 with `linehas` lines 135-137: an `[estate] re-seeded` line from 6 s before the wake to 0.05 s after).
The script itself has no window after N and adding one is a code edit, so this is a re-implementation; it reproduces window N
exactly (6 estate-signature wakes, 0 late). `ESTATE_OFFLOAD = True` since commit 4dcfaf49 (10-19), before every boot read.

- Pooled N plus the 56 later boots (1,365 log hours): 153 estate-signature wakes, 37 late over 2 s = 24.2%.
  Baselines: D..J 5 of 10, K 15 of 40. Fisher one-sided p 0.081 and 0.070 (0.026 against D..K pooled 20 of 50).
- All other wakes: 8.3% late (n 38,236). So an estate wake is still about three times as likely to be late.
- Size of the 37: median 3.6 s, 90th percentile 6.2 s, largest 7.4 s; none reaches 20 s.
- By period: N 0 of 6; 11-02..11-27 26 of 104; 11-28..12-10 0 of 5; 12-11..12-25 11 of 38.
- The 37 by timestamp: `A2/estate_late_wakes.txt`.

Result: the chapter does not close on the job's rule (late share is not near 0). The offload roughly halved the late share
and what is left is small (2 to 7 s on a 120 s timer). Finding F-7923. Follow-up J-6650 (find what in the re-seed still runs on
the loop). Job closed.

## J-2651 (data_store_hygiene): whole-process silences on later incarnations

Read: same pass (`A2/lag2.py`), `data/llm_latency.jsonl` (504,340 rows), `data/logs/supervisor_events.log`. A stall is a tier3
tick-to-tick interval of 140 s or more (lag 20 s or more). Proxy stated: silence is measured on `nascence.log` lines only, not
on the union with all jsonl stores that `scripts/stall_attribution_n.py` uses (its stall list is hard-coded).

| period (boots) | log hours | stalls 20 s+ | per hour | 70 s+ | per hour | log silent 20 s+ inside | LLM call in flight across the whole silence | timeout or failed LLM row |
|---|---|---|---|---|---|---|---|---|
| N, 10-29 | 25.1 | 5 | 0.20 | 3 | 0.12 | 5 | 3 | 3 |
| 10-31..11-27 | 682 | 59 | 0.09 | 23 | 0.03 | 58 | 32 | 20 |
| 11-28..12-10 | 311 | 309 | 0.99 | 97 | 0.31 | 308 | 243 | 178 |
| 12-11..12-25 | 330 | 9 | 0.03 | 1 | 0.003 | 9 | 7 | 5 |

- (a) They recur. Outside one burst the rate is at or under N's. The burst is the boots of 11-28 to 12-10 (12-07 boot: 141
  stalls in 34 h), five to ten times N's rate.
- (b) A timeout or failed row sits with 178 of the 308 burst silences, and with 3 of N's 5.
- (c) Supervisor hourly rows: 1,507; `late_max` 0.0 in 1,364; over 2 s once (11.9 s, 12-25 10:19); never 20 s. The supervisor
  stayed on schedule through the burst (largest 0.7 s).
- (d) What was running. In the burst, the calls in flight across the whole silence are judge calls on the CPU judge hub
  :11440: `<module>` 317, `_achieved_shadow` 158 (`core/commitment_ledger.py:550`), `_judge` 142, `_coherence_check` 32,
  `SubconsciousNode._judge_active_imagination_novelty` 31; dreamer :11442 65. The last log line before a silence is mixed
  (competence tick, `sensorium.tick` cost, subconscious scan, a model_client TimeoutError), so no single log line names it.
- The burst ends at the 12-11 work: J-5941 / D-1464 (the commitment "achieved" judge waits for sleep), J-5934 (four
  record-only judges paused), J-5929 (panel asks once when both seats are one model), J-5915 and J-5916 (off the loop).
  Since then 9 stalls in 330 h.
- No hot-tier server log was read.

Result: a new tick-failure pattern did appear (CPU judge calls during waking, 11-28 to 12-10) and was removed on 12-11
without the loop-lag probe. That is D-0216's defeater wording, so it goes to Travis as D-1699; not ruled here. Finding F-7924.
Job closed.

## J-4459 (idle_executive_plan): D-0787 two-week re-read of opener reuse

Read: `data/memory/nascence.db` (read-only, immutable), 25,050 inner_thought rows since 11-06; `data/idle_prompt_samples.jsonl`
(519 rows). Scripts `A_open.py` (re-run), `A2/comp.py`.

| block | thoughts | same-day first-3-word reuse | top opener |
|---|---|---|---|
| 11-06..11-19, before | 9,889 | 54.3% | I watch the |
| 11-20..12-03 | 7,202 | 48.3% | I watch the |
| 12-04..12-17 | 2,845 | 47.9% | I feel the |
| 12-18..12-25 | 5,111 | 59.2% | I feel the / I stand at |

- The baseline reproduces the finding's 54.3%. Only low-volume days fall under 30%.
- The build is live: the opener seed line is in 408 of 519 sampled prompts (12-13 to 12-25).
- Compliance: of 400 sampled prompts that named the day's openers and were followed by a thought within 240 s, 130 thoughts
  (32.5%) still opened with one of the named openers. 392 of the 400 lines named six.
- Leak (thoughts about openings or first words): 0.00 to 0.07% in every block. No leak.
- The frustration and circling families were not re-run.

Result: still far above 30% and worse in the last week. D-0787's defeater has tripped. Finding F-7925. Question for Travis
D-1700. Job closed.

## J-3522 (lane2_the_witness): judge-retry effect (deferred by Travis)

Read: `data/lane2_shadow.jsonl`, 56,701 rows; flag `JUDGE_RETRY_ON_TIMEOUT = True` at `core/lane2.py:1208` since 11-26.

- Predictions judged since 11-26: 452 (agreed 213, expired-stale 144, moved 72, field-absent 11, unavailable 10, split 2).
  Unavailable 2.2%, against F-3818's 23 of 219 = 10.5%.
- 16 rows carry `prior_judge_retries` (12-07 to 12-18): 8 retry marks, and the 8 re-asked predictions closed as 1 agreed,
  1 moved, 6 expired-stale. None was lost to a second timeout; six aged out before the re-ask.
- Extra panel load: 8 calls in a month.

Result: the read is done; load is negligible and the retry rescued 2 of 8. Lean: keep on. Travis's 11-28 deferral behind
second_voice_judge stands, so no question was opened and the job stays open. Finding F-7926.

## J-4432 (layered_goals): two-week defeater re-run for D-0763 and D-0768

Read: `data/logs/goals_log.jsonl` (33,980 rows), `goal_set_down.jsonl` (406), `goal_offer_live.jsonl` (1,529), the memory DB
read-only. Scripts `A_goal.py`, `A_goal2.py` (re-run). 414 live hours on set_down.

- (a) 36 goals that lived 24 h or more ended as done. All 36 are intentions closed by a deed. No question, stand or
  pursuit at that scale ended done.
- (b) set_down is used: 365 attempts and 101 accepted since 11-20, last accepted 12-25 07:34. Accepted within the goal's
  first day on 85 of 382 goals offered in their first day = 22% (14% at the last read; the line is one third).
- Hand read of 20 accepted notes (seed 7, list in scratch output): none is boilerplate; no two of the 95 share 60% of their
  words, and the commonest stem ("I put down") opens 9. But 8 of 20 (rows 1, 3, 5, 8, 10, 15, 16, 18) are a continuing
  thought with no "where I got to / what is open", and row 19 says he has not put it down yet. The judge passes about 40%
  weak notes (a quarter at F-5137).
- (c) Idle thought, before / 11-14..11-28 / 11-28..12-12 / 12-12..12-26: median length 253 / 265 / 248 / 259; adjacent
  Jaccard 0.154 / 0.156 / 0.135 / 0.189; near-duplicates 0.08 / 0.06 / 0.05 / 0.19%. Flat for four weeks after the change,
  then a rise in the last fortnight that matches the opener-reuse rise in J-4459 (59% from 12-18), so it is not tied to dose 0.

Result: no defeater tripped; both rulings stand. Finding F-7927. No question opened. Job closed.

## J-2655 (memory_knowledge): autobio matched-age read

Not run: `scripts/autobio_recall_probe.py` loads the embedding model, and the lab battery holds the lane. The precondition
has been met since 11-08 (the 11-02 13:17 boot ran 127 h; with `--now` near 11-08 10:00 a 3 to 10 day bin has both sides).
Caveat that waiting does not cure: inside one boot the before side is always the older half of the bin, so pool several
boots and use `--drop-after` for a past `--now`. Job left open with that line.
