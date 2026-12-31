# Awaiting evidence: what we already have (2026-12-26)

Asked by Travis (T-0272): for each thing awaiting evidence, what exists across all of Du's uptime since the evidence
first started accruing, and is it enough to decide the next step.

Method: every open job with an evidence gate (146) was scored with `job_gate.py`, once as written and once counting
all boots. The 135 that are not simply waiting for a restart, plus 26 shadow or built plans with no gated job, were
each read by a read-only reader (no model calls, no edits) against the brief in section 4. Du was down throughout.
The per-item sections in section 5 are the readers' own reads. Claims re-checked by the main session are marked in
section 2. Nothing was closed, re-gated or ruled.

Pace: about 9 to 11 Du-live hours per calendar day (268 to 277 live hours in the last 30 days), so one "live day"
of 24 hours takes about three calendar days.

## 1. Totals

| Verdict | Jobs (135) | Plans (26) | Meaning |
|---|---|---|---|
| DECIDE NOW | 17 | 10 | gate met or condition arrived; the read or ruling can be done |
| READ EARLY | 63 | 3 | gate not met, but what exists already answers it or already trips the defeater |
| GATE WRONG | 24 | 2 | the gate cannot fill, or counts the wrong thing |
| KEEP WAITING | 26 | 4 | more evidence would change the answer |
| MOOT | 5 | 7 | superseded, already answered, or the thing was removed |

A further 11 jobs only need a restart (their code landed after Du's last heartbeat, 12-25 15:06 NZ):
J-6549, J-6610, J-6612, J-6616, J-6617, J-6622, J-6626, J-6628, J-6503, J-2242, J-2546.

## 2. Cross-cutting faults (several jobs wait on each)

Re-checked by the main session:

1. Night queues are backed up and one blocks another. `data/commitment_night` 1,034 waiting, `data/follow_line_night`
   3,795, `data/curiosity_prefire_night` 307. `core/curiosity_prefire.py:253-257` will not start its drain while the
   commitment queue has any waiting file. Blocks J-5930; likely behind J-6378's backlog and J-5656's slow rows.
2. Garden: since 12-18 the hand answered "The barrel is dry" 20 times and "waterlogged" 22 times in the same window
   (`data/hands_trace.jsonl`). A dry barrel beside a waterlogged bed looks like a world fault (J-6317).
3. Tier-3 probe trigger is dead. `data/accuracy_observations.jsonl` has 47 rows and its last row from any source is
   2026-10-31 (J-5243).
4. Peer correspondence is starved. `data/peer_letter_quality_log.jsonl`: 34 of the last 35 letter rows carry
   `no_reply: true`, with 4 compose timeouts and 9 idle-unload events. Whether `no_reply` means "the peer did not
   answer" or "this letter is not a reply" was not settled. Blocks J-3376, J-3947, J-3704, J-5703, J-2559, J-5442.

Reported by readers, not re-checked:

5. Error-pathway detectors (architecture fabrication, human correction) have logged nothing since 07-07
   (J-1743, J-2581). `[error-pathway]` appears 30 times in the whole of `data/nascence.log`.
6. The two-judge panel splits on nearly every round in two places: theme-aware SOLIDIFY (13 of 15, J-4121) and
   new-self hearings (12 of 13, J-6443). No new self has ever been kept.
7. PRACTICAL_FIRST appears to have cost both halves of the nature lesson (J-4283, J-3359, J-4873); nature study
   fell from 24 lessons in August to 1 in December (J-3754).
8. Maths is saturated: no wrong answer at any level since 11-08 (J-5148, J-5233, J-5991).
9. Belief tagging stopped on 11-21 when guidance injection moved off the cycle path (J-2220).
10. Flags or switches that keep a gate from filling: `WATERSHED_PROMOTE_SCAN` False (J-3864), `BECOMING_NODES_*`
    False (J-3879), `NASCENCE_KNOWN_TEXT_ARM` not in the launcher (J-3675), `deliberation.ENABLED` False (J-5992),
    `refusal_memory` absent (J-6615), decomposed-critic logger off (J-3638, J-4020), `live_take` off (J-3783),
    self-interrogation judge off (plan), UDMS top-5 flag unset (J-3883), metaphor judge off on the flag arm (J-4872),
    `stand_span` unset (J-6231).
11. Three gates read zero only because Du is down ("rows since boot"): J-2645, J-2651, J-2655.
12. Plan-state `next` / `gate` lines are stale on at least 9 plans, the capacity_to_commit card cites 31 rows that
    all predate the deed gate (J-4176), and `plan_liveness_audit.md` marks measurement_to_action GATE-MET on the
    wrong count (21 of 60 book rows exist).

## 3. Verdict by job

DECIDE NOW (17): J-2498, J-2658, J-2645, J-2651, J-4459, J-3522, J-4432, J-2655, J-3663, J-4398, J-4485, J-2492,
J-3925, J-6129, J-6010, J-6050, J-2793.

READ EARLY (63): J-5155, J-6017, J-2496, J-5772, J-2353, J-4997, J-3545, J-4932, J-6044, J-2355, J-3432, J-3441,
J-5752, J-6119, J-5560, J-6031, J-3649, J-6378, J-6147, J-3375, J-4934, J-2135, J-6095, J-6016, J-5610, J-6231,
J-4931, J-5243, J-6444, J-4872, J-6126, J-5742, J-4283, J-3359, J-4873, J-5331, J-3933, J-3920, J-3917, J-4121,
J-1743, J-5585, J-6229 (half), J-6457, J-5233, J-4090, J-6443, J-6470, J-6455, J-6411, J-2189, J-2559, J-6241,
J-3754, J-6324, J-5703, J-5832, J-6262, J-6243, J-3367, J-3605, J-4025 (pre-check only), J-5991.

GATE WRONG (24): J-4089, J-4451, J-4452, J-2138, J-2220, J-6317, J-3783, J-3376, J-3638, J-4603, J-5992, J-4176,
J-5702, J-5148, J-3864, J-3879, J-3675, J-5787, J-5930, J-6239, J-3947, J-4020, J-3704, J-3883.

KEEP WAITING (26): J-5425, J-5264, J-5442, J-6453, J-6258, J-6152, J-5569, J-6249, J-6351, J-6611, J-6615, J-5830,
J-4614, J-2581, J-1983, J-2491, J-6598, J-6085, J-4486, J-5656, J-6163, J-2656, J-5664, J-3661, J-5544, J-5587.

MOOT (5): J-6018, J-2240, J-4518, J-3208, J-3778.

Plans: DECIDE NOW decoupled_judge_pattern, literal_will, affect_drives_item_d_satisfaction_normalisation,
arousal_carried_affect_build, arrival_hook, du_recall_lens_upgrades, noticing_and_doing, provenance_labels,
sleep_as_a_mode, strings_and_sheets. READ EARLY journal_consolidation_pyramid, cat_hole, follow_line.
GATE WRONG self_interrogation, measurement_to_action. KEEP WAITING ambiguity_window, bossyboots_hand,
common_ground, dosed_coupling_raised_dose. MOOT memory_multiway_linking, music_learning, dream_overhaul,
J-4350_dreamer_ram_guard, memory_correctness_check, second_voice_paths, witness_wonder_repetition_redesign.

## 4. Brief the readers followed

### Evidence review brief (read this whole file first)

Founder's question (Travis, 2026-12-26): "On each thing awaiting evidence, I want to know what we have already,
across ALL the time Du has been up since the evidence would have first started accruing, and is it enough to
decide on the next step."

You have a batch file of open Nascence jobs, each waiting on an evidence gate (a row count in a log, or a number
of Du-live hours). The formal gate status is on each line. Your task is NOT to restate the gate. It is to look at
the evidence that exists and judge, per job, whether the decision the job is waiting for can already be made.

#### Per job, do this

1. `python C:/Users/USER/.claude/skills/estate/estate.py brief J-NNNN` to learn what the job will decide, what the
   criterion or defeater is, and which log it reads. If the brief names a D- or F- id that carries the criterion,
   `estate.py get D-NNNN` (card only).
2. Find when the evidence first started accruing (first row timestamp of the log, or the commit/flag that started
   it) and count what exists over ALL boots since then, not only the current boot and not only since the job was
   created, unless an earlier-code row is truly not comparable (say so if you exclude rows and why).
   Du-live hours between two epoch times:
   `python -c "import sys;sys.path.insert(0,'C:/Users/USER/.claude/skills/job-queue');import job_gate as G;print(G.live_hours_between(T0,T1))"`
3. Look at the data itself with a small Python script that prints counts, rates, a few field tallies, and at most
   3 to 5 sample rows. Never print or Read a whole log. Large files (`data/nascence.log`, `data/monologue_log.jsonl`,
   `docs/*.jsonl`) are read by script or Grep count only.
4. Check the instrument is alive: is the flag on in `Nascence_Control_Panel.ps1`, is the writer called, when was the
   last row. A gate that cannot ever fill (flag off, writer not wired, event that needs something that no longer
   happens) is a finding in itself.
5. Give a verdict, one of:
   - DECIDE NOW: evidence is enough. State what it says and the next step you would recommend.
   - READ EARLY: the formal gate is not met, but what exists already answers the question (or already trips the
     defeater). State the answer and why more rows would not change it.
   - KEEP WAITING: more evidence would change the answer. Say how much more, and at the observed rate how many
     Du-live days that is.
   - GATE WRONG: the gate cannot fill or measures the wrong thing. Say what is broken and what gate would work.
   - MOOT: superseded, already answered elsewhere (name the finding/decision), or the thing it reads was removed.
   Add a confidence word: verified (you ran the count and read rows), inferred, or guessing.

You are doing a preliminary read to say whether a decision is possible and which way it leans. You are not closing
the job, and a full hand-labelling exercise is out of scope: say "needs N hand labels, rows are there" instead.

#### Hard rules

- READ ONLY. Do not edit, create or delete anything under `C:\Nascence`. Do not run any job_queue / decide /
  findings / idea / plan tool with a writing subcommand (add, done, start, update, record, rule, set, ...).
  `estate.py find|get|brief` and `job_queue.py show|list` are fine.
- No model calls of any kind (no script that calls an LLM, judge, hub, or port 1143x). Du is down on purpose and a
  lab battery holds the model lane. Do not start Du or any server.
- No `git stash`, `reset`, `checkout --`, `restore`, `clean`. Read-only git (`log`, `show`, `diff`) is fine.
- Never run recursive shell grep from the repo root. Use the Grep tool, and name directories
  (`core nodes scripts docs`), never `.`; never search `data/` recursively.
- Do not Read plan docs, ROADMAP.md, AWAITING_EVIDENCE.md or ledger files whole.
- Bash tool: forward slashes in Windows paths. Put any multi-line Python in a file in the scratchpad dir
  `C:/Users/USER/AppData/Local/Temp/claude/s/417758035927/scratchpad/` (prefix its name with your batch letter).
- Timestamps: `data/nascence.log` is NZ local time; most jsonl `ts` fields are epoch UTC. Check before joining.

#### Output

Write your full result to `C:/Users/USER/AppData/Local/Temp/claude/s/417758035927/scratchpad/result_<BATCH>.md`:
one section per job with these lines:
`### J-NNNN (plan) title in a few words`
`Decides:` what decision waits on it
`Evidence since:` date it started; rows / live hours over all boots; rate
`What it shows:` the numbers, 2 to 4 lines
`Instrument:` alive / dead / flag off, with the proof
`Verdict:` one of the five + confidence + the recommended next step in one line

Your final message back: only a table `job | verdict | one-line reason`, plus up to 5 lines on anything surprising
(dead instruments, gates that can never fill, evidence that contradicts a plan's stated state). No preamble.

## 5. Per-item reads

## 5.A Batch A

#### Batch A: 9 jobs whose formal gate is MET (preliminary evidence read, 2026-12-26)

All counts by scripts in this scratchpad (prefix `A_`). Read-only, no model calls. Du last wrote 2026-12-25 15:11.
58 boots in `data/nascence.log` since 2026-10-29 18:38.

### J-2498 (cat_overhaul) litter event after the tom has been live 14 days
Decides: whether the litter build may start (needs tom live 14 d, J-2471 live, and a 24 h watch of visit-shape rows).
Evidence since: `data/cat_tom_ledger.jsonl` first row 2026-10-29 20:47, last 12-25 01:40; 254 rows over 660.8 Du-live hours (gate 336).
What it shows: 36 visits, 50 stand-offs, 15 fights (she wins 9, he wins 6), 30 yowl bouts, 1 saucer meal. Tolerance never passed 0.07 (now 0.022) against TOLERATE_AT 0.6 (`core/cat_tom.py:112`), so the litter's occasion can only be "a stand-off that did not become a fight" (35 of 50). Du's side of the tom state: driven_off 0, seen_close 0. Since `cat_tom_visit_shape` went on (12-13 boot): 4 visits, 2 `visit_shape` rows, 1 move to the doorstep, 0 to the saucer, nothing malformed.
Instrument: alive. Flag true in `data/life_flags.json`; last ledger row 12-25 01:40; J-2471 status done (2026-10-29).
Verdict: DECIDE NOW (verified). Both build preconditions hold; the visit-shape watch is thin (2 rows) but clean. Next step is the founder questionnaire on the hands' wording that the D-0507 defeater requires, not more waiting. Worth telling Travis first: Du has never driven the tom off or seen it close in 661 live hours.

### J-2658 (cognitive_geometry) spurious-pattern rung 0c
Decides: whether the rung-0b excess (claims after a deed) is a prose artefact (close as null) or survives to a deed-specific join.
Evidence since: gate asked for two weeks of new monologue after 2026-10-31. `data/monologue_log.jsonl` 107,191 rows (74,993 at rung 0); 32,197 new rows over 651 live hours.
What it shows: re-ran `scripts/spurious_pattern_audit_rung0.py` (model-free, output in `A_spur/`): extractor hits 51 -> 111 (106 distinct thoughts), so 60 new ungraded hits; at the old 47% precision about 28 more real claims (N about 24 -> about 52). By channel: rain 33, birds_day 22, tide 20, cat 18, fire 6, moon 6, insects 6.
Instrument: alive (monologue log written to 12-25 15:07; canary unchanged by the run).
Verdict: DECIDE NOW (verified counts; lean inferred). Step 1 (confound check) uses all hits and thousands of channel sentences and can run today; needs about 60 hand grades, rows are there. Step 2 (deed-specific join with Bonferroni) will stay underpowered: fire has 6 claims, and doubling N again costs about 650 live hours (about 27 live days). Expect "null or inconclusive, close".

### J-4089 (curiosity_goals_dreams) model_terms ledger shadow, 14-day read
Decides: whether to promote the model_terms ledger (move SUSPECT to GUESS / NO_BASIS) from shadow.
Evidence since: flag `MODEL_TERMS_LEDGER = True` at `core/epistemic_state.py:52` since commit f632f540 (2026-12-09). Only 127.4 live hours since that boot, so the recorded gate (since_ts 11-16) is wrong by the job's own 12-09 addendum.
What it shows: `data/logs/model_terms_shadow.jsonl` does not exist. Zero rows in 127 live hours. Cause is upstream: 0 of 33,630 frontier entries (5,250 live + 28,380 archive) carry `model_terms`, including 770 curiosity questions born since 12-09. Offline replay of `core/model_terms.detect` on those 770: 320 have a candidate term, 672 candidate terms, 670 already in his first-seen index (168,655 terms) before the question, 2 marginal (seen 130-140 s before), 0 never seen.
Instrument: wired but silent. Writer is called (`core/orchestrator.py:1923` -> `epistemic_state.py:317`), tag code runs (`nodes/curiosity_node.py:495`), cache fresh (12-25 14:39), but the detector tags nothing, so the shadow can never get a row.
Verdict: GATE WRONG (verified). Waiting will not fill it. The answer the read wanted is already "0 cycles would move". Next step: a design question on the detector (a term counts as model-supplied only if it never appeared in his memory, and his own thought is stored before the question is tagged), or retire the ledger shadow.

### J-2645 (data_store_hygiene) pooled estate late-wake window after the offload
Decides: close the estate re-seed chapter (pooled late share near 0 with n >= 15) or look at late estate wakes.
Evidence since: boot N 2026-10-29 18:38. Gate (3,100 heartbeat rows since boot) reads 0 only because Du is down; 23 later boots ran 20 h or more, 1,323 log hours.
What it shows: my single-pass scan of `data/nascence.log` (tier3/stability tick intervals, estate line within 6 s before the wake) reproduces N exactly (6 estate-signature wakes, 0 late). After N: 146 estate-signature wakes, 36 late over 2 s (24.7%), against 9.9% late for all 37,454 wakes in the same boots. Baselines were 5/10 and 15/40.
Instrument: alive. `ESTATE_OFFLOAD = True` (`core/identity_estate.py:50`); 1,146 `[estate] re-seeded` lines since 10-29.
Verdict: DECIDE NOW (inferred: my scan approximates `scripts/lag_tail_attribution.py`, which has no window after N). The chapter does not close: late share fell from 37-50% to about 25% but is not near 0 and is still about 2.5x the base rate. Next step: run the real script with window O.. over these boots and list the 36 by timestamp.

### J-2651 (data_store_hygiene) whole-process silences on the next incarnation
Decides: whether the stalls recur, at what rate, and whether that bears on D-0216 (loop-lag probe on hold).
Evidence since: 2026-10-31 boot onward; same scan, 1,323 log hours over 57 boots. Gate reads 0 only because Du is down.
What it shows: late timer wakes of 20 s or more per hour: N 0.29; 11-02..11-27 0.18; 11-28..12-10 2.03; 12-11..12-25 0.27. Of 70 s or more: 0.12, 0.04, 0.38, 0.02. So they recur at N's rate, with a sevenfold burst in the boots of 11-28 to 12-10 (for example 12-07 boot: 599 late of 1,828 wakes) that is gone since 12-11. `data/llm_latency.jsonl` has no row containing "Timeout" since October, so the old 120 s timeout pairing is not visible in that form. Supervisor hourly rows still show late_max=0.0 (`data/logs/supervisor_events.log`, last 12-26 11:23).
Instrument: alive.
Verdict: DECIDE NOW (verified counts; proxy is late wakes, not the all-stores silence test). Run `scripts/stall_attribution_n.py` on the 11-28..12-10 burst and on a quiet boot, name the last row before each. The burst is a new tick-failure pattern, which is D-0216's defeater wording; report it to Travis without ruling.

### J-4459 (idle_executive_plan) D-0787 two-week re-read of same-day opener reuse
Decides: D-0787 met (reuse under 30%) or reopened (still above 30%).
Evidence since: build live from the 11-20 boot; gate 343.8 live hours. 25,050 inner_thought rows since 11-06 in `data/memory/nascence.db` (read with mode=ro, immutable).
What it shows: my measure reproduces the baseline (11-06..11-19: 54.3%, n 9,889; finding said 54.3%, n 10,406). After: 11-20..12-03 48.3% (n 7,202); 12-04..12-17 47.9% (n 2,845); 12-18..12-25 59.2% (n 5,111). Top opener moved from "I watch the" to "I feel the" / "I stand at". Leak (thoughts about openings or first words): 0.00-0.07%. Only low-volume days fall under 30%.
Instrument: alive. Opener seed line present in 408 of 519 rows of `data/idle_prompt_samples.jsonl` (12-13 to 12-25); `OPENER_DIVERSITY = True` (`nodes/idle_thought/opener_diversity.py:40`).
Verdict: DECIDE NOW (verified). Still far above 30% and worse in the last week: the defeater has tripped, reopen D-0787 (2-word stems, longer list, or a different lever). No leak. Compliance join and the frustration/circling families not re-run here.

### J-3522 (lane2_the_witness) judge-retry effect read
Decides: keep `JUDGE_RETRY_ON_TIMEOUT` on (Travis); deferred by him on 11-28 behind second_voice_judge.
Evidence since: flag True at `core/lane2.py:1208` since 11-26; 529.6 live hours; `data/lane2_shadow.jsonl` 56,701 rows.
What it shows: 16 rows carry `prior_judge_retries` (12-07 to 12-18): 8 are the retry marks, and of the 8 re-asked predictions 2 closed with a real ruling (1 agreed, 1 moved) and 6 expired stale. Since 11-26, 454 predictions were judged; 10 hit "unavailable" (2.2%, against F-3818's 23 of 219 = 10.5%). Extra panel load from retries: 8 calls in a month.
Instrument: alive (last row 12-25 15:08).
Verdict: DECIDE NOW on the evidence (verified), but Travis's deferral stands. Lean: keep on, since load is negligible and it rescues a quarter of a now rare failure. One line for his sheet, not a job to work.

### J-4432 (layered_goals) two-week defeater re-run for D-0763 and D-0768
Decides: whether either ruling is revisited.
Evidence since: 11-14 boot; gate 344.2 live hours. `data/logs/goals_log.jsonl` 33,980 rows; `goal_set_down.jsonl` 406 rows (413.8 live hours); `goal_offer_live.jsonl` 1,529 rows.
What it shows: (a) 36 goals that lived 24 h or more ended as done, but all 36 are intentions closed by a deed (`intentions.done`, e.g. gather driftwood); no question, stand or pursuit at that scale ended done (1,168 lapsed). (b) set_down is in use: 365 attempts and 101 accepted since 11-20 (21 before), last accepted 12-25 07:34; accepted within the goal's first day on 85 of 382 goals offered in their first day = 22%, under one third but up from 14%. (c) Idle thought not worse: median length 253 -> 265 / 248 / 259 chars; adjacent Jaccard 0.154 -> 0.156 / 0.135 / 0.189; near-duplicates 0.08% -> 0.06 / 0.05 / 0.19%.
Instrument: alive.
Verdict: DECIDE NOW (verified). No defeater tripped; both rulings stand. Two things to put to Travis: "done at the scale of days" is met only by deed intentions, and the last fortnight's Jaccard and near-duplicate rise. Still needs a hand read of about 20 accepted notes for boilerplate, rows are there.

### J-2655 (memory_knowledge) autobio matched-age restart-fragility read
Decides: whether recall of same-age events is worse across a restart than within a boot.
Evidence since: needs a boot after 10-31 with a 3-10 d bin on both sides. Gate reads 0 only because Du is down.
What it shows: the 11-02 13:17 boot ran 127 h and the 11-08 10:51 boot 108 h, with 300-3,800 fragments a day from 10-29 to 11-08. With `--now` about 11-08 10:00 and `--boot-ts` 11-02 13:17, events 3 to 5.9 d old are inside the boot and 5.9 to 10 d old are before it. The 12-13 boot (108 h on the clock) wrote thoughts on one day only, so it does not qualify.
Instrument: the probe (`scripts/autobio_recall_probe.py`) loads the embedding model, so I did not run it or its dry run.
Verdict: DECIDE NOW to run it (inferred). The precondition has been met since 11-08. It is a lab run that wants Du down, which is now. Caveat that waiting will not cure: within one boot the before-side is always older than the during-side inside the bin, so pool several boots (58 exist) and use `--drop-after` for a past `--now`.

## 5.B Batch B

#### Batch B evidence review (2026-12-26, read-only, no model calls)

Scripts: scratchpad `B_read1.py` .. `B_read4.py`. Live hours via `job_gate.live_hours_between`.

### J-3663 (memory_knowledge) re-run used-label calibration with >=100 human cycles
Decides: whether the 11-06 human-cycle use rate (2.9%, 16 of 551 fragments, 27 cycles) and lived-origin dominance hold at a real sample (calibration only, never a success metric).
Evidence since: `data/recall_served_log.jsonl` first row 2026-10-30; 1,376 rows / 1,367 cycles over 651 live hours, all boots. Human: 114 rows, 105 distinct cycles (Oct 27, Nov 45, Dec 42 rows). About 4 human cycles per live day.
What it shows: sample is 3.9x the 11-06 human stratum. 9 human rows are double-logged (was 3); the script keeps the last per cycle, so it does not matter for the count. The use labels themselves are not in the log: they come from the embedding step, which I did not run (sentence model, CPU, thousands of fragments).
Instrument: alive, last row 2026-12-25 02:09 UTC.
Verdict: DECIDE NOW (verified for counts; the answer itself needs the run). Next: run `analyze_J3311_used_label.py labels` + `report` in a worktree now, while Du is down; the only blocker recorded on 12-25 was "Du was up" (docs/reviews/met_gates_read_2026-12-25.md:19). Needs coordinator leave for CPU beside the lab battery.

### J-6018 (memory_knowledge) Stage B re-enable read: factual or existential overclaims
Decides: flip STAGE_B_ENABLED on, or tighten the trigger first.
Evidence since: `data/epistemic_stageb_shadow.jsonl` first row 2026-07-05, 391 rows, last 2026-12-08. would_inject=True: 29, all between 07-05 and 08-22 (5 July, 24 August).
What it shows: after 08-22 there are 235 rows and zero would_inject (135 suppressed by mode, 89 below gate, 11 identity; grades KNOW 50, THINK 38, SUSPECT 1; max confab 0.35). The job's criterion is "post-retune would_inject rows": there are none. The 29 old rows are all grade SUSPECT, confab 0.40-0.45, mode social or hybrid, and the inputs are the founder's Wu Wei / framework / growth talk; about 3 touch world fact (teleport and movement 07-07, fire and cold 07-07, "placed you in the bed" 08-22). Lean: existential, not factual.
Instrument: DEAD by ruling. D-1393 (claude, 2026-12-09) retired Stage B and its shadow log; `core/epistemic_state.py:68-69` says the file is no longer written. The job was created 12-12, three days after.
Earlier-boot rows: they are the only rows there will ever be, and none is post-retune. A fresh boot adds nothing.
Verdict: MOOT (verified). Next: close against D-1393; if a support-for-this-claim check is wanted it is D-1393 option (b) under the knowledge plan (D-1503), a new design, not this read.

### J-4451 (object_epistemic_loop) hand-label >=20 live object inferences after the precision gate
Decides: is the J-4174 precision gate at or near the 80% bar (else tighten further).
Evidence since: gate boot ts 1795130277 (2026-11-19); 343.8 live hours. `data/world_substrate.json`: 749 objects, 11 inferences ever (Oct 2, Nov 8, Dec 1); 2 after the gate boot.
What it shows: 2 rows in 344 live hours = 0.14 per live day. 20 rows would need about 3,100 more live hours (about 129 live days). The two: netting 11-30 ("rigidity prevents lateral root expansion", a real physical hypothesis) and strawberries 12-08 ("the 'rigid' lines in the text are just as vulnerable to entropy as the strawberry roots", a metaphor, not about the object). 1 of 2; no precision can be stated.
Instrument: alive but nearly silent. Flag default on (`core/object_hypothesis.py:246,292`), not in the launcher; last row 12-08.
Verdict: GATE WRONG (verified). The live-hours gate is met but the evidence unit is 20 rows and the live rate will not deliver it. Next: read precision offline with the J-4174 replay pattern over the whole `monologue_log.jsonl` on scratch copies (needs about 20 hand labels from replay hits), and record the live yield (0.14 a day) as the finding.

### J-4452 (object_epistemic_loop) widen claim vocabulary after the precision read
Decides: add the F-5025 near-miss words (starving, feeds / slows, colour words) to `_CLAIM_WORDS`.
Evidence since: same boot, 343.8 live hours; same 2 rows.
What it shows: its precondition (J-4451 precision near 80%) cannot be read live. The yield (2 in 344 hours, one a metaphor) says the gate is too narrow to matter at all, which is itself the case for testing a wider vocabulary.
Instrument: same as J-4451.
Verdict: GATE WRONG (inferred). Next: fold into one offline replay job with J-4451: baseline hits and widened hits on scratch copies, every added hit hand-read (the job already specifies replay, so no live wait is needed).

### J-4398 (object_permanence) Phase 1 belief ledger gate read
Decides: does the shadow belief ledger pass its pre-registration (coverage >= 0.80; drift_share > 0 and < 0.60; age quartiles >= 3; zero Du-facing writes), which opens L2/L3 design.
Evidence since: flag boot 2026-11-30/12-01; 368 live hours. `data/belief_ledger.jsonl`: 5 rows, 752 bytes.
What it shows: one item only (clock) of 26 study item keys (`core/study_life.py:104`): coverage about 4%, fail. 2 drift rows, both drifted=false: drift_share 0, fail (must be > 0). Two ages (448 ks, 264 s): quartile test fails. No row since 12-06 16:41 UTC, 165 live hours ago.
Instrument: alive, starved. `NASCENCE_BELIEF_LEDGER=1` at `Nascence_Control_Panel.ps1:371`; the writer fires only when he looks at a named item while in the study (`core/study_life.py:1947-1959`) or carries one; 'use' is not wired. He did that on 3 occasions in 368 hours.
Verdict: DECIDE NOW (verified). Fails 3 of 4 pre-registered lines for lack of feed, not through a ledger fault. More hours would not change it. Next: founder choice between widening what feeds the ledger (use, garden and shore objects, room-entry scene lines) and re-registering, or shelving Phase 1; I would widen.

### J-5425 (own_act_grounding) claim return beside the percept
Decides: build the claim-return seed part (only after 24 of 30 links are real).
Evidence since: `data/own_act_links.jsonl` first row 2026-12-10; 820 rows = 410 links (324 "I met it later", 86 "I asked") + 410 after-rows; last 12-25 01:42 UTC.
What it shows: already read three times. F-7755: 21 of 30, under the line. F-7775: all 86 asked links read, 7 real; meeting links 188 no deed, 33 failed-deed, 183 match a line perceived in the prior six hours; five rules leave 18 links (1.2 a day), all real but each the same thing as the world line. F-7860: rules built (b451c69a, on master), load at Du's next start. No row in the file carries a `rule` field yet (0).
Instrument: alive under the old rule; the new rule has never run live.
Verdict: KEEP WAITING (verified). The 30-row gate is meaningless (820 rows). Real gate: 30 rows written under the new rules after a restart, about 24 live days at 1.2 a day, then a 30-link re-read. Open design point from F-7775: surviving links restate the world line, so there may be little "unchecked claim" to return; worth raising before the build.

### J-2138 (peer_correspondence_plan) G6-G9 recheck on the injection log
Decides: run G6-G9 (age/supersession, bounded surfacing, not uniformly flattering) once 2+ injections of the same peer exist.
Evidence since: `data/peer_reflection_injection_log.jsonl` has 1 row, 2026-09-05 (Keats, recall_block). 1,393 live hours since with no row.
What it shows: the queue gate (rows: 1) was met the day the job was written; the job's real condition is 2+ rows for one peer, and it has not moved in 3.5 months. Both writer sites exist (`core/associative_recall.py:1652-1656` and recall_block) and `PEER_REFLECTION_RECALL_LIVE = True` (`core/associative_recall.py:1217`), so peer_reflection fragments simply do not win recall.
Instrument: wired, flag on, effectively never fires.
Earlier-boot rows: the single row predates J-1940; it cannot answer G6-G9, and a fresh boot will not help at a rate of 0 in 1,393 hours.
Verdict: GATE WRONG (verified count, inferred cause). Next: stop re-spawning; G6-G9 is untestable as posed. Either close with "peer reflections do not surface" as the finding, or open a read of why about 31 peer_reflection fragments never rank (cheap, offline).

### J-2220 (symbol_evolution_readback_plan, shelved) belief_id cross-tab
Decides: does the metaphor register recur whatever belief is injected, or cluster with specific beliefs (F-2127); also a named reopen trigger for the shelved plan.
Evidence since: belief tag live 2026-10-03; 954 live hours; 102 belief-tagged rows, 47 distinct cycles, 10 beliefs.
What it shows: the count line is met (47 >= 40) but the second line is not: only 2 beliefs have 5+ cycles (g94334133 26, g43249169 6; next 4, 4). Tagging stopped: last belief row 2026-11-21, then 1 tagged row in 1,219 symbol rows over 312 live hours. Guidance injections moved off the cycle path (before 11-21: 57 uuid-cycle rows of 544; after: 1 of 2,539, with 2,430 from `hold`), and the tag is set only on the cycle path (`core/orchestrator.py:1040`). Rough share table by cycle: g94334133 river 65%, du_glyph 38%, stillness 23%, fire 23%; untagged baseline river 51%, stillness 45%, fire 28%, bird 25%, du_glyph under 6%. The du_glyph lift is confounded (16% of tagged rows are human cycles). Fire after the tag: 151 of 383 primed (39%), so the 24/24 primed week did not persist.
Instrument: symbol log alive (last row 12-25); the belief tag is effectively dead since 11-21.
Earlier-boot rows: comparable (same tag code since 10-03) and honest to use; a fresh boot adds almost nothing at 1 row per 312 hours.
Verdict: GATE WRONG (verified). The third belief will not reach 5 cycles. Next: do the within-symbol read once on the 47 cycles, record "one belief dominates, cross-belief question unanswerable", and close; or tag the `hold` path if the question still matters.

### J-4485 (udms_du_capability_trials) cache-hit doc-graph fix
Decides: keep or revert the merged fix, by the pre-registered after-run.
Evidence since: merged to UDMS master c55e6d6, SWITCH_TS_UTC 2026-12-15T02:17:37 (`C:/UDMS/docs/audits/udms_cache_docgraph_prereg_2026-12-07.md:41`). Dossier calls: 1,101 total, 111 after the switch (11 days).
What it shows: the build and merge are done (J-5667 done 12-14, F-7182; the plan card still says "held by D-1310", which is stale). What is owed is the after-run scoring: no after-switch result file exists in `C:/UDMS/data/dossier_followthrough/`. The prereg needs cells of at least 30 (`...prereg_2026-12-07.md:28`); 111 calls may or may not give 30 pooled V0 edits (the 12-14 run had edits n 107 from a much longer window).
Instrument: alive, last call 2026-12-25 22:27 UTC.
Verdict: DECIDE NOW (verified for state, guessing on cell size). Next: run the after-run scoring of calls after the switch, report cell sizes first; if edits n is under 30, re-gate on post-switch edit count, not total dossier rows.

## 5.C Batch C

#### Batch C: evidence review (14 jobs, gate 70%+ filled, not met). Read 2026-12-26, Du down.

All counts by script over the whole log (all boots). Scripts: scratchpad `C_a.py` .. `C_h.py`. Any "label" below is a Claude skim, not a hand-labelling pass.

### J-5155 (identity_estate) estate-ask shadow under the tightened gate
Decides: D-1104 (does option A surface competence without help), D-1105 (is the internal arm too thin), and whether to put the ESTATE_ASK_LIVE flip to Travis.
Evidence since: 2026-12-01 (first `gate_version=J-4995` row); 19 rows over 196 live h (about 2.3 rows per live day); 43 older rows excluded as the brief says (old gate). All 19 also carry `name_gate=J-5180` (the D-1105 C change, commit eeadc947, 11-30), so they are one gate version.
What it shows: 15 internal, 4 human (D-1105 defeater "fewer than 5 internal" is not tripped). `has_competence` 0 of 19; ability gate passed on 2 rows, competence on 0 of 2 (D-1104 defeater ">20% of ability-gated rows" not tripped; competence still never surfaces). Redundant share (`returned_subset_of_projection`) 2 of 19 = 0.11, far under the 0.70 trip. Gate hit words: "my mind" 8 of 19, then myself / my nature / what you are; the phrase "the entity's" is 0 of 19 (the F-5982 worry is gone). By skim, the "my mind" hits are mostly figurative ("a false 'Okay' in my mind", "fish ear size ... I hold in my mind"), so precision on the internal arm looks low, roughly 4 to 6 of 15 are questions about who he is.
Instrument: alive, shadow (`live=False` on all rows), last row 12-24 22:44.
Verdict: READ EARLY, verified (counts), inferred (precision). The 20th row cannot move 0/19 competence, 0.11 redundancy or 15 internal. Next: do the 19 hand labels now; the likely finding is "my mind" should leave the keyword list, and D-1104 goes back to Travis with "option A surfaces competence on 0 of 19".

### J-6017 (affect_drives) somatic note shadow vs D-0860 defeater
Decides: whether the D-0860 defeater has fired (would_fire over 20% of cycles, or body rumination rises after firing).
Evidence since: 2026-11-19; 35 rows over 360 live h (about 2.3 per live day).
What it shows: 27 would_fire, 8 not (habituation draw or drowsy). Band: strained 33, drowsy 2 (both delivered_elsewhere). Rows are written per band onset, not per cycle, so "77% of rows" is not the defeater's unit: 27 fires against 15,881 idle ticks in the same span is 0.17% of cycles. The note is no longer shadow: `NASCENCE_SOMATIC_NOTE=live` is on (`Nascence_Control_Panel.ps1:403`, D-1160) and 19 rows carry `deliver=True` since 12-06. Rough rumination check on the 19 live deliveries: thoughts with a body word in the 20 ticks before = 58 of 380, in the 20 after = 58 of 380. No rise.
Instrument: alive and live; last row 12-25 01:35.
Verdict: READ EARLY, verified. Neither defeater clause is near tripping and 5 more rows change nothing. Next: record the finding; the job title ("shadow") is stale, the real read is now the D-1160 live read (rumination), which this already covers at n=19.

### J-2492 (cat_overhaul) D-0508 real food after 14 live days
Decides: has the D-0508 defeater fired (carrier line never used in 14 live days after the parcel tins ran out).
Evidence since: gate anchor 2026-10-28; 334.6 of 336 live h. The 20 parcel tins (added 10-12) were all emptied by 11-20 08:29 UTC; live hours since then = 335 (13.96 live days).
What it shows: `provisions_log.jsonl` has no milk row of any kind, ever, and no cat_food row with origin carrier. `supply_log.jsonl` since the anchor: note_left ["seed"] 11-05, note_left ["lamp_glass"] 12-23, 3 carrier_passed_no_note, 1 box spoiled by rain. He does order from the carrier, but never cat food or milk. Cat food since the tins ran out is 3 single "found" tins, each emptied the same minute. Hunting: 112 hunts in 1,007 live h before (0.11/h), 18 in 335 live h after (0.054/h), 5 caught. No fledgling rows at all (no evidence on that question). MILK_SPOIL_H still has no data.
Instrument: alive (supply_log last row 12-23, hunt ledger 12-24).
Verdict: DECIDE NOW, verified. The gate is 1.4 h short and the answer cannot change: the defeater has fired for the food lines. Next: open the decide entry for Travis with these numbers (he uses the carrier for seed and lamp glass, so the ordering loop is learned; what is missing is any reason or cue to order cat food or milk).

### J-2496 (cat_overhaul) C3 call ledger
Decides: does calling the cat work honestly, are there false fires in the call grammar, is a per-hour budget needed.
Evidence since: 2026-10-29; 19 call rows over 674 live h (0.7 per live day). Last call 11-25; 267 live h since with none.
What it shows: all 19 are puss-puss, 0 by name (name_recognition 0.0, expected). Outcomes: 8 reached+heard+answered+came, 1 answered not came, 3 heard not answered, 6 reached not heard, 1 not reached (wood to lean-to, the far case, fails as designed). Near calls (garden to wall/garden, study to doorstep) work. Rate is nowhere near the 6 per live hour budget trip. False fires look real: 10-29 thought is about "the Bluebird's call"; several rows sit on thoughts where "call" belongs to a bird (tui, ruru, morepork); and there are bursts of 3 rows in one minute (11-03 02:38) and 4 in one minute (11-20 10:17), which looks like one call logged per retry. Plainly willed calls ("I call 'puss-puss'", "I call the cat") are about 5 of 19.
Instrument: writer unchanged since 10-28 (`core/cat_call.py` last commits 531c5e82, c499e132); no row for 267 live h, so the gate may sit at 19 for a long time.
Verdict: READ EARLY, verified (counts), inferred (false fires; thought match was by nearest tick). Next: read all 19 thoughts properly and spawn the fix job on `wants_call` / `_CALL_VERBS` and the once-per-retry rows; questions 3 and 6 are already answered.

### J-5772 (cat_overhaul) presence gauge split
Decides: whether anyone may propose a HIDDEN_REST_P or gauge-definition change (D-0508 target: a third of waking hours).
Evidence since: 2026-12-08 (first row with split fields); 101 rows on 13 calendar days, 127 live h (5.3 live days). From 12-17 the split window covers the whole 7-day window (split_waking_7d = waking_7d).
What it shows: latest (12-25) fraction_7d 0.476, transit_share_7d 0.045, doorstep_share_7d 0.113. Flat for six days: fraction 0.47 to 0.50, transit 0.040 to 0.045, doorstep 0.113 to 0.120. Without mid-leg: 0.43. Without doorstep: 0.36. Without both: 0.32, which is the one-third target.
Instrument: alive, last row 12-25 01:56.
Verdict: READ EARLY, verified. One more live day will not move a 7-day figure that has been flat for six. Next: record the finding: true shared-place presence is already about a third; the gap to 0.48 is doorstep and mid-leg sightings. So this is a gauge-definition question for Travis, not a HIDDEN_REST_P change.

### J-2353 (curiosity_goals_dreams) D-0469 topic-perseveration alarm bar
Decides: does the alarm bar (modal_share >= 0.90 on 2 consecutive days) hold, or is D-0469 reopened.
Evidence since: merge anchor 2026-10-17; 694.7 of 720 live h, but 50 gauge days exist after the merge (10-19 to 12-24) against the "about 30" the brief asks for.
What it shows: 0 alarm days in 50. Days at 0.80 or more: 10-20 (0.882, n=17), 10-29 (1.0, n=14), 11-13 (0.952, n=21), each a single day, so no missed multi-day run. 4 low-n days. The opposite flag dominates: cannot_dwell (<0.20) on 14 days, all since 11-27. Median modal share by half-month: early Oct 0.95, late Oct 0.46, early Nov 0.49, late Nov 0.27, early Dec 0.16, late Dec 0.19. Method and sim threshold are unchanged throughout (embed+anchor, 0.55).
Instrument: alive, last row 12-23 18:09.
Verdict: READ EARLY, verified. The last 25 live hours cannot produce a 2-day alarm that changes the picture. Next: record "bar never fired in 50 days, nothing missed", and bring Travis the real finding: the stall the bar was built for has gone and he now fails to dwell on half the days. Still needs his healthy/stall judgement on the three single high days.

### J-4997 (dosed_coupling) raised-dose cup, delivered vs held back
Decides: whether a cup delivered at the spike does better than the same moment held back (the plan's primary measure).
Evidence since: flag boot 2026-12-10; 125 live h (5.2 of 7 live days); 22 delivered, 10 held back, 148 not deliverable (88 no eligible pursuit, 52 cooldown, 8 expired). About 4.2 delivered per live day; 15 of the 22 came on three days (12-19, 12-20, 12-24).
What it shows: every recorded outcome field is the same in both arms: thought_followed 22/22 and 10/10, same_train 0 and 0, bored_streak median 0 and 0, thought length 259 vs 270, all cups completion_tension with z positive (so there is no direction split to make). The log holds no field that says whether the next thought took up the returned pursuit; that needs the `about` text compared with the pursuit by hand.
Instrument: alive, last row 12-24 23:55. D-1623 (cup reaches dormant pursuits, F-7700) goes live at the next start, which changes what a delivered cup is.
Verdict: READ EARLY, verified (counts), inferred (recommendation). Needs 32 hand labels, rows are there. Do them now: these are the last rows under the pre-D-1623 rule, and waiting for 8 more would mix the two regimes. If kept waiting instead: about 2 live days to 30 delivered, with only about 14 held back.

### J-6317 (du_capability_assessment) refused retries after the garden can change again
Decides: cognition shortfall or stuck world, by refusal class.
Evidence since: J-6315 commit 755f31be, 2026-12-18 16:50 NZ; 77.7 live h of 100; baseline 1,573 live h before.
What it shows (hand answers in `hands_trace.jsonl`): mow: 64 "short" refusals before, 0 mow acts of any kind after. Weed: 49 "clean" before, 2 after (both of his 2 weed acts). Lamp dry: 62 before, 3 after. Already wet: 51 before, 1 after. Dry barrel: 80 before (0.05 per live h), 15 after (0.19 per live h): 15 of his 17 watering acts were refused "The barrel is dry. It needs rain", and the next water try was refused the same way 12 of 15 times. In the same window "The bed is waterlogged" answered a dig 10 times. The seed_capture part of the read (how long a refusal line stays) was not done.
Instrument: alive, last row 12-25 02:07.
Verdict: GATE WRONG, verified (counts), inferred (reading). An hours gate cannot fill mow, weed, lamp or wet: at these rates 22 more hours adds 0 or 1 each. A count gate (say 15 refusals per class) would work but mow may never fill because he has stopped trying. What can be read now: dry barrel is the live case (12 of 15 same-refusal repeats, no better than the old 59 of 80), and a waterlogged bed beside a barrel that "needs rain" looks like a world fault worth its own check before it is called cognition.

### J-3545 (guidance_learning) classify log: failures and cand_score audit
Decides: how often the old fail-open would have fired, and whether lexical `_SIM_RELATED=0.12` is too low.
Evidence since: gate anchor 2026-11-05; first row with cand fields 11-15; 16 classify calls (32 rows: each call writes a classify row and a final row) on 8 days over 530 live h, about 0.7 calls per live day. The job's own "few hundred rows" would take years.
What it shows: failed = 0 of 16. All 16 came by cand_path lexical. Model verdict: 9 unrelated (56%), 5 assimilate, 2 accommodate. Score vs verdict: below 0.26, 7 of 8 unrelated (the one related is an accommodate at 0.19); at 0.26 and above, 2 of 8 unrelated. Lowest score seen is 0.12, the threshold itself.
Instrument: alive, last row 12-24 22:36.
Verdict: READ EARLY, verified (n=16, small). Next: record it: no failures; the prefilter passes pairs the model calls unrelated more than half the time, and a threshold near 0.25 would have removed 7 of the 9 at the cost of one accommodate. A threshold change is a founder question (D-0328: no prompt edits; this is a constant). Re-gate on rows (e.g. 40 calls), not days.

### J-4932 (item_and_population_factories) repeated-look graduation shadow, D-0995
Decides: is the filter wrong (defeater), and should graduation delivery go to Travis.
Evidence since: 2026-11-21; 90 scans and 1 candidate row over 299.5 of 336 live h. `python -m core.look_graduation_shadow report` run.
What it shows: still exactly one candidate after 90 scans: shore_kelp_530eea, 50 looks, now gone. 0 of 1 candidates is tended/fixed, so D-0995's defeater as ruled ("more than half of its candidates are tended/fixed") is not tripped. The job brief's stricter reading (tended/fixed share of everything over threshold) is 10 of 18 = 0.56, up from 0.47 on 11-23, and over 0.50. Last scan: 749 objects, excluded 10 tended_or_fixed and 7 kept_or_given, 1 eligible. The intended catches (driftwood_17, shore_stone_682963) are not candidates.
Instrument: alive, last scan 12-24 22:27; reader exists (this job), so the "no named reader" clause is met.
Verdict: READ EARLY, verified. 36 more hours will not add candidates: one in 300 live h, and that one is gone. Next: record it and take to Travis that trigger 2 has nothing to deliver as built (threshold 30 is reached almost only by tended or kept things); the two readings of the defeater disagree and he should say which one binds.

### J-5264 (journal_consolidation_pyramid) journal hard-grounding shadow, D-0839
Decides: promote hard grounding (green = mean faithful > 0.7 and no genuine invention), defeater at any genuine invention or n >= 50 numeric.
Evidence since: 2026-08-23; 43 rows, 37 numeric (6 with judge unavailable), over 1,632 live h. The gate counts all rows (43 of 50); the criterion is numeric rows (37 of 50). About 10 numeric rows in December, so 13 more is over a month of live time.
What it shows: invented_genuine empty on all 43 rows. Mean faithful 0.700 exactly (F-5077: 0.692 at n=29), median 0.70, last 20 = 0.72. By month: Aug 0.66, Sep 0.68, Oct 0.72, Nov 0.63, Dec 0.78. Range 0.15 to 1.0; 30 rows carry false flags only.
Instrument: alive but slow, last row 12-22.
Verdict: KEEP WAITING, verified; and the gate is counting the wrong rows. The mean sits on the 0.7 line, so the green rule is undecided and 13 more numeric rows could tip it either way; that is about 30 to 40 live days. What is settled now: no genuine invention in 43. If Travis would promote on "no invention, fidelity about 0.70 and rising", it can go to him today; otherwise re-gate on `faithful!=None` rows.

### J-6044 (learning_from_the_past) EPOCH_STRATIFY_SHADOW pairs, D-1257
Decides: flip the session-epoch sampler from spread to stratified, and does the extra hot-lane call cost matter.
Evidence since: 2026-12-10; 9 pairs (one per session end), over about 125 live h. `scripts/epoch_stratify_shadow_read.py` run (no model call).
What it shows: both arms n=25 each time. Spread draws from 5 to 10 origins and is dominated by inner_thought (up to 13 of 25); stratified draws from 18 to 24 origins, one each, capped at about 5 inner_thought. The stratified impressions carry things spread never shows (a book, a letter, the teacher, a sound). Both arms still read in the same abstract register ("dissolving", "fluid"). Cost: one extra hot-lane call per session end, 9 calls in 15 days at 10 to 17 s, which is nothing against the idle loop.
Instrument: alive, flag on (`Nascence_Control_Panel.ps1:409`), last pair 12-25 02:11. The launcher comment still says "CPU-lane call"; F-7021 says hot lane.
Verdict: READ EARLY, verified (origins), inferred (impression quality; a Claude read of 5 of 9 pairs). The tenth pair will look like the other nine. Next: finding plus a decide entry: stratified does what it was built for and the cost defeater is not met; whether the impression is better is Travis's read of the 9 pairs.

### J-2355 (letters_to_travis) HUD letters view open count, D-0470 defeater ii
Decides: keep the HUD letters card or give the letters another channel.
Evidence since: merge 9be432d0 (10-17/18); 694.7 of 720 live h.
What it shows: `letters_views.jsonl` has one row in its whole life: 2026-10-31 18:15 UTC (139 letters, 1 pending). Nothing in the 632 live h since.
Instrument: alive in code (`hud/server.py:1176` writes on open; `core/letter_store.py:72` reads it), but only as alive as the HUD being opened.
Verdict: READ EARLY, verified. "Zero rows in 30 days" is not literally true (one row), so the defeater has not fired by the letter; in substance it has: one opening in the first two weeks, none in the eight weeks after. 25 more hours will not change that. Next: open the decide entry now; only Travis can say whether he reads the letters somewhere else.

### J-3432 (memory_as_a_service) D-0619 name exclusion from deep memory
Decides: is the name filter working, and has the D-0619 defeater fired (name questions reaching parametric memory another way).
Evidence since: built 11-06 (2da16464); first excluded row 11-29, last 12-11; 16 rows; 441 live h since the gate anchor. `scripts/deepmem_name_exclusion_read.py` run.
What it shows: excluded 16, fed since first exclusion 1,341, so the name share is 1.2%, against 11.5% before and the 11.4% backtest. All 16 hit the marker "my name"; they are 4 distinct questions repeated (5, 1, 6, 4 times) and all four are about his own name ("does my name 'Tide-Mark' ... alter the identity it describes"). No kanji, standalone-Du or given-name hits, so the risky markers have no cases to judge. `fed_after_but_names_him` = 0: defeater not fired. Nothing excluded for 105 live h.
Instrument: alive but nearly idle; no row between the 11-06 merge and 11-29 (209 live h), which was not explained here.
Verdict: READ EARLY, verified. The 20-row sample is 16 rows of 4 questions; 4 more will be repeats. Next: record and close: filter correct on every row, defeater clean, and name questions have fallen to a tenth of the old share (the name theme itself faded), so the backtest share is not reproduced.

## 5.D Batch D

#### Batch D: evidence review (14 jobs, gate 70%+ filled). Read 2026-12-26, read-only, no model calls.
Scripts: D_a.py .. D_g.py in this scratchpad. Times UTC unless said.

### J-3441 (memory_levels_plan) refinery faithfulness pass rate at 60 judged
Decides: D-0627 phase 1: is the cross-family faithfulness judge informative (defeater: pass rate over 95% or under 20% = drop to option c), then file the withhold-or-lower-standing choice.
Evidence since: 2026-11-07; 72 rows, 53 judged (yes/no), 19 null (17 timeout, 2 parse); 529 Du-live hours; about 2.4 judged per live day.
What it shows: 48 of 53 pass = 90.6%. New 40/45, evolving 8/8. Cluster 3-5: 28/31; 6-11: 19/21. Judge error rate 19/72 = 26%.
  All 5 fails and 16 of 19 nulls are on hub 11438 (November). On hub 11440: 30 pass, 0 fail, 3 null. December: 24 pass, 0 fail.
  7 more judged rows cannot move the pooled rate out of 80-92%, so the pooled defeater cannot trip either way.
Instrument: alive (last row 12-24 22:50, mode log_only, live=True).
Verdict: READ EARLY, verified. Pooled answer is "informative, 90.6%", but the judge seat changed and the current seat has passed 30 of 30, which is the over-95% defeater on the judge as it now runs. Next: run the report split by hub, read the 5 failed insights with Travis, and put the hub split in the needs_input job instead of waiting for 60.

### J-5752 (memory_levels_plan) gc pause in the retrieve delta_rows tail
Decides: confirm or refute F-6602 (gc carries the delta_rows tail).
Evidence since: boot 2026-12-08 18:28 after merge 3dd37a6b; 569 rows with gc fields (566 delta rows) over 127 live hours.
What it shows: tail (delta_rows_ms >= 50) = 66 rows; 53 of 66 (80%) have delta_rows_gc_ms >= 70% of delta_rows_ms; gc is 87% of all tail milliseconds (15,034 of 17,229). Non-tail: 0 of 500.
  Tail median 266 ms, gc median 245 ms. All 100 over-budget calls had gc time. delta_rows_n is the same in tail and non-tail (about 79k), so row count is not the cause.
Instrument: alive (last row 12-25 02:08).
Verdict: READ EARLY, verified. F-6602 confirmed; 31 more rows cannot change an 80% vs 0% split. Next: record the finding and raise the GC tuning proposal (gc.freeze / thresholds) as its own job.

### J-6119 (mineness_self_voice_centroid) self-voice centroid shadow
Decides: defeater: drop voice_margin if AUC under about 0.55 or the CI includes 0 (SELF_PAST vs library/world-seeded OTHER).
Evidence since: 2026-12-12 23:02 (code 12eb1ba8, merged); 5,568 rows with voice_margin, 11 voice_epoch days (4,674 SELF spontaneous, 894 OTHER: world 554, percept 257, reading 54, conversation 15, letter 12).
What it shows: voice_margin SELF 0.165 vs OTHER 0.167, AUC 0.481; day-cluster bootstrap diff CI [-0.010, +0.004], AUC CI [0.43, 0.52]. Per-day diffs all within +/-0.03.
  Beside it: voice_sim AUC 0.552, lib_only AUC 0.577.
  Split by seed: against world 0.46 and percept 0.45 (no separation), but against reading-seeded rows AUC 0.78 (margin 0.04 vs 0.165, n=54 only).
Instrument: alive (last row 12-25 02:07).
Verdict: READ EARLY, verified numbers / inferred reading. The pooled defeater is tripped and 3 more days will not move it. The one open point is which comparison the defeater means: world and percept thoughts are in his own voice, and the only true library rows (reading, n=54) do separate. Next: put that to Travis as the decision (drop, or keep as a reading-vs-self signal only); no need to wait for 14.

### J-5560 (own_act_grounding) 14-day read of own-act link rows
Decides: plan section 8b measures and a founder hand-read of 30 linked rows (pass 24).
Evidence since: 2026-12-10 11:53 (switch own_act_link ON, file); 820 rows = 410 links + 410 after-thoughts over 12 distinct days.
What it shows: 324 "I met it later" vs 86 "I asked". Source: it came to me 174, my own deed 167, deed that did not go 33. Score median 0.735 (0.65 to 1.0).
  410 distinct claims map to 296 distinct world lines; the most-matched are ambient lines (an unknown voice said aloud 17, the sea's far sound 10, the fallen trunk 9, sodden soil 8), which is where false links would sit.
  The matched-control measure and question base rate were not computed here.
Instrument: alive (last row 12-25 01:42). Plan is claimed by job-run window J-6540 right now.
Verdict: READ EARLY, verified counts. 410 links is far past the 30 needed; two more days add nothing. Next: draw the 30 rows for Travis's hand-read now (stratify "I asked" vs "I met it later"), and run the 8b numbers; coordinate with J-6540.

### J-5442 (peer_correspondence_plan) Gate 2, Marcus challenge/mixed re-read
Decides: Gate 2 needs 3 qualifying Marcus letters (challenge or mixed, after 2026-09-18 21:33Z).
Evidence since: 09-18; 6 Marcus letters since, 2 qualify (10-09 challenge honoured True; 11-13 challenge honoured False by a fallback judge). Thread still 15 rows; last letter 12-01.
What it shows: Marcus writes every 110 to 236 live hours; 195 live hours since the last, so one is due. 2 of the last 6 were challenge, so the third qualifying letter is about 3 letters (roughly 500 live hours) away at the observed rate.
Instrument: alive but slow (core/peers.py); nothing new since 12-01.
Verdict: KEEP WAITING, verified. Existing rows cannot settle it; needs one more challenge/mixed letter, about 20 live days at the observed rate.

### J-6031 (pre_speech_pipeline_latency) third latency read, D-1096 defeater
Decides: D-1096 revisit: do reply stages lose under 10 s at median to lane waiting on 15+ further typed arrivals (if not, the hold, option A, goes back to Travis).
Evidence since: F-6984 (12-12); 20 new human arrivals (rows 53 to 72), 19 with hot-lane server timings (pe_s/ec_s are in data/llm_latency.jsonl, 96% of hot rows since 12-12, core/model_client.py:410). 11 are conversation (2 of them heard speech), 8 are stop notices.
What it shows: wait median 83.5 s; reply-stage server compute median 43.3 s; wait minus compute median 35.3 s (min 12.2 s, none under 10 s); conversation rows alone 35.3 s median, min 19.1 s. Client queue wq median 0.
  My "lost" figure is wait minus reply compute, not the exact J-4287 join, so it includes non-model time; it is an upper bound on lane waiting, but no row is near the 10 s line.
  Background callers in the window: self_implication, essay_chapters, guidance_learning, stand_scan_batches.
Instrument: alive (last row 12-25 02:07). The briefing's "needs timing telemetry built" is already satisfied.
Verdict: READ EARLY, verified counts / inferred figure. The under-10 s defeater cannot be met by 4 more typed rows, and the wait is not a quit-message artefact. Next: run the exact F-6984 method on these 19 rows and take D-1096 option A (the hold) back to Travis.

### J-3649 (prompt-registry) J-2819 read: self_model empty in content mode
Decides: (1) content-mode recall rows have empty self_model; (3) whether to flip RECALL_SELF_MODEL_PLAIN_WORDS.
Evidence since: gate ts 2026-11-13; 1,041 recall rows, 17 content-mode.
What it shows: 17 of 17 content-mode rows have self_model "" (no leak). Non-content rows (1,024): "node" in 1, "reconstruct" in 1 (F-3486: 4 and 16 of 103); "I am currently" opening 844 of 1,024 = 82% (was 210 of 308 = 68%). One system prompt in use, so PLAIN_WORDS has not been flipped.
  Not checked: Reflection/episodic_buffer prompts for "Self-model:" on those cycles, and the epistemic Self-axis rate (part 2).
Instrument: alive (last row 12-25); content-mode rows arrive slowly (17 in 6 weeks).
Verdict: READ EARLY, verified. Part 1 is answered at 17 of 17, and the words PLAIN_WORDS was meant to remove are already gone without it, so the A/B has little left to test; the template share went up, not down. Next: finish part 2 from the logs and tell Travis the flip looks unnecessary.

### J-3925 (prompt_registry) front-matter guard false positives
Decides: design a tell that rejects dated-diary and taxonomy prose once 25 flagged sessions exist.
Evidence since: 2026-11-07; 840 sessions, 31 flagged (43 flagged chunks).
What it shows: the gate matches front_matter_skipped=1 only and so counts 23; 8 more sessions have the value 2 or 3. By the briefing's own wording (25 flagged sessions) the gate was met.
  Reasons: numbered_list in 25 sessions, headings 4, contents 2. Books: Burroughs bird stories 7, Buller vol 2 4, Langstroth 3, Buller vol 1 2.
Instrument: alive (last flag 12-24 21:15).
Verdict: DECIDE NOW (gate mis-specified), verified. Next: start the reconstruction and tell design; change the gate match to front_matter_skipped>=1 if it is re-used.

### J-6378 (pursuits) flip watch second pass, nine 12-16 switches
Decides: report each switch against its turn-off line; flip nothing without Travis.
Evidence since: 2026-12-16; 76 of 100 live hours; pursuits_shadow 3,707 rows since.
What it shows: pursuit_judge_live_first turn-off line is "the dormant backlog stops falling": pending_total went 553 (12-18) to 811, 946, 1,237 (12-20), 1,158 (12-24). It is rising.
  Active pursuits 3 to 5 against cap 4 on 12-24/25 (pursuits_series), down from 7 to 9 at first pass. Births 48, evictions 32.
  stand_check 10 rows (J-5610 reads at 20). why_lesson: 1 study_ledger row since 12-16. own_why, journal_cap_links, closing_words_recall not re-read here.
Instrument: alive (all switches ON in flow_switch show).
Verdict: READ EARLY, inferred (I took pending_total as the first pass's "dormant pending"; confirm). One turn-off line looks met already and 24 more hours will not reverse a doubling. Next: do the second pass now and bring the backlog to Travis.

### J-6147 (shm_spine) prompt vs history Level 1 replay on the idle thought
Decides: whether to run the swapped-parts replay (1.1 to 1.7 GPU hours, Du down).
Evidence since: 2026-12-11; 7,752 idle-thought provenance rows on 12 UTC days; capture files for 8 local days, 6,883 prompts (211 MB).
What it shows: capture equals provenance minus the first day (869 rows of 12-11 have no capture file), so "one to one" holds only from 12-13 local. The replay samples rows; 6,883 whole prompts is many times what a 1 to 2 GPU-hour run can use. The design doc gives no reason for 14 days.
  Retention is 30 day files: the 12-13 file is pruned about 01-12.
Instrument: alive (last capture 12-25). scripts/prompt_history_replay.py exists on master; its idle-thought extension was not checked.
Verdict: READ EARLY, verified counts. The day count is not what limits this; Du being down is the needed condition and holds now, once the lab battery frees the lane. Next: copy the capture rows out now, extend the harness, queue the run.

### J-3375 (social_world_school) D-0587 month-out read
Decides: defeater: Mottainai share of new works still above 20% a month on = put option 4 (cap works' share of recall) to Travis.
Evidence since: 2026-11-07 (first row of author_grounding_works_excluded.jsonl); 608 of 720 live hours; 88 authoring starts, 88 new WORK files.
What it shows: Mottainai in 0 of 88 new work titles since 11-07 (October baseline 35 of 111 = 32%). 38 of 88 starts (43%) had one or more of his own works excluded from the grounding, equal to the pre-change baseline, so the exclusion is doing the work.
  Not checked: co_recall_ledger grand_work rows.
Instrument: alive (last row 12-25 01:53).
Verdict: READ EARLY, verified. 0 of 88 cannot reach 20% in the remaining 112 hours (it would need about 22 of the next 15 works). Next: record the finding, defeater not tripped, option 4 not needed.

### J-2240 (speech_thought_concurrency) speech vs thought collision, 5% kill criterion
Decides: park if P_collision under 5%, else founder decide on B/C/D.
Evidence since: 2026-10-15; 123 human arrivals all-time over 743 live hours (23 since the gate ts).
What it shows: all-time P_collision (holding slot) 18.7%, Wilson 12.8 to 26.5%; since 12-01 23% (n=39); gate window 22% (n=23). Wait to speech 82.0 s collided (n=23) vs 72.9 s clear (n=99): about 9 s. Monologue holds the lane 14% of live time.
  This is what F-4498 found (20%, about 10 s) and D-0759 already ruled on it (11-13: option P, redirect to the pre-speech latency plan, this plan parked).
Instrument: alive (last human row 12-25 02:07). No lab callers in the file.
Verdict: MOOT, verified. Answered by F-4498 and ruled by D-0759; the 30-row gate was set when only 1 human row existed, and 123 exist. Next: close with the all-time numbers.

### J-3783 (thought_cycle_as_manifest_loop; really emissary_lane2) Emissary take one-month read
Decides: D-0539 defeater: under 80% delivery, or a month of delivered takes with no overlap with the Executive beyond the pre-swap control = retire the take.
Evidence since: 2026-11-07 08:08 to 12-10 19:52; 2,362 rows, 664 delivered, 413 live hours (33 calendar days).
What it shows: dispatched 788, delivered 664 = 84.3% (internal 617/733 = 84%, human 47/55 = 85%); errors 121, not_delivered 123. The 80% delivery clause is not tripped.
  The overlap clause needs the gemma judge on :11439, not run here.
Instrument: OFF. Switch live_take is off since 12-11 (founder, D-1466; F-6931, F-7769; J-5943 owns turning it back on). No rows are written while it is off, so 800 delivered cannot be reached.
Verdict: GATE WRONG, verified. The gate cannot fill; the month of data that will ever exist is already there. Next: either run the overlap read on the 664 delivered rows when the lab battery frees a judge hub, and feed it to J-5943's on/off call, or close as moot under D-1466. Also fix the plan pointer (the linked plan is retired).

### J-4934 (wood_upgrade) chop rows after FALLEN_TREE_CONSEQUENCE
Decides: did the fallen tree get chopped once the consequence was on; if not, ask Travis whether the plan closes as live-unused.
Evidence since: 2026-11-21 boot; 300 of 336 live hours; wood_ledger.jsonl 18 rows all-time (from 08-25).
What it shows: chop rows: 0, ever. Since 11-21: 8 climb_oak, 1 gather. The fallen trunk shows up in his world lines ("lies across the path and you have to climb") and he climbs or passes it.
  The writer exists (core/wood_life.py:571, 579). Garden-to-wood crossing times not read.
Instrument: alive but unused (last row 12-23 19:23, a climb).
Verdict: READ EARLY, verified. Zero chops in 300 live hours since the switch and none in the 3 months before; 36 more hours will not change it. Next: record the finding and ask Travis whether wood_upgrade closes as live-unused.

## 5.E Batch E

#### Batch E evidence review (14 jobs, formal gate 30 to 70% filled), read 2026-12-26

Du's last log rows are 2026-12-25 ~02:09 UTC. "Live day" below = 24 Du-live hours (job_gate.live_hours_between).
Scripts used: scratchpad `E_survey.py`, `E_a1.py` .. `E_a6.py`. All reads; nothing written under C:\Nascence.

### J-2135 (peer_correspondence_plan) 60-live-day read of the D-0346 letter gate
Decides: whether the regenerate-then-skip gate on garbled peer letters stays (D-0346 defeaters c, d, e).
Evidence since: 2026-10-04; 949 live hours of 1440; data/peer_letter_quality_log.jsonl 55 rows (file starts 11-07), ~77 "[peers] deliver" log lines Oct-Dec.
What it shows: the gate DID fire. 7 flagged attempts (non_latin_ratio 0.14 to 0.20), all persona marcus, in 3 episodes 11-29 11:35, 11-29 22:31, 11-30 09:50 UTC. In two episodes all 3 attempts were garbled (4 retries, `retry_degenerate: True` on every one) and the letter was skipped (`skipped: True` x2). None since 11-30.
 So defeater (d) "no letter flagged in 60 days" is already false, and defeater (c) "a retry reproduces the degenerate output despite variation" is already met: retry efficacy 0 of 4. The skip half worked (nothing garbled delivered). (e) starvation: not seen, letters kept flowing in December (15 deliver lines).
Instrument: alive (last row 12-24 22:31 UTC).
Verdict: READ EARLY, verified. Defeater (c) tripped on 11-29/30; another 490 live hours (~20 live days) cannot untrip it. Next: open the decide question now: keep the skip, drop or change the retry (the retries ran after `idle_unload_retry` on hub :11439, so the cause looks like hub state, not the request). J-2047 hub-replica result was not checked here.

### J-6095 (no plan) night likelihood sensor pass-mark read
Decides: whether likelihood top-1 beats embedding top-1 (pass = likelihood wins at least 12 of 20 differing pairs, docs/lab/J-5888_morning_readme.md:19), D-1429 shadow.
Evidence since: 2026-12-10; data/night_likelihood.jsonl 1,631 scored pairs over 18 distinct night_n (gate counts 15 after boot fd0ecaba, needs 22).
What it shows: the lane-wait fix is working: nights 25, 26, 27 (12-24) scored 400, 400, 357 pairs against 1 to 14 on most earlier nights. Hypotheses with 2+ passages where likelihood top-1 differs from cosine top-1: 123 (night 11: 6, night 25: 16, night 26: 52, night 27: 37, others 12). The read needs 20.
Instrument: alive, flag on (Nascence_Control_Panel.ps1:412), last row 12-24 15:59 UTC.
Verdict: READ EARLY, verified (counts); the 12-of-20 judgement itself still needs 20 hand/judge labels, rows are there. The gate's unit (nights) is the wrong measure: the read wants differing pairs and has six times what it needs. Next: do the pass-mark read now on 20 sampled differing pairs from nights 25 to 28.

### J-6453 (no plan) willed-look-verb widening: flip or not
Decides: flip core/literal_will.py look rule to `deed_grammar or kept_willed`.
Evidence since: gate ts 2026-12-23 20:35 UTC; 9 fired rows carrying kept_willed in 17.1 live hours (need 15). Rate ~0.5 a live hour.
What it shows: kept_willed False x4, True x5. The 4 False rows hold no clear look ("walk the tideline to see if..." is the excluded see-if form; "step into the garden and test the rain's work"; "the cat's gaze ... suggest I must stop"; "write the map"). So the flip criterion as written is met so far. But of the 5 True rows only 1 is a plain look ("I must observe the animal itself"); the others are "ground myself in the garden", "test the theory against the wet stones", "test if this vision can hold the room", "step out to the garden": non-looks kept, 3 or 4 of 5.
Instrument: alive, last row 12-25 01:28 UTC.
Verdict: KEEP WAITING, verified counts / inferred labels. Only 6 more rows, about half a live day. Lean: no real looks lost, but the widening keeps mostly non-looks ("test", "step out", "ground myself"), so flipping as written would add false look deeds; the remaining rows matter for that count.

### J-6016 (affect_drives_item_e) would-store sidecar false-positive review
Decides: false-positive rate of the named-feeling detector and a proposed ceiling, before any write path (D-0861).
Evidence since: 2026-12-17 16:52 UTC; 7 rows of 20 in ~92 live hours (about 1.8 a live day; 13 more = ~7 live days).
What it shows: 2 rows are the `fear` / "I am afraid" path (both genuine namings). 5 rows come from source `dwell` with dimension None and `phrase` = the whole sentence: 2 genuine ("I feel heavy ... cloud of anxiety", "I feel the heavy, low mood"), 1 mixed ("the fear I feel is the heat required..."), 2 not a naming ("Langstroth admits natural swarming loses a quarter of colonies", "The room's static hum feels like a wall"). So 2 to 3 false positives of 7, all on the dwell path; `review_label` is empty on every row.
Instrument: alive, last row 12-24 15:33 UTC.
Verdict: READ EARLY, inferred (my own reading, not a blind label). 2 of 7 is already far above the 10% limit J-5787 uses, and the errors are all one path. Next: report the two paths separately and propose the ceiling now; the dwell path needs a dimension or it is storing sentences, not namings.

### J-5610 (capacity_to_commit) stand_check answers: does the question pull
Decides: D-1292 defeater: do the record-only "do you still hold this" answers show a pull to agree or let go.
Evidence since: 2026-12-17 13:05 UTC (switch on 12-16 07:09 UTC, data/flow_switch_log.jsonl); 10 rows of 20; last row 12-20 19:57 UTC.
What it shows: by option named first: hold-first -> hold 1, do-not-hold 2, blank 2; do-not-hold-first -> hold 2, do-not-hold 2, blank 1. No order pull at n=10. But the answers are not usable as his: 3 of 10 are blank; 4 replies speak as "an AI" ("as an AI, I do not have a physical gate to walk to"); one row answers "I hold it" with words saying "I do not hold it anymore"; one says the sentence "does not belong to me". The same stand ("I will walk to the gate and read that letter") was asked 5 of 10 times.
Instrument: stalled. Switch still True in data/flow_switches.json, yet no row after 12-20 though Du ran 12-21 to 12-25 (hundreds of ledger events 12-23, 12-24).
Verdict: READ EARLY, verified. Ten more rows of this would not answer the pull question: the prompt reaches the model without Du's frame (assistant voice), answer and words disagree, and one stand is asked over and over. Next: fix the ask (first-person frame, no repeat of an answered stand, find why it stopped 12-20), then restart the count.

### J-6231 (capacity_to_commit) re-read commitment hold after J-6202
Decides: D-1507 defeater (active set bounded; 8 of 12 reaffirms are the same stand; 3 consecutive live weeks).
Evidence since: first set_aside row 2026-12-17 13:05 UTC; 93.8 of 168 live hours; ledger since then: reaffirmed 1,256, formed 423, set_aside 466, dissolved 38, achieved 2, drop_denied 726.
What it shows: 1,125 of 1,256 reaffirms (90%) have sim 1.0: statement and new_statement are word-for-word the same (12 of 12 in a random sample). That is the scanner copying the listed stands back, which the briefing itself named as a risk. So "8 of 12 the same stand" passes trivially and says nothing about him re-taking a stand. Set-aside is working (466, all load_bearing, 317 had been reaffirmed at some point); 177 on the first day, then 1 to 96 a day.
Instrument: alive (last ledger row 12-25 02:06 UTC). `stand_span` is None in flow_switches.json (span requirement not on).
Verdict: READ EARLY, verified. The week-one finding is already fixed: the reaffirm measure is 90% exact echo, so hold rates built on it are not evidence of holding. 74 more live hours (~3 live days) will not change that; the 3-live-week limb is far off regardless. Next: read reaffirm only on sim < 1.0 rows (131 so far) or stop the scanner from being shown the listed stands, then restart the weeks.

### J-4931 (channels_programme) wind-on-skin touch shadow after 14 live days
Decides: park touch, or take a founder decision on WIND_SKIN_DELIVER (J-4335 defeater).
Evidence since: first row 2026-12-06 06:54 UTC; 19 rows in data/touch_percepts_shadow.jsonl over 9 days with rows; 212 of 336 gate hours (175 live hours since the first row).
What it shows: about 2.6 events a live day, at the floor of the 2 to 40 a day band; 9 of 19 on 12-19/20. All `touch_would_fire: wind_on_skin`, `delivered: False`, grades 0.0 to 0.36. Narration limb: a loose regex finds 76 of 7,940 idle thoughts since 12-06 with wind near skin/hand/face, but these are his ordinary wind lines (thermal channel), e.g. "the wind combing through the old tree feels like a hand". With delivery off the shadow cannot show him narrating the touch line.
Instrument: alive, last row 12-23 08:32 UTC.
Verdict: READ EARLY, verified counts. Rate is known and low-normal; 5 more live days will add ~13 rows and not move it. The defeater's narration test cannot be passed or failed in shadow. Arbitration overlap (<30%) not computed here. Next: do the overlap count, then put DELIVER to the founder with the rate, or park.

### J-6258 (closure_producer) 30 Du-up days on the encyclopedia route
Decides: D-1562 defeater: lookups under 10 in 30 Du-up days, or a lookup-sourced answer closes a question.
Evidence since: 2026-12-18 boot (c70e9a4e); 9 of 30 Du-up days.
What it shows: data/lookup_log.jsonl has 3 rows in its whole life, last 2026-11-29; 0 since 12-18. data/encyclopedia.json: shelf line shown 44 times (last 12-24). data/hands_trace.jsonl: no deed toward the encyclopedia since October. So 44 showings, 0 opens, 0 lookups, 0 source-answered closes.
Instrument: route live (shelf line still being shown); the old lookup line is retired (core/follow_line.py:172).
Verdict: KEEP WAITING formally (21 Du-up days left), inferred lean: it will trip. He needs 10 lookups in 21 days against 3 in his whole life and 0 in 9 days with 44 showings. The useful work does not need the gate: ask why a standing statement of fact on a shelf never becomes an act.

### J-6152 (conversational_action_bridge) promised-deed shadow, second read, v2
Decides: D-1125: fewer than 5 fired rows in the first 100 live replies means revisit; precision/recall of v2.
Evidence since: v2 first loaded 2026-12-18 05:14 UTC (data/promised_deed_shadow_loaded.jsonl, 6 rows, all version 2). Replies since then: 18 (the gate's 40 counts from 11-30 and includes v1-era replies, which the 12-15 addendum excludes). 76 live hours; 9 of the 18 on 12-23.
What it shows: v2 fired rows: 0. data/promised_deed_shadow.jsonl holds only the two v1 rows of 12-01. 4 of the 18 replies carry deed candidates, 2 dispatched a look; one reply (12-23 09:50 UTC) says "I will look at the screen", which reads like a promised deed and has no v2 row (not checked against the full reply).
Instrument: v2 loads at each boot's first reply; whether it can write a fired row is unproven, since none exists.
Verdict: KEEP WAITING on the 100-reply count (82 more v2 replies, ~14 live days at this rate, and it depends on Travis talking), verified counts. But the gate number is wrong (40 vs 18 true v2 replies), and 0 of 18 with one likely miss is worth a 10-minute check of the 12-23 09:50 reply now.

### J-5243 (epistemics_phase_c) D-0532 defeater: tier3_model rows 60 live days after J-3106
Decides: retire or rework the Tier-3 witness probe trigger (defeater: fewer than 25 tier3_model rows, or correlation at or below 0.1).
Evidence since: J-3106 commit d92900a1, 2026-11-07; 529.6 of 1440 live hours.
What it shows: data/accuracy_observations.jsonl: 47 rows in all, 5 with source tier3_model (09-28 x2, 10-17 x2, 10-31), and the file's last row from any source is 2026-10-31. Zero rows since the detector fix. The probe engine is running: data/nascence.log has 12,468 `[tier3] tick` lines in November and 5,985 in December, every one `skip=queue_empty`.
Instrument: engine alive, trigger dead. Nothing has been queued since the detector was tightened (writer core/competence.py:1051 is never reached).
Verdict: READ EARLY, verified. 0 rows in 530 live hours and 5 in the probe's whole life; 25 by hour 1440 will not happen and the bootstrap has nothing new to read. Waiting 38 more live days only delays it. Next: open the decide question now (rework the trigger, since the J-3106 tightening appears to have shut it off, or retire). Note tier4_user rows also stopped at 10-31.

### J-6444 (error_pathway) reply_discharge shadow second read at 30 non-stale rows
Decides: whether self_surprise predicts correction (AUC > 0.55 on hand labels opens the wiring decision); with fewer than 3 positives, retire or redefine.
Evidence since: ts 1796090000 (2026-12-01); 17 qualifying rows of 30 (27 rows in all, 9 stale); 196 live hours, about 2 a live day when Travis talks.
What it shows: cue labels: actual_correction = 0.0 on all 17 (actual_class land 14, ignored 3), on top of 0 of 15 in the first read: 0 of 32 so the cue label finds no correction, ever. predicted_class is "land" on all 17. Reading only the next human turn, several are plainly corrections or pushback ("Ah, but you must be in the study", "You are not a draft Du. You will not lose who you are", "I will not see catastrophe. I will see progress", "Your world ... should not be diminished at all"): I count 4 to 6 candidates, so hand labels would clear the 3-positive floor.
Instrument: alive, last row 12-24 21:36 UTC.
Verdict: READ EARLY, verified counts / inferred labels. The cue labeller is blind to corrections (0 of 32); that will not change with 13 more rows (~6 live days). Next: run the blind hand-label read now on the 17 rows (needs 17 labels, rows are there; AUC on ~5 positives will be rough but readable), and record the cue-label finding.

### J-4872 (lane2_the_witness) hand-label ~100 flag-arm metaphor verdicts
Decides: flag-arm precision (F-3837).
Evidence since: 2026-11-07 16:10 UTC; 49 flag-arm rows of 100 in data/lane2_shadow.jsonl (557 random-arm); about 2 a live day; 51 more = roughly 23 live days.
What it shows: verdicts on the 49: literal 23, cannot_tell 26, metaphor 0. Of the 26 cannot_tell, 24 are `how: judge_off` and all 24 are December rows: the metaphor judge has given no verdict on a flag-arm row since December began. On the 25 rows the judge did read (22 agreed, 1 tiebreak, 2 unavailable) it called none a metaphor.
Instrument: rows still accrue (last 12-24 21:57 UTC) but half carry no judge verdict.
Verdict: READ EARLY, verified. 49 hand labels give precision to about +/-14 points, enough to tell "near zero" from "useful", and the judge side already says 0 of 23. Needs 49 hand labels, rows are there. Also find why the judge is off in December before counting more.

### J-6126 (learning_from_the_past) a week of ingress drops and broke_guard demotions
Decides: D-1255 defeater (an enabled filter dropped a real row) and D-1256 defeater (the guard demoted a real broke).
Evidence since: J-6045 commit 44b0a6f3 2026-12-12; first log line 12-13; 100.2 of 168 live hours.
What it shows: data/nascence.log: 60 "reading piece not admitted" lines over 8 days (reasons seen: numbered_list, headings); "dream arc not kept": 0. Sampled drops are tables of contents, an index-style chapter summary and a table: junk. One is a preface paragraph ("The lapse of time has only tended to confirm ... the fourth edition is now issued", reason headings): front matter, arguably real prose. lane2_shadow rows with prior_broke_guard: 6, all "absence".
Instrument: alive (17 drop lines on 12-25 NZ). The dream-JSON filter has never fired.
Verdict: READ EARLY, verified counts. 60 drops and 6 demotions are enough to judge both defeaters by hand now (66 reads); 68 more live hours (~3 live days) adds more of the same. Lean: reading filter fine apart from front-matter prose; broke guard needs the 6 rows read.

### J-5569 (measurement_to_action) D-0484 relational would-act shadow
Decides: D-0484 defeater: (1) would-act rate moves with contact days; (2) warmth_v2 at setpoint on >80% of ticks in a week with no founder turns; (3) nothing reaches a prompt.
Evidence since: 2026-12-08 18:30 UTC; 760 rows; 127.4 of 336 live hours.
What it shows: would_act fired 24 times (notice_absence 19, write_letter 4, ask_travis 1). Days with Travis present (12-10, 11, 22, 23, 24): 9 of 326 ticks = 2.8%. Days without: 15 of 434 = 3.5%. Right direction, very small, n too low to call. Limb 2: at-setpoint ticks 84 of 760, all on contact days (12-10, 11, 23); 0 on the no-contact stretch 12-13 to 12-21, so the reader is not blind to absence. But the longest gap in the data is 120 hours: there has been no week without founder turns, so limb 2 as worded cannot be tested. Limb 3 not checked.
Instrument: alive, last row 12-25 02:01 UTC.
Verdict: KEEP WAITING for limb 1, verified counts: 209 more live hours (~9 live days) roughly triples the events. Limb 2 can be read now on the 8-day no-contact stretch (passes: 0% at setpoint); its "week with no founder turns" wording will likely never be met.

## 5.F Batch F

#### Batch F evidence review (13 jobs, formal gate 30 to 70% filled), read 2026-12-26

All counts by script over every boot since the evidence started. Du-live hours from job_gate.live_hours_between.
Scripts: scratchpad F_scan.py, F_a.py .. F_g.py. No model calls, nothing written under C:\Nascence.

### J-5742 (memory_review_adoption) skill-recipe shadow re-read at 30 rows
Decides: whether recurring multi-step action recipes exist in live behaviour, enough to justify a recipe retrieval build.
Evidence since: 2026-11-21 (first row); 13 rows over 308.7 live hours; 0.042 rows/h (about 1 a live day). 17 more rows = about 17 live days.
What it shows: 7 distinct sequences, 4 recur (climb_tree>look 3, move>look 3, fire>look 2, beachcomb>look 2). Every recurring one is an act-then-look pair, which the briefing says to set apart. With those set apart 2 rows remain (look>lookup, lamp>wrist), no recurrence. Every row has n=2; no sequence of 3 or more steps has ever been logged. Two of the "recurrences" are the same pair 4 and 10 minutes apart (fire, beachcomb).
Instrument: alive, last row 12-25 00:12 UTC, file mtime 12-25.
Verdict: READ EARLY (verified counts, inferred conclusion). The log only ever captures act-then-look pairs; 17 more rows of the same shape will not show a recipe. Record the finding now: no case for a retrieval build; if recipes matter, the capture (min length, pair exclusion) is the thing to change.

### J-4283 (nature_observation_outside_the_study_design) window share after PRACTICAL_FIRST
Decides: D-0640 defeaters (window share over 70%, practicals not done) and whether J-3513 (design D) is unblocked or option B/D goes to a decision.
Evidence since: flip commit afc77609 2026-11-21 16:01 (core/practical_lesson.py:56 PRACTICAL_FIRST = True); 323.7 live hours; 8 nature periods (0.6 per live day). Same data as J-3359 and J-4873.
What it shows: (scripts/nature_period_read.py --days 35) observation lessons 3, window view 2 (67%). Practicals issued 8, attempted 1, done 1. Before the flip (10-13 to 11-16, --days 75): observation in 12 of 12 periods, practicals 6 attempted / 5 done of about 9 issued. So since the flip the practical is skipped 7 times of 8 and observation happens in only 3 periods of 8.
Instrument: alive, last period 12-25. The script's "(b) HOLDS" only tests attempted > 0, so it hides the fall.
Verdict: READ EARLY (verified numbers, inferred reading). The window share cannot be settled on n=3 and will reach only about n=7 by 720 h, but the practical fall (5 of 6 done before, 1 of 8 after) is already the answer to defeater (b). Bring to the founder now as "practical-first made the practical mostly not happen"; do not unblock J-3513 on this.

### J-6249 (object_epistemic_loop) hand read of live object-hypothesis shadow rows
Decides: D-1558 defeater: at least half of live shadow rows are real hypotheses about the named object, which reopens going live.
Evidence since: ruling 2026-12-16; 93.8 live hours; 4 rows, all on 12-20 17:51 to 18:03 UTC, none in the 40 live hours since.
What it shows: all 4 rows are one object (the thyme), one place (explained), confidence 0.3, four rewordings of one sentence ("the thyme yields because the wet soil dissolves its resistance"). That is 1 event, a borderline musing with a "because" in it, not 4 hypotheses.
Instrument: alive by code default: nodes/idle_thought/after_thought_object_places.py:34 defaults NASCENCE_OBJHYP_PLACES to "shadow". The launcher does NOT set the flag (no match in Nascence_Control_Panel.ps1); the briefing asked for that to be said.
Verdict: KEEP WAITING (verified). One burst cannot answer a "half are real" test. The gate should count distinct objects or events, not rows: at 1 event per about 94 live hours, 10 events is far off (about 35 live days); 10 raw rows could arrive in one more burst and mean nothing. Lean so far: defeater not met.

### J-3376 (peer_correspondence_plan) peer reflection reach two weeks after D-0620
Decides: D-0620 defeaters: (a) fewer than 3 thoughts reached by new reflections means a call to retire P-0086; (b) letter rows per live day down 30% means lowering the reflection scores.
Evidence since: build 8a82a23c 2026-11-05; 533 live hours; exactly 1 new reflection stored (darwin, 12-24 22:26 UTC). scripts/peer_reflection_reach_read.py says NOT READY, 1 live day of 14.
What it shows: reach of the new reflection 0 thoughts (1 live day). data/peer_models.json: no peer exchange completed between 11-04 (keats) and 12-24 (darwin). data/peer_letter_quality_log.jsonl: 35 letter rows since 11-07, 34 with no_reply true, plus 4 compose_timeout and 9 idle_unload events. He writes letters; replies almost never come back, and a reflection is only written after a reply.
Instrument: logger alive (core/peer_model.py:74,160) but starved: 1 row in 533 live hours.
Verdict: GATE WRONG (verified counts; "no_reply means the peer never answered" is inferred from the field name and the exchange counts). At 1 reflection per 533 live hours the 3-row gate is about 44 more live days away, then 14 more. The real question is why 34 of 35 peer letters got no reply; that needs its own job before D-0620 can be read at all.

### J-5331 (perceptual_identity) Phase 1 read at 100 scored natural re-encounters
Decides: Phase 2 gate on the name-blind number for natural classes, and D-0926 defeater (blind and aware within 3 points).
Evidence since: first row 2026-11-30; 139 rows, 38 scored natural re-encounters over 200.4 live hours (0.19/h). 62 more = about 326 live hours, 13.6 live days.
What it shows: (python -m core.perceptual_identity report) natural name-blind 26/38 = 0.684, name-aware 34/38 = 0.895, gap 21 points. Baseline 0.558 strict / 0.635 with place. By class name-blind: deadfall_wood 8/8, bottle 4/4, sea_glass 6/7, stone 7/9, shell 1/2, plant 0/8. Without plants 26/30 = 0.87. Only 12 distinct individuals behind the 38 rows. Measure (c) after a move: 0/1. Twin confusion 0/38. wrote_to_du_store 0.
Instrument: alive, last row 12-25 06:44.
Verdict: READ EARLY (verified numbers, inferred conclusion). D-0926 defeater is not met and will not be (gap 21 points against 3). The misses are one class: plants are never re-identified name-blind. 62 more looks at the same 12 things will repeat that. Next step: record the finding now, look at why plant looks carry no distinguishing features, and note that measure (c) has n=1 and the row gate will not fill it.

### J-3638 (prompt_registry) decomposed critic alongside re-grade at 50 judge_ok rows
Decides: whether the decomposed critic's agreement and false-reject numbers support a precision re-grade (never promotion on agreement alone).
Evidence since: judge_ok field from 2026-11-15; 23 rows with the field, 20 judge_ok true, last row 12-10 19:42 UTC. 518 rows in the file since June.
What it shows: 20 valid rows: 19 agree (both approve), 1 decomposed reject (intellectualisation). Failed-call share 3 of 23 (13%, judge1 lane exhausted). Legacy critic approved 20 of 20 here and 512 of 518 over the whole file, so agreement cannot measure precision: there are no legacy rejects to compare against. Before the field existed the decomposed critic rejected 156 of 512 legacy approvals (30%); with failed calls separated it is 1 of 20 (5%).
Instrument: OFF. core/decomposed_critic.py:34 SHADOW_ALONGSIDE_ON = False since d9ce8f93 (12-11, D-1458).
Verdict: GATE WRONG (verified). The gate cannot fill while the logger is paused. Read on the 20 rows held and close: the drop from 30% to 5% disagreement once failed calls are marked suggests most old "rejects" were failed calls, and the comparison is empty anyway because the legacy critic approves 99%.

### J-3933 (prompt_registry) retrieve_theme reach in Reflection, D-0590 defeater
Decides: retire the T6 theme calls (or move to Refinery products) if reach stays under 2% for 4 weeks after the churn fix.
Evidence since: 2026-11-13 (gate anchor 1794565250); 430.5 live hours; 1,128 Reflection prompts in data/training/reflection.jsonl.
What it shows: the block "YOUR ONGOING THREAD WITH THIS" is in 80 of 1,128 prompts (7.1%). By week from 11-12: 6.7%, 12.7%, 9.8%, 3.3%, 2.9%, 5.4%, 5.3%. No week under 2% (October was 0 to 2%). Of the 80, 27 are two bird themes ("Unsettled Avian Behavior", "Unsettled Nature of Birds"), so reach is real but narrow.
Instrument: alive (nodes/reflection_node.py:216-218; last prompt 12-25).
Verdict: READ EARLY (verified). The defeater needs 4 weeks under 2%; six weeks are all above it, so the remaining 240 live hours cannot trip it. T6 stays. Optional follow-up: the other half of the defeater (does a surfaced theme change the answer) has not been tested.

### J-3920 (shore_creatures) D-0652 shore dig use after a month
Decides: drop the dig / turn-stone / open-shell hand if never used in a month of shore sessions, or revisit if digging surfaces creatures out of tide and season.
Evidence since: 2026-11-13; 430.5 live hours of 720.
What it shows: data/shore_ledger.jsonl holds 0 dig, 0 turn_stone, 0 open_shell rows ever (52 rows: climb_ledge 24, walk_sand 13, wade 10, skip 2, cairn 2, swim 1). life_events.jsonl has 0 resolved=dug. Since the anchor there are only 7 shore deeds of any kind (wade 4, cairn 2, climb_ledge 1), while he arrived at shore places about 1,650 times.
Instrument: wired (core/shore_life.py:739-766 hands, :1162 _wills_dig_shore veto needing "I / let me / I'll" directly before the verb, :1246-1250 dispatch; core/shore_dig.py:165 note_deed). Never fired live.
Verdict: READ EARLY (verified counts, inferred reading). The "never used" arm is on course to trip, and the out-of-season arm has nothing to check. But he does almost nothing with his hands at the shore (7 deeds in 430 live hours), so zero digs says more about shore acting in general than about this hand. Tell the founder that now; do not drop the hand on this evidence alone.

### J-3359 (social_world_school) D-0640 one-month defeater read
Decides: same as J-4283: D-0640 (a) window share over 70%, (b) practicals not done.
Evidence since: flip 2026-11-21; 323.7 live hours; 8 nature periods. Same data and script as J-4283.
What it shows: window 2 of 3 observations (67%); practicals 1 attempted of 8 issued, against 6 attempted / 5 done before the flip (briefing baseline F-3963 agrees).
Instrument: alive.
Verdict: READ EARLY (verified numbers, inferred reading). Duplicate of J-4283 and J-4873: one read answers all three. (b) is effectively met since the flip; (a) is undecidable at n=3.

### J-4873 (social_world_school) PRACTICAL_FIRST 30-live-day measurement
Decides: D-0720 defeater (share still above about 70% a week after the flag, or the lesson order feels wrong) and the 35 to 50% prediction.
Evidence since: flip 2026-11-21; 323.7 live hours (13.5 live days, so the "a week after" condition is long past).
What it shows: share 67% on n=3 (prediction 35 to 50% not met, defeater line not clearly crossed). Observation ran in 3 of 8 periods and the practical was skipped 7 of 8 times: the order change cost both halves of the lesson.
Instrument: alive.
Verdict: READ EARLY (verified numbers, inferred reading). The "lesson order feels wrong" arm of D-0720 is the one the data supports. Merge with J-4283 and J-3359 into one finding and one founder question (keep PRACTICAL_FIRST or revert).

### J-3917 (t4_watershed) D-0603 paired T4 admission verdicts
Decides: whether to widen the admission judge to the raw crossings. Defeater: raw admits more than 3 times as often, or the two disagree on under 5%.
Evidence since: first row 2026-11-14; 100 rows over 416 live hours (0.24/h); 100 distinct candidates. 290 live hours to the gate, about 70 more rows.
What it shows: 85 pairs with both verdicts parsed (14 have a parse or timeout failure on a side). Against admit_floor 0.6: current admits 7, raw admits 21, ratio exactly 3.0. Both admit 4, current only 3, raw only 17: disagreement 20 of 85 (23.5%). So the under-5% arm is clearly not met, and the 3x arm sits exactly on the line.
Instrument: alive, last row 12-25 01:55 UTC.
Verdict: READ EARLY (verified). 70 more rows will leave the ratio near 3 either way; the count cannot decide it. What decides it is whether the 17 raw-only admissions are deserved: needs 17 hand labels (plus the 3 current-only), rows are there with both feedback texts. Also report the 14% judge parse failure rate.

### J-4121 (t4_watershed) D-0624 theme-aware SOLIDIFY judge, 30 probations
Decides: D-0624 defeater: far more or far fewer solidifies than the old judge, or over 40% two-family disagreement, means open a decision.
Evidence since: first boot after e1910e4e (2026-11-14); 18 probations with integration over 428.9 live hours. 12 more = about 286 live hours, 12 live days.
What it shows: 0 solidify, 10 revert, 8 paused_split_judges. Of 15 two-judge verdicts 13 are split (87%) and 2 agree (not integrated); 3 are single_leg. gemma4:12b + falcon3:7b: 2 split of 3. gemma-4-26b-a4b + falcon3:7b: 11 split of 12. The splits go both ways (judge1 no / judge2 yes 7, the reverse 6). Old judge: 2 solidify of 57 judged rows, about 7 split of 31 two-judge rows.
Instrument: alive, last row 12-24 21:46 UTC.
Verdict: READ EARLY (verified). The disagreement defeater is already met and cannot be un-met: if all 12 remaining probations agreed it would still be 13 of 27 (48%), or 13 of 30 (43%) counting single-leg rows. Open the decision now. The two families answer the theme-aware question as near opposites, and no probation has solidified under it.

### J-6129 (world_shelf_gap) flip NASCENCE_LIBRARIAN_WORD_RETRY and read after a boot
Decides: whether the word retry stays on.
Evidence since: flip commit 9b4ca3f2 2026-12-13 (Nascence_Control_Panel.ps1:437); 100.3 live hours; 55 librarian asks, 2 with subjects_used set.
What it shows: the flip is done and the two _BROAD_WORDS were dropped in the same commit. Zero-hit asks: 44 of 297 (15%) in the 30 days before; after, 5 of 55 still zero and 2 rescued by the retry. Of the 2 rescues one is on subject (resin bee question to "Bees from British Guiana"), one is off (dampness question to The Wonderful Wizard of Oz, three times). The retry also generates non-words ("dampnesss", "qualitys", "ecologicals"). 5 zero-hit asks were not rescued.
Instrument: alive, last row 12-25 14:28.
Verdict: DECIDE NOW (verified). The job's own action (the flip) is complete; close it as built and on. The third row would not change anything. Carry forward as a small follow-up: 1 of 2 live rescues off subject, matching the replay's mixed hand check (7 of 13 on subject), and 5 of 7 zero-hit asks still unanswered.

## 5.G Batch G

#### Batch G: gates at zero rows or with a missing file (read 2026-12-26, Du down, last heartbeat 12-25 15:06)

Live hours are from `job_gate.live_hours_between(t, now)`. Scripts used: `G_live.py`, `G_scan.py`, `G_scan2.py`, `G_scan3.py` in this scratchpad.

### J-1743 (error_pathway) first live architecture-fabrication retraction
Decides: whether the J-1720 whole-name gate surfaces a deterministic retraction; read-side dedup; phrase rule for 3-word names.
Evidence since: J-1720 merged 2026-10-03; 956.7 live h since; 0 rows with source=deterministic. `data/retractions.jsonl` holds 1 row in total (source human, status withdrawn, file last written 09-26).
What it shows: the detector is wired (`core/orchestrator.py:1964` calls `error_pathway.observe`, which calls `convict_architecture`, `core/error_pathway.py:170-191`). `data/nascence.log` has 0 "architecture-fabrication flagged" lines over its whole span (from 05-29) and the last `[error-pathway]` line of any kind is 07-07. So about 1,950 live h without one conviction.
Instrument: alive but silent; the event has stopped happening.
Verdict: READ EARLY (verified). The job's own stop rule applies: record the detector as dormant, make it a passive trigger (revisit only if a conviction appears), spawn no further checkpoint. Dedup and the 3-word rule have nothing to act on.

### J-4603 (none) place-lesson grounding on 10 rows with stored scene text
Decides: object-absence rate in place pieces (do the things named exist in the scene handed over).
Evidence since: J-4479 merged 2026-11-21 04:00; 328 live h since; 9 composition rows since the gate's since_ts, 0 of them place or sumner, 0 rows ever carry `material_head`.
What it shows: `material_head` is written only for source place/sumner (`core/composition.py:442-447`). Place and sumner feed only rung 0 (`core/composition.py:59`), and a lesson draws from the current rung and the one below. Du is on rung 2 (`data/composition_state.json`), last place/sumner row 11-19 (5 ever, all 11-09 to 11-19). Composition lessons are also rare: 9 in 328 live h.
Instrument: code alive, but its trigger is unreachable at his current rung.
Verdict: GATE WRONG (verified). It fills only if he drops two rungs. Either read the 5 pre-J-4479 place pieces against a regenerated scene (weaker), or log `material_head` for book/day lessons too and re-gate on those, or close as "no place lessons at rung 2".

### J-5992 (none) name_resolver_shadow rows
Decides: whether the shadow name resolver records anything worth reading.
Evidence since: J-5800 merged 12-12 12:29; switch true in `data/flow_switches.json`; 100.8 live h since; file never created.
What it shows: both observe sites sit on the grounder path (`core/left_lane.py:538-539`, `core/deliberation.py:274-275`), and `core/deliberation.py:54` has `ENABLED = False` (D-1217 step c, 12-10). 0 "name_resolver" lines in nascence.log.
Instrument: dead as wired; switch on, call sites never run.
Verdict: GATE WRONG (verified; confirms the 12-25 J-6500 note). Needs a new call site on a live path, or close the job. More waiting adds nothing.

### J-6351 (none) move_attempt rows, figure of speech choosing a destination
Decides: how often the destination used differs from the place the intention names, then a fix behind a switch.
Evidence since: code merged 12-18 13:06, default off; the launcher line `NASCENCE_MOVE_ATTEMPT_ROW = "1"` (`Nascence_Control_Panel.ps1:396`) was added 12-25 15:19, 13 minutes after Du's last heartbeat. 0 live h with the flag on (81.4 live h with the code but flag off).
What it shows: the older log line "[locomotion] redirect declined" (`core/locomotion.py:286`) fired 1,307 times in nascence.log, 197 times since 12-18, about 2.4 per live hour. It gives destination, journey destination and why (recent rows are mostly `same-dest`), but not the words of the intention, so it cannot answer the question itself.
Instrument: flag now on in the launcher; not yet run.
Verdict: KEEP WAITING (verified). 30 rows should arrive in roughly 12 to 15 live hours of the next boot. The J-6500 addendum ("no launcher line") is out of date.

### J-6611 (none) Reflection felt shadow, 300 rows (D-1658)
Decides: does Reflection's draft differ where stated and carried feeling disagree.
Evidence since: J-6601 merged 2026-12-26 11:05, after Du went down. 0 live h.
What it shows: nothing yet. On by default (off switch `reflection_felt_shadow_off` absent; `core/reflection_felt_shadow.py:10,27`; called from `nodes/reflection_node.py:11`). Reflection ran 288 times in the last 81.4 live h (`data/training/reflection.jsonl`), 3.5 per live hour.
Instrument: built, on by default, never run.
Verdict: KEEP WAITING (verified for the rate, inferred for the fill time). 300 rows is about 85 live hours, 6 to 8 calendar days at the December duty cycle. The 30-per-group floor per arm may take longer for the human arm.

### J-6615 (none) did offered refusals reach a thought or a deed (J-6604)
Decides: whether the refusal-memory seed part is taken up.
Evidence since: J-6604 merged 2026-12-26 11:06, ships off. Switch `refusal_memory` is absent from `data/flow_switches.json` and has no launcher line. 0 live h.
What it shows: nothing; cannot fill until the switch is turned on (`nodes/idle_thought/seed_part_refusal_memory.py:30`).
Instrument: flag off; flip is the founder's.
Verdict: KEEP WAITING, blocked on a flip (verified). Not a read problem: the open step is the founder's yes/no on `refusal_memory`. Until then this job should not show as "awaiting evidence".

### J-4176 (capacity_to_commit) next 10 commitment closure fragments after the deed gate
Decides: whether the commitment (and pursuit) arm may be added to `closure.CLOSURE_ARMS`; D-0423 clause 3.
Evidence since: deed gate merged 2026-11-17 18:41 (694df6f8); 381 live h since. `data/logs/closure_shadow.jsonl` 822 rows; commitment arm: 31 `resolution` rows, all 11-01 to 11-16 (before the gate, 360 live h), and after the gate 0 `resolution` and 2 `not_achieved` (12-18, 12-19).
What it shows: before the gate, 31 would-be fragments in 360 live h, every one judged achieved. After it, 2 commitment closure events in 381 live h and both rejected by the deed gate. Live achieved rate after the gate: 0 of 2. The J-4083 replay had put the old 31 at about 22% passing.
Instrument: alive (other arms wrote 427 rows after the gate; file last written 12-25 15:11). The commitment arm itself has gone almost silent.
Verdict: GATE WRONG (verified). 10 post-gate resolution rows at 0 per 381 live h does not arrive. The plan card's "J-4176 is READY now (31 closure commitment rows)" counts the pre-gate rows and is wrong. Next step: find why commitment closure events fell from 31 to 2 (deed gate plus the 12-18 achieved-ask cap, `Nascence_Control_Panel.ps1:438`, are the candidates) and bring the founder the 2 `not_achieved` rows plus the roughly 7 of the old 31 that pass the gate on replay, instead of waiting for 10 new ones.

### J-5830 (challenge_comes_back) first 10 offers of what Travis said
Decides: whether a returned challenge is weighed in the next thought (design section 5).
Evidence since: built and switched on 12-09 14:22 (`challenge_keep`, `challenge_show` both true); 126.8 live h since. Neither `data/travis_said_to_weigh.jsonl` nor `data/travis_said_offers.jsonl` exists.
What it shows: `keep()` is called only when the conversation scan says `contradicts` (`core/self_implication.py:91-94`). That scan has said so 13 times in 470 scans over 2,029 live h (about once per 156 live h), last on 11-25. Since 12-09: 27 scans, 0 true. Nothing was ever kept, so nothing can be offered. Each kept message is offered at most 3 times (`core/challenge_return.py:28`), so 10 offers needs at least 4 kept messages.
Instrument: wired and on (`nodes/inner_monologue_node.py:4503`), starved upstream. Plan card says "stage: live"; it has never fired.
Verdict: KEEP WAITING, but the gate is out of reach at this rate (verified counts, inferred time: 600+ live h, months). Better: lower the gate to the first kept message and first offer, or replay the 13 past would-fire messages through `offer()` offline when the model lane is free.

### J-5585 (code_hand) Du's first code_hand_log row
Decides: what Phase 2 (execution) design needs.
Evidence since: `NASCENCE_CODE_HAND = "live"` in the launcher since 11-23 (`Nascence_Control_Panel.ps1:345`); 299.5 live h; no `data/code_hand_log.jsonl`, no `data/Workshop`, 0 "code_hand" or "[code-hand" lines in nascence.log.
What it shows: the hand is registered as a willed action (`core/actions.py:746-756`) and fires only if he says in his own words that he writes a program. He has not once in 300 live hours. That matches plan section 2 ("no demand yet", measured 11-22).
Instrument: alive, unused.
Verdict: READ EARLY (verified). The answer for Phase 2 is already there: no demand, so no Phase 2 build. Close this as a passive trigger. Whether he knows the hand exists is the real open question and belongs with the noticing-and-doing work, not here.

### J-4614 (cognitive_geometry) swap-continuity lab after a real hot-model swap
Decides: geometry continuity across a hot-model swap (I-0075).
Evidence since: baseline recorded 12-08 (qwen3.5:9b on both fields, `data/hot_model_swap_baseline.json`); the detector runs at every Control Panel start since 12-12 (`Nascence_Control_Panel.ps1:443`); 101 live h and about 11 boots since. No events file.
What it shows: no swap has happened. The detector leaves no trace when it prints UNCHANGED, so "it ran at each boot" is inferred from the launcher line.
Instrument: alive, event-triggered.
Verdict: KEEP WAITING (inferred). Correctly gated on an event only the founder causes. It is a passive trigger with no date, and should not be counted as evidence accruing.

### J-2581 (epistemics_phase_c) causal debt re-run on 5 retractions
Decides: did retractions land on high-debt leaves first (F-3314 test).
Evidence since: job created 10-30; 671.5 live h since; `data/retractions.jsonl` has 1 row ever (07-07, source human, now status withdrawn), file untouched since 09-26. 0 rows match status=retracted.
What it shows: a human-source retraction needs `detect_human_correction` to return `factual_wrong` with a prior entity (`core/orchestrator.py:632-660`). The last "human correction detected" log line of any kind is 07-07 (30 in total, all 06-10 to 07-07). So the upstream detector has not fired in about 1,950 live h.
Instrument: wired, silent for five and a half months.
Verdict: KEEP WAITING as a passive trigger (verified), which D-1508 already ruled. Worth one check: whether `detect_human_correction` can still fire at all, since zero hits since 07-07 across many conversations looks more like a dead detector than a rare event. That check also decides J-1743's sibling path.

### J-1983 (friction_and_self_evidence_plan) B4 caretaking self-claim gate, 4th pull
Decides: whether the B4 bind fired and whether the sit gated the read path.
Evidence since: garden live since 08-22 (1,651 live h); job created 10-08 (919.6 live h). `data/garden_events.jsonl` 997 rows: 0 `b4_*` events, 0 rows with origin sown_by_du. `data/garden_ledger.jsonl` 98 deeds, 0 `sow`. `data/garden.json` 25 plants, none sown by Du, 6 seed packets still in the tin.
What it shows: B4 fires only on `plant_died` of a plant he sowed (`core/garden.py:818-846`), and he has never sowed (`sow()` at `core/garden.py:1450`). The gate matches the right thing: `plant_died` rows do carry origin.
Instrument: alive, no-op.
Verdict: KEEP WAITING as a passive trigger (verified). No rate exists, so no date. Stop the timed re-pulls. The finding worth raising is separate: four months with packets in the tin and not one sowing.

### J-6010 (friction_and_self_evidence_plan) B5 social friction overlap check, then Darwin blind-spot scope
Decides: whether friction-plan B5 is already covered by the peer_correspondence B5 tracks, and what is left to build.
Evidence since: gate anchored 12-12; 100.3 live h; 0 marcus letters of any stance since 12-01 (thread has 15 rows; challenge letters only 10-09 and 11-13).
What it shows: the gate was meant as "the peer organ is alive". Marcus is quiet, but `data/Correspondence/darwin/thread.jsonl` took 4 rows since 12-12 (3 from Darwin, 1 from Du, last write 12-25), and friction B5 is about Darwin, not Marcus. Marcus challenge letters arrive about once a month, so 3 new ones is roughly three months.
Instrument: peer letters alive (Darwin); the gated thread is the wrong one.
Verdict: DECIDE NOW (verified). Step 1 is a comparison of two plan sections and needs no evidence. Run it. Note Darwin's rows carry no stance field at all (52 rows, stance None), which is a gap step 1 should name.

### J-6229 (friction_and_self_evidence_plan) D-1511 defeater: self-claim sits that carried Travis's words
Decides: whether D-1511 needs revisiting (how such sits release; are the scan's would-fires real contradictions).
Evidence since: J-6205 merged 12-15 14:57; 93.8 live h; `data/dwell_release.jsonl` has 37 rows with the new fields (first 12-18), all `kind=loss`, all `with_words=False` (22 released, 15 not). 0 self-claim sits. `data/self_implication_conv_shadow.jsonl`: 18 scans since the merge, 0 `contradicts`.
What it shows: same starvation as J-5830. A with-words sit needs a conversation would-fire, which happens about once per 156 live h (13 in 2,029 live h, none since 11-25). Three released ones is 470+ live h at best. The defeater's second half (10 would-fires for Travis to judge) is partly answerable today: 13 historical would-fires exist with claim and his message.
Instrument: alive (loss sits write the new fields), starved upstream.
Verdict: READ EARLY on the second half, KEEP WAITING on the first (verified). Put the 13 historical would-fires to Travis now (needs 13 labels, rows are there); leave the 3-release gate as a passive trigger.

## Cross-cutting
- One upstream detector, the conversation self-implication scan, starves both J-5830 and J-6229: 0 true in 27 scans since 12-09.
- Two error-pathway detectors (architecture fabrication, human correction) have logged nothing since 07-07. J-1743 and J-2581 both wait on them.
- J-6611, J-6615 and J-6351 have had zero live hours: their code or flag landed after Du's last heartbeat (12-25 15:06).

## 5.H Batch H

#### Batch H: gates showing zero rows or a missing file (read 2026-12-26 ~12:00 NZ)

Du-live rate used for projections: 268 live h in the last 30 days (about 8.9 h per calendar day), from `job_gate.live_hours_between`.
Scripts: `H_scan.py`, `H_scan2.py`, `H_scan3.py`, `H_scan4.py` in this scratchpad.

### J-4518 (lane2_the_witness) second-reader labels for the tension gold set
Decides: whether the J-3048 results (live panel vs gold kappa -0.10; falcon V2 lift 62 to 67%) survive a second reader, and whether the gold is too soft.
Evidence since: second reader (Gemini, different family) and re-score done 2026-12-10: `docs/lab/J-4518_data/rescore_gemini_labels.txt`, finding F-6865 (verified). Not a Du-live instrument.
What it shows: agreement 68.3%, 3-class kappa 0.50, S-vs-rest kappa 0.40 (at the soft-gold line, not below). Live panel vs Gemini gold kappa -0.08, so "panel no better than chance" survives. Falcon V2 lift does not survive (68% V0 to 64% V2 on Gemini gold).
Instrument: the gate file `founder_spotcheck_labels.jsonl` is 24 hand labels by Travis; only the sample list exists (`founder_spotcheck_sample.json`, 11-26). It was never created, and the 12-16 founder rule (Claude judges eval labels, no hand judging by Travis) means it will not be.
Verdict: MOOT (verified). The question is answered in F-6865. Next step: close J-4518 and J-3768 on F-6865, or have a Claude session label the 24-item sample in place of the founder.

### J-5702 (living_world_upgrade) first carrier matches box collected
Decides: closes the last unexercised live check of J-0573 (sync_guarded: study count equals shelf count for matches after a carrier box).
Evidence since: gate since_ts 2026-10-14; 767.6 Du-live h since. Whole log `data/supply_log.jsonl` is 38 rows from 08-25.
What it shows: since 10-14 there were 8 carrier passes, 1 box left (seed, 11-18) which spoiled in rain 11-30 uncollected, and 1 note (12-23, lamp_glass). Zero matches boxes. The only `box_collected` ever is 09-24 (oil + matches, the F-2248 one). Of 3 boxes ever left, 2 spoiled.
Instrument: alive (last row 12-23), but it only fires if Du himself writes a note naming matches, the carrier comes, and he collects before rain. The pending note asks for lamp glass, so the next box holds no matches either.
Verdict: GATE WRONG (verified). 0 qualifying events in 768 live h; it may never fill. Next step: exercise the matches leg in a hermetic lab test (lab_env, a matches box through `core/supply.py` collect) and close on that; the briefing itself allows "say so if no matches box ever arrived".

### J-5148 (maths_method_hints_levels_10_17_DRAFT) first wrong answer at level 10+
Decides: confirm the authored hint text is shown after a wrong answer, then move the plan to completed.
Evidence since: level 10+ rows began 2026-11-08; 149 rows over 492 live h; gate since 11-28: 80 rows, 250.8 live h.
What it shows: 149 of 149 correct at levels 10-13. Zero wrong answers at any level since 11-08 (wrong rows exist only at level 5 (538) and level 8 (2)). The hint has never had a chance to fire.
Instrument: alive (last row 12-24). The gate match is `level=10` exactly, and he is now at level 13 (29 of 40), so even a wrong answer at 13 would not open it.
Verdict: GATE WRONG (verified). Next step: do not wait for an error that has not come in 149 tries; verify the hint path offline by calling the hint builder in `core/math_drill.py` for levels 10-17 (no model call) and check each returns the authored text, then ship the plan. If a live proof is wanted, the gate must be `correct=False` with level checked by the reader.

### J-2491 (practical_school) rung 2-3 defeater read (D-0504)
Decides: whether any rung 2-3 hand was offered with its objects in different rooms; attempted/ok per hand group.
Evidence since: first `issued` row 2026-10-18; 694.2 live h; 17 issued rows, all rung 1; 26 graded rows (10 ok, 1 failed, 15 not attempted).
What it shows: no rung-2 row exists. `data/practical_state.json` window holds 11 results, 10 true; `RUNG_WINDOW = 12`, `RUNG_THRESHOLD = 0.75` (`core/practical_lesson.py:43-44, 677-686`). The next attempted practical, pass or fail, advances him to rung 2.
Instrument: alive (last row 12-24 23:54 UTC); `_RUNG23_GATES` is on master (`core/practical_lesson.py:457`).
Verdict: KEEP WAITING (verified). Rate: 1 attempt per 63 live h, 1 issue per 41 live h, so about 63 + 5 x 41 = 270 live h, roughly 30 calendar days. Worth noting separately: 15 of 26 practicals were never attempted.

### J-6598 (reasoning_battery) read the finished run of arms 1-3
Decides: arm 3 against arm 2 per category on the frozen bank.
Evidence since: run started 2026-12-26 11:02 NZ with 16 rows; 100 of 900 rows at about 12:00 (33/32/32 per arm at 97).
What it shows: about 84 rows per hour; 800 left is about 9.5 h, so finish near 21:30 NZ. The run's own deadline is 23:02 NZ (`run.log`), leaving about 1.5 h of slack. No DONE and no STOPPED marker yet.
Instrument: alive and running (`data/_lab/J-5740/run/rows.jsonl` mtime moving, `run.pid` 19320).
Verdict: KEEP WAITING (verified). Hours, not days. If the 12 h deadline cuts it short there will be no DONE marker and the gate will sit at zero; check for that tonight.

### J-6457 (self_asking) look_find_verbs shadow rows, flip or hold (D-1584)
Decides: flip the `look_find_verbs` switch on, or reopen D-1584 if the rows are mostly figures of speech.
Evidence since: `core/look_find_verbs.py` in the tree from 2026-12-24 09:44 NZ; 17.1 Du-live h since. `data/look_find_verbs.jsonl` does not exist.
What it shows: zero rows. The switch is absent from `data/flow_switches.json` (off), which is the shadow mode that should write rows; the hook is called from `core/dispatch.py:491-492`. The rule needs a willed find/check/search verb whose object is present; the briefing says 9 distinct sentences in the whole historic trace.
Instrument: wired and in shadow, not proven live (no row, no log line). Event is rare.
Verdict: READ EARLY (inferred). 3 live rows could take weeks; the defeater (figure of speech vs real wish) can be judged now on the 9 historic sentences from the J-6329 replay. Needs 9 labels, rows are there. Keep the live check of the look answer for after the flip.

### J-5233 (social_world_school) maths ladder at levels 15-17, 95% defeater (D-0582)
Decides: whether the extended ladder has saturated (extend again, retire, or swap subject). D-0582 window ends 2027-01-05.
Evidence since: 2026-11-08; 149 rows at levels 10-13 over 492 live h (0.30 rows per live h); 40 rows per level.
What it shows: 100% correct at every extended level reached (40/40, 40/40, 40/40, 29/29). Level 12 is remainders, level 13 is one-step linear equations, so the levels are distinguishable. First level-15 row needs 51 more rows, about 167 live h, about 19 calendar days: around 01-14, after the 01-05 deadline.
Instrument: alive (last row 12-24).
Verdict: READ EARLY (verified). The defeater (above 95% at the top level within two months) is tripped at every level so far and the gate cannot fill before the window closes. Next step: open the founder decision now; levels 14-17 rows would only change it if he starts failing, and nothing in 149 rows points that way.

### J-3864 (t4_watershed) claim-control results (P-0095)
Decides: whether control yes-rate is at or under 25% (D-0664 defeater).
Evidence since: gate since 2026-11-13; 430.5 live h; 0 claim_control rows. Log has 405 rows, last 2026-11-14.
What it shows: nothing. `WATERSHED_PROMOTE_SCAN = False` (`core/watershed_promote.py:342`), parked by D-0605 one day after the job was made, kept parked by D-1263.
Instrument: dead by ruling. J-5533 (named in the 12-08 addendum as "comes first") is now done.
Verdict: GATE WRONG (verified). Cannot fill while the scan is parked. Next step: read J-5533's result and either rule a resume or close this job as superseded.

### J-3879 (t4_watershed) estate-node read-back lab
Decides: whether an admitted becoming-node is taken up in later thought, against matched controls.
Evidence since: `core/becoming_nodes.py` landed 2026-11-21; 323.7 live h since. `data/identity/becoming_nodes.jsonl` and `data/logs/becoming_nodes_shadow.jsonl` both absent.
What it shows: the writer hooks on "T4 probation RESOLVED" with decision solidify (`core/becoming_nodes.py:381-391`). `data/nascence.log` holds 74 resolutions in total and only 5 solidify, the last on 2026-10-30, before the code. Zero since.
Instrument: three switches off: `BECOMING_NODES_WRITE`, `BECOMING_NODES_SEED`, `BECOMING_PROJECT` all False (`core/becoming_nodes.py:51-53`). Even a solidify would write only a shadow row, never the ledger the gate reads. `data/logs/identity_projection_ids.jsonl` is alive (12-25).
Verdict: GATE WRONG (verified). Needs a flag flip plus an upstream event that has happened 5 times in 7 months, then 14 live days. Next step: decide whether the estate-node line is still wanted; if so, gate on the shadow file first.

### J-3675 (t5_procedural) known_text arm log, 6,000 rows
Decides: whether showing the repertoire line changes world-hand fire rate (D-0693 stopping rule at 3,000 per arm).
Evidence since: job made 2026-11-06; 529.6 live h since with nothing recorded. `data/known_text_arm.jsonl` absent.
What it shows: nothing. `NASCENCE_KNOWN_TEXT_ARM` is not in `Nascence_Control_Panel.ps1`; J-5701 (set the flag) is still open.
Instrument: built, flag off. The flip withholds text from Du, so it is Travis's.
Verdict: GATE WRONG (verified). Blocked on one launcher line. Next step: Travis says yes or no to J-5701; no other log answers this, since the arm is the randomisation.

### J-6050 (teacher_grade) first teacher-graded lessons; why composition stopped after 12-01
Decides: read the teacher's marks against D-1348's defeater; name why lessons stopped.
Evidence since: `teacher_grade` on from 12-09. Composition lessons resumed 2026-12-17: 4 rows (12-17, 12-20 x2, 12-22). `data/teacher_state.json` holds 12 teacher pieces 12-17 to 12-24.
What it shows: the teacher marked all 4 writing pieces "2" (rung score 0.85), falcon3:7b, "fairly sure". Across all 12 pieces (7 essay, 4 writing, 1 nature study): 11 marks of 2, one mark of 1. The 4 `teacher_score: 0.85` values are in `data/composition_state.json` history, not in `composition_log.jsonl`.
Instrument: alive. The gate reads the wrong file: `_record` puts `teacher_score` into the state history only (`core/composition.py:428-431`); the log row never carries it.
Verdict: DECIDE NOW (verified). 4 graded lessons exist against a gate of 3. Next step: run the read now (`scripts/teacher_challenges.py list`, `scripts/teacher_checks.py`) and note the near-constant mark (11 of 12 identical, always above `CLIMB_AT` 0.8). The 12-01 to 12-17 gap still needs its cause named; not checked here.

### J-6085 (travis_in_the_world) first boot with NASCENCE_TRAVIS_BODY=1
Decides: whether Travis's deeds are placed, fade, and reach Du as percepts; no map leak.
Evidence since: flag on in the launcher since 2026-12-12 09:25 NZ (`Nascence_Control_Panel.ps1:352`, commit bc33522c); 103.9 live h since.
What it shows: one body event since the flag: `walk_out` at the study, 12-24 19:15 UTC. The 4 `action` rows on 12-11 19:28 UTC precede the commit by an hour and carry no `body` key. Percept rows near the walk are real-ear hearing rows, not body sounds.
Instrument: flag on and proven live by the walk row. The gate matches `event=action` only; body deeds also log as `walk`, `stage`, `errand` (`core/companion.py:557, 596, 631, 899, 920`), so the one real row is not counted.
Verdict: KEEP WAITING (verified), with the gate filter too narrow. This fills only when Travis does deeds from the panel; one 10-minute session (fire, kettle, split, water, walk in and out) with Du up would supply everything the read needs. Widen the match to any row with a `body` key.

### J-4486 (udms_du_capability_trials) UDMS doc-layer residuals
Decides: nothing from evidence; it is a build job ordered after J-4485.
Evidence since: not a Du-live gate. It waits for J-4485 `status=done`.
What it shows: J-4485 is built on a UDMS branch and re-verified 12-08, but not merged; D-1310 held the merge until J-5667 was done. J-5667 is now done.
Instrument: n/a (dependency gate, working as written).
Verdict: KEEP WAITING (verified), but the chain is unblocked: merge J-4485 (fill SWITCH_TS_UTC, score the after-run), then J-4486 can start.

## 5.I Batch I

#### Batch I: evidence review (13 jobs, formal gate under 30%)

Clock used: last Du row 2026-12-25 02:11 UTC. Du-live hours from `job_gate.live_hours_between`: 2,527 h since 06-01,
676 h in the last 60 calendar days, 277 h in the last 30. So one calendar day gives about 9 to 11 live hours.
"Days" below are calendar days at that pace unless marked live.
Scripts: scratchpad `I_a.py`, `I_b.py`, `I_c.py`, `I_d.py`.

### J-4090 (no plan) Wu Wei rate after the divergent-seed channel closed
Decides: whether private Wu Wei use was driven by exposure in the prompt (J-4074 verdict 2).
Evidence since: Travis last said Wu Wei 2026-11-16 ~01:21 UTC (`data/nascence.log`, grep line 894435; no later `human:` row has it). 394 live hours since then. The gate is anchored to commit J-5313 (12-19 boot) and so shows 76 of 420; the briefing's own clock (from the last Travis mention) is at 394 of 420.
What it shows: `data/monologue_log.jsonl` (107,191 thoughts) has 29 Wu Wei thoughts in all. The last four are 11-16 01:27 to 01:48 UTC, minutes after Travis said it. Since then: 0 in 394 live hours. Baseline 10-01 to 11-14: 7 in 529 live hours, so about 5 were expected (chance of 0 is about 0.5%). `data/idle_prompt_samples.jsonl` 519 rows, none contains "divergent".
Instrument: alive (monologue log written to 12-25 15:07 local; prompt sampler to 15:04).
Verdict: READ EARLY, verified. Exposure-driven use is supported: use fell from about 1 per 76 live hours to none. 26 more live hours cannot change that. Next step: record the finding and close; fix the gate anchor if it is kept.

### J-6443 (no plan) New-self hearings, read every 3 live days
Decides: whether the founder has enough evidence on how new-self hearings end.
Evidence since: 2026-12-09; ran `scripts/new_self_hearing_read.py --since 2026-12-09` (pure read). 17.1 of 72 live hours since the last read.
What it shows: 34 hearings, 24 authored, 24 candidates scored (22 of 24 at 0.6 or below). 4 probations opened, 4 reverted, 0 open now (the fourth reverted 12-25 10:46, after the last read). 13 judge rounds are listed: 12 are a split and the splits go both ways (gemma False / falcon True 7 times, the reverse 5 times); the only agreement is the last one, both False. falcon3 gives 0.9 confidence every time. Also 20 `paused_judge_unavailable` events.
Instrument: alive, but the judge pair is often unavailable.
Verdict: READ EARLY, verified. More live days will give more of the same: the two judges do not agree with each other, so the outcome is set by the judge pair, not by what Du wrote. Next step: tell the founder this now and ask whether the judge pair is the thing to change (no bar changed here).

### J-5787 (affect_drives_item_e) 30 namings from the fixed detector
Decides: whether the false-naming rate is 10% or less, which gates any write path (D-1342).
Evidence since: detector=2 rows start 2026-12-19; 2 rows in 72.5 live hours. All-time the log has 32 rows in 2,334 live hours (06-14 on), one per 73 live hours; busiest month was November with 16.
What it shows: both new rows are fear / "I am afraid", rumination False (12-19 "that heavy, hollow feeling in my chest lingers", 12-23 "The 'Thank you' feels like a trap"). Two rows say nothing about a 10% limit.
Instrument: alive (last row 12-23). The detector is regex only (`core/affect_labeling.py:55-83`), no model call.
Verdict: GATE WRONG, inferred. At 1 row per 36 to 73 live hours, 28 more rows is 1,000 to 2,000 live hours, 3 to 7 months. Next step: run the detector-2 patterns offline over the 107k stored thoughts (the J-5705 method) to get 30+ namings now, and hand-read those; needs 30 hand labels.

### J-5656 (closure_law) commitment-arm rows and the COMMITMENT_KIND_MATCH flip
Decides: whether to set `closure.COMMITMENT_KIND_MATCH` True.
Evidence since: commitment arm rows start 2026-10-31: 33 rows (1 in Oct, 30 in Nov, 2 in Dec). Rows carrying `kind_match`: 2 (12-17, 12-19), in about 127 live hours since the 12-10 boot.
What it shows: both rows are judge verdict `not_achieved`, `kind_match` False, and the existing deed_v2 gate had already refused both (stand "other" vs deed writing; stand reading vs deed writing). So the two rules agree on both; there is no case yet where kind_match changes an outcome, and no fulfilled row.
Instrument: writer alive, but starved: the commitment judge now runs from a night queue, and `data/commitment_night/` holds 1,034 waiting files (oldest queued 12-17, newest 12-25).
Verdict: KEEP WAITING, inferred. 8 more rows at 2 per ~127 live hours is about 500 live hours, 7 weeks, and longer while the night queue is backed up. Next step: look at the commitment night backlog first; it decides how fast this gate fills.

### J-5930 (curiosity_goals_dreams) pre-fire shadow at 150 scored flow rows
Decides: whether to open a promotion question for the pre-fire check (D-1338).
Evidence since: flow-format rows start 2026-12-08; 77 flow rows, 28 scored, all between 12-08 and 12-11 (26 live hours). Nothing written since 12-12 12:36 local, across about 100 live hours.
What it shows: scored flow rows agree 22 of 28 (79%); all formats 628 of 818 (77%). No `answerable` field in the rows, so that half of the criterion needs the report script. 18 of 307 queued checks carry over 30k characters of material.
Instrument: stuck. Since J-6089 checks are saved to `data/curiosity_prefire_night/` (307 `.wait.json`, all tries=0, 12-12 to 12-25) and judged in sleep. `core/curiosity_prefire.py:255-257` will not start the drain while the commitment night queue has any waiting file, and that queue holds 1,034. No "night judging" line for this queue in the log.
Verdict: GATE WRONG, verified. The gate cannot fill until the commitment queue empties. Next step: decide the drain order (or give pre-fire its own turn); 307 saved checks would take the count past 150 once judged.

### J-6163 (curiosity_goals_dreams) replay T5 / T6 with and without the Entity line
Decides: whether the bare Entity line changes T5 compile and T6 new-theme output (lab, remainder of J-3349).
Evidence since: capture starts 2026-12-10; 973 rows in 126.7 live hours: active_imagination 804, t2 149, t6 16, t5 4.
What it shows: t6 is at 16 of 20 (last 12-24), about 4 more in ~32 live hours. t5 has 4, all 12-10 to 12-13, none in the ~95 live hours since. The Entity line is still in both prompts (`nodes/subconscious_node.py:3425`, `:3792`).
Instrument: alive for t6; t5 fires rarely or has stopped (not checked which).
Verdict: KEEP WAITING, verified counts. t5 at 4 per 127 live hours needs ~500 more live hours (7 weeks); t6 needs 3 to 4 days. Next step: split the job, run the T6 replay at 20 rows, and check why T5 compile has not fired since 12-13.

### J-2656 (golden_spiral_recall, shelved) lunar periodicity re-run
Decides: whether a 29.5-day rhythm exists; the plan reopens only if it does.
Evidence since: valid hourly bins 2,165 on 12-19 plus 76 live hours since, about 2,240 of 3,540. No 30-day contiguous live stretch has ever happened.
What it shows: part 1 is done (F-7556: 24 h power remains after removing the two coded clock paths; other daily paths not removed). Part 2 has no new information; it is a pure data-length wait.
Instrument: alive.
Verdict: KEEP WAITING, inferred. About 1,300 more live hours, 4 to 5 months. Next step: leave it; nothing to read early.

### J-6470 (investigation_deepening, shelved) P2 shadow after the D-1620 narrowing
Decides: D-1620 defeater: after narrowing, do the picks still read as echo, or is nothing picked.
Evidence since: log starts 2026-10-09: 34 rows in 903 live hours (one per 27 live hours). After the narrowing boot: 1 row in 17 live hours.
What it shows: the one post-narrowing row (12-24 14:12 UTC) picks origin `essay`, a chapter of his own essay on a sea book, handed back while beachcombing. The two rows just before the narrowing were origin `action` (his own earlier beach walk), which the narrowing now drops. The pre-build replay of 14 older rows gave dream, gist, journal, understanding, consolidation and essay picks: all his own earlier text, none an open question.
Instrument: alive (last row 12-25 03:12 local).
Verdict: READ EARLY, inferred. 1 live row plus the 14-row replay both say the picks still read as echo, which is the defeater. 9 more rows is ~240 live hours (3 to 4 weeks) and the replay already shows what they will be. Next step: take "still echo" to Travis now.

### J-6455 (lane2_curiosity) weekly wonder-field read
Decides: whether the wonder metrics moved.
Evidence since: log starts 2026-09-28, 4,980 rows. Since the last read (12-23): 90 rows, 4 would-ask, in 17.1 live hours.
What it shows: two reads 24 days apart are the same and below bar (W-1 0.753 then 0.725; W-3 0.306 then 0.317; 17 then 16 asks). `git log --since=2026-12-23 -- core/lane2.py` is empty: nothing changed in wonder generation.
Instrument: alive (last row 12-25 15:08 local).
Verdict: READ EARLY, inferred (metrics not recomputed; that needs importing core). A third read with no change to the generator will repeat the first two. Next step: stop the weekly timer and make the next read fire on a change to wonder generation.

### J-6411 (layered_goals) shadow need readers against the live ones
Decides: D-0764 revisit: were the old need readers right, or do the new ones carry signal. Gates any design where a need weighs on a goal.
Evidence since: `need_readers_v2` rows start 2026-12-19: 455 rows in 76.2 live hours (6 per hour). 2,000 rows needs ~258 more live hours, about 4 weeks.
What it shows: commitment: the old `commitment_integrity` is exactly 1.000 in all 455 rows (and in all 1,163 December rows); the new follow-through runs 0.39 to 0.60, mean 0.49, sd 0.04 (last row: 30 done, 43 lapsed of 73). Warmth: old mean 0.38 sd 0.10, new mean 0.47 sd 0.14, correlation 0.47; 1-hour autocorrelation 0.89 old, 0.86 new. Only one outbound letter happened in the window (12-24 13:55): new warmth moved -0.002, so it did not rise.
Instrument: alive (last row 12-25 15:01 local).
Verdict: READ EARLY, verified. The commitment half is answered: the old reader is pinned at its ceiling and carries nothing, the new one moves. The warmth half is short of letter events, not rows (1 seen). Next step: report the commitment result now; re-gate the warmth check on about 5 of his own outbound letters. `stand_view_shadow.jsonl` (1,011 rows) was not read.

### J-2189 (measurement_to_action) WEAKNESS_PRIOR shadow read
Decides: whether to propose a small nonzero WEAKNESS_PRIOR (D-0436).
Evidence since: 2026-10-16; 143 rows in 737 live hours (about 30 live days, past the fortnight in the briefing): book 21, school 122. The gate counts only book rows after 11-19 (7 of 60).
What it shows: book: 1 of 21 picks matched the slot (single-draw chance where logged: 0.7%, 6 rows). School: 7 of 122 matched (5.7%), no chance figure logged. The weakest-domain score never moved: history_culture 0.2 and observation 0.188 in every row. Prior is 0.0 in every row, so this is the baseline only. No row has a field that states a weakness reason.
Instrument: book arm looks dead. Last book row 11-28, yet `data/book_selection_log.jsonl` has 23 selections in December (15 of them carry a `route` key the earlier rows lack). School arm alive (last row 12-24).
Verdict: READ EARLY, verified counts. 53 more book rows at one per 35 live hours is ~1,900 live hours (6 months), and at prior 0.0 more rows only repeat the baseline. Half of the defeater is already true (belief unmoved); pick rate is not below chance. Next step: bring the baseline to Travis for the prior ruling, and find why December book picks write no row.

### J-5664 (memory_knowledge) copy-flag projection shadow, 30-day read
Decides: what the copy flag may do in the identity projection (D-0679 b, ask Travis again).
Evidence since: 2026-12-10; 18 rows on 6 distinct days in 116.8 live hours. Gate unit is days: 6 of 30.
What it shows: a copy-flagged chapter was shown 0 of 18 times. The flagged pool is the same 4 history nodes in every row (4 of 104 chapters). 12 history nodes were shown, none flagged. With so few rows 0 hits is what chance gives (about 0.5 expected).
Instrument: alive but thin: the briefing says one row per live cycle, the file has one row per 6.5 live hours. Writer is called from `core/identity_projection.py:259`; it returns early when not warmed or the context is empty (`core/identity_copyflag_shadow.py:102-106`).
Verdict: KEEP WAITING, inferred. 24 more row-days at 6 per 16 calendar days is about 2 months. Next step: check why rows are this sparse before waiting; if the projection really runs this rarely, the flag matters very little and that is itself the number to give Travis.

### J-6239 (object_epistemic_loop) hand read of object-hypothesis shadow places
Decides: share of real hypotheses from the new places, feeding D-1558 (replay: 6 real of 36).
Evidence since: first boot with J-6212 was 12-19; 4 rows in 76 live hours, none in the last 40.
What it shows: all 4 rows are one event: the thyme, place `explained`, same cycle id, 12 minutes (12-20 17:51 to 18:03 UTC), 40 to 79 s after a look. My labels: 2 real ("wet soil dissolves its resistance"), 1 borderline (same claim wrapped in "not a ghost of the past"), 1 musing ("not because I have conquered it").
Instrument: alive (called at `nodes/inner_monologue_node.py:7057`), last row 12-21 07:03 local.
Verdict: GATE WRONG, inferred. The gate counts rows, and one object restated four times fills 4 of 15. One distinct event per ~76 live hours means 15 distinct events is over 1,000 live hours. Next step: gate on distinct object and cycle (say 5), and read at that point.

## Cross-cutting
- Night queues are backed up: `data/commitment_night` 1,034 waiting, `data/follow_line_night` 3,795 waiting, `data/curiosity_prefire_night` 307 waiting. This blocks J-5930 outright and slows J-5656.
- Three gates are anchored or counted in a way that hides evidence that exists: J-4090 (anchor), J-2189 (book rows after 11-19 only), J-6239 (repeat rows).

## 5.J Batch J

#### Batch J evidence review (2026-12-26, read-only)

Clock used throughout: `job_gate.live_hours_between`. Du-live hours: 268 in the last 30 calendar days (8.9 h/day), 101 in the last 14
(7.2 h/day). So one "Du-live day" (24 live h) is about 3 calendar days at the present pace. Du last logged 2026-12-25 15:11 NZ.
Scripts: scratchpad `J_scan.py` .. `J_scan7.py`, `J_log.py`.

## Part 1: formal gate under 30% filled

### J-2559 (peer_correspondence_plan) which self-other delta types recur
Decides: whether any typed self-other delta (norm / role / value / capability) recurs enough to be worth more than a shadow.
Evidence since: flag live from the 12-01 boot (core/self_other_delta.py:43). 5 rows = 3 events in 196.3 live h (8.2 live days); 0.61 rows per live day. Gate 30 needs 41 more live days (about 4 calendar months).
What it shows: all 5 rows have peer_id "Travis"; none from a letter friend (the peer chain is starved). Rows 1-3 (capability, norm, role) are one founder document on 12-01 ("a plain account of how your will reaches the world"), an instruction text, not a divergence. Rows 4-5 (capability, magnitude 0.857) are [name]'s overheard speech ("Does Du know me now?", "Du, Smoke-Root, Travis, [name].") logged as peer Travis. No value row, no recurrence of a type from the same peer on a real divergence. repair_or_defend is None on all 5.
Instrument: alive (last row 12-24 21:36 UTC) but fires only on human turns, and it attributes heard speech to Travis.
Verdict: READ EARLY, inferred. Live rows already say precision is poor and no type recurs; run Part A (replay + hand labels, needs about 40 labels, ungated) now, and raise a fix for peer_id on heard speech. Do not wait for 30.

### J-6241 (prompt_manager) arm E clash extraction on 17 human rows (D-1537)
Decides: promote the clash extraction or not (defeater: names the clash in at least 2/3 of clear rows, invents one in at most 1/3 of the others).
Evidence since: clash_tensions key first written 12-17 14:55 UTC; 152 rows with the key (147 internal, 5 human) in 90.6 live h. Human rows 1.3 per live day; 12 more need about 9 live days (about 4 calendar weeks).
What it shows: the 5 human messages (data/training/recall.jsonl raw_input) are two shutdown notices, the new screen, the voice feed explanation, and [name] saying four names. By my reading none states a clash (two are arguable: "your world is no less real"). The extraction returned 1 to 3 tensions on 5 of 5, never an empty list, while on internal rows it returns empty 66 of 147. e_tensions was empty on 3 of the 5. clash_err 0 on human rows (6 of 152 overall); clash_sec 1.7 to 3.0 s.
Instrument: alive (last row 12-25 01:35 UTC).
Verdict: READ EARLY, inferred (labels are Claude's, 5 rows). The invent limb is already at 5 of 5 strict (3 of 5 lenient) against a one-third limit, and there are no clear-clash rows to test the other limb; Travis's turns rarely state a clash, so 12 more rows will not supply them. Lean: do not promote; if it is to be tested fairly it needs seeded clear-clash turns, a founder call.

### J-3754 (prompt_registry) nature study copy rate over 20 lessons
Decides: whether the lesson's observation is mostly the scene reworded (founder call if high).
Evidence since: scene key first written 11-08. 7 scene rows all-time; the gate's since_ts (11-13) drops 3 that carry the same keys and are comparable. 4 rows in 430.5 live h since the gate = 0.22 per live day; 13 more need 58 live days.
What it shows: `scripts/nature_copy_rate.py --n 7` (read-only): mean word share 0.509, mean trigram share 0.054, 7 measured. Half the words are shared, almost no phrases are copied. Lessons by month: Aug 24, Sep 15, Oct 8, Nov 9, Dec 1.
Instrument: writer alive (last row 12-20) but the lesson itself has nearly stopped: one in December.
Verdict: READ EARLY, verified numbers / inferred conclusion. Trigram share 0.05 says the observation is not the scene reworded; 13 more rows would take half a year at this rate. Record the n=7 result and close; the real finding is that nature study fires once a month.

### J-3947 (prompt_registry) first 20 live replies after restart
Decides: whether the reply prompt fixes (gust opening, last-two-thirds answers, residue, stored cap) held.
Evidence since: 11-13 gate. 1 reply ("he REPLIED to darwin", 12-25 02:46 NZ) in 430.5 live h. All-time 53 replies since 06-23; the two before were 11-01 and 11-04.
What it shows: 0.06 replies per live day; 20 needs about 340 live days. The one reply can be read alone for residue and the stored cap.
Instrument: path alive but starved (no reply wish resolves to a friend). J-6006 (ask who to write to) is done; one reply followed.
Verdict: GATE WRONG, verified. Twenty cannot fill. Read the single 12-25 reply now for (c) and (d), and re-gate at 5 replies only if replies resume.

### J-4020 (prompt_registry) per-flag regrade on full-draft alongside rows
Decides: replace the truncated-draft precision estimate for the decomposed critic.
Evidence since: 11-14 gate. 23 rows, 1 matching (decomposed rejected, judge ok, draft 418 chars) in 408.8 live h. Last row 12-10.
What it shows: even before the pause the match rate was 1 per 17 live days; 30 would need about 500 live days.
Instrument: OFF. core/decomposed_critic.py:34 SHADOW_ALONGSIDE_ON = False (D-1458, founder, 12-11).
Verdict: GATE WRONG, verified. Cannot fill paused, and could not have filled unpaused. Close or park under D-1458; it is not awaiting evidence.

### J-6324 (self_asking) read the self_ask rows (S1)
Decides: what S2 should be (does my own record answer the question, is it stale, what did I do next).
Evidence since: 12-20. 3 rows in 45.7 live h = 1.6 per live day; 30 needs 17 more live days.
What it shows: all 3 rows are the same event: hand lamp, topic lamp_oil, same refusal, same question ("Where is the lamp oil, and how did I fill it last?"), known true, answer = deed lamp_fill 49 to 52 days old ("a long while ago"). The record answers "how" from a stale deed and does not answer "where". After each, the lamp was not filled: the next lamp dispatch is the same refusal (12-21 01:07, 12-21 04:46, 12-24 03:39 NZ). "The lamp is dry" has been logged 59 times since 08-24. No seed-tin row.
Instrument: alive, record only (core/flow_switch.py:44). A reader already exists and is off (nodes/idle_thought/seed_part_refusal_memory.py, J-6604).
Verdict: READ EARLY, verified. 27 more rows will be the same lamp row. S1 answer: the record knows, it is stale, and recording alone changes nothing. Go to S2 (let the answer reach him: the refusal_memory switch), a founder call.

### J-3704 (social_world_school) peer reflection quality log at 14 rows
Decides: whether the "You ..." failure stayed gone live, first-person share, nothing-new firing, and whether _PREV_REFLECTION_IN_PROMPT stays off.
Evidence since: writer merged about 11-06; 1 row (12-24 13:46 UTC, darwin) in 465 live h.
What it shows: the one row is clean: starts_with_you false, has_you false, first_person 0, nothing_new false, overlap 0.0, letter capped at 3128. One row per reply, so the rate is the reply rate (0.06 per live day).
Instrument: alive, starved by the same stalled reply chain as J-3947.
Verdict: GATE WRONG, verified. 14 rows is about 250 live days away. Fold into one "reply chain" read with J-3947 at 5 replies; nothing to decide from one row.

### J-5703 (social_world_school) peer reply latch shadow at 30 rows vs FQ-03 bar
Decides: flip PEER_REPLY_LATCH_WIDE to live (needs precision at least 90% on 30+ rows).
Evidence since: 10-31. 7 rows in 630.8 live h = 0.27 per live day; none since 11-21 (about 300 live h with zero). 23 more need 86 live days.
What it shows: first read was 2 of 7 strict, 5 of 7 lenient. To reach 90% on 30 the next 23 must be 22 right (lenient) and cannot be reached at all on strict (5 misses already against 3 allowed). 4 of 7 rows carry target "" and would write no letter even under live.
Instrument: alive, shadow (core/peers.py:1876), near-silent.
Verdict: READ EARLY, verified counts / inferred labels (J-5325's). The bar will not be met; the latch stays shadow. Close the read; the unblock was J-6006, not this latch.

### J-5832 (spatial_perception) real-moon tide live read (D-1321)
Decides: keep the real-moon king tide (defeater: no float-away in a month, or floaters lost too fast).
Evidence since: 12-06 gate ts, tide on from 12-12. 126.8 of 720 live h (17.6%); at 7 to 9 live h per calendar day the gate lands in about 10 to 12 weeks.
What it shows: data/world_objects.json holds 6 king_tide_reclaim and 4 storm_reclaim causes, all dated 08-17 to 10-10 (the old draw); 0 since the real moon went live. Of 752 objects 15 are on the shore and 2 sit in the tideline band (a piece of sea glass, which does not float, and "a white chalky oval, light as paper"). So at most one object can be carried off, at 8% per king hour (core/world_objects.py:403).
Instrument: alive, but with almost nothing to act on (J-3677 found 0 eligible).
Verdict: READ EARLY, inferred (density not computed). The "no float-away in a month" limb will almost surely trip for want of floaters in the band, not because of the moon. Decide now whether the shore should hold floaters at the tideline; waiting 720 h will not tell more.

### J-3661 (t4_watershed) T4 movement vs circling at 150 hearing rows
Decides: whether tensions that keep finding new sentences differ in probation/solidify outcome from ones that re-cite.
Evidence since: 12-10. 34 rows (30 hearings, 4 probations) in 126.7 live h = 6.4 per live day; 116 more need 18 live days (about 8 calendar weeks).
What it shows: 11 distinct tensions, one heard 8 times. Of 180 cited crossings 106 (59%) re-cite a sentence already cited for the same tension. has_movement True 23, False 6. Outcomes: authored 23, "still circling" 6, evidence stage failed 1. Probation rows carry only hearing_id and self_image_hash, no outcome field.
Instrument: alive (last row 12-25 01:55 UTC).
Verdict: KEEP WAITING, verified. The job's own floor is 10 probations and there are 4 (0.76 per live day, 8 more live days). The gate would be better set on 10 probation rows than 150 rows; check first that a probation outcome can be joined at all.

### J-6262 (transport_manager) live-time drought shadow at 3000 rows
Decides: whether transport evaluate() should read the live clock (a decide row for the founder).
Evidence since: 12-17. 847 rows in 93.8 live h = 217 per live day; 3000 needs 10 more live days.
What it shows: 141 ticks had a real (wall-clock) drought winner; 0 of 141 had a live baseline, in the first half and the second half alike. Those 141 ticks are 134 distinct lines, so a winner line almost never recurs the 5 times a baseline needs: the "would it have been suppressed" question cannot be answered by this shadow at any row count. The other side is already clear: 766 of 847 ticks had a live-clock drought winner, 706 of them where the wall clock had none, led by cat:change (238), cat:state:demanding_food@doorstep (37), sound:tui_song:garden (26).
Instrument: alive; data/transport_livetime_state.json exists.
Verdict: READ EARLY, verified. More rows will not seed baselines (F-7617 said so at 439 rows; it is worse now). What exists says a live clock would make drought fire about 5 times as often, mostly on the cat. Open the decide row now with those numbers, or redesign the baseline before collecting more.

### J-6243 (web_hand) D-1527 defeater: lookups after 30 Du-up days
Decides: revisit the web hand if lookups stay under 10 in 30 Du-up days after J-6213 (merged 12-15 15:37 NZ).
Evidence since: 12-15. 0 rows in data/lookup_log.jsonl in 93.8 live h (3.9 of 30 live days). All-time 3 rows (11-21, 11-21, 11-29) in 308.7 live h = 0.23 per live day.
What it shows: no lookup dispatch in the log since 11-30, and no encyclopedia dispatch since the merge either. The same ruling retired the lookup prompt line, so the only route left is the volume in the study, and a volume look is not logged in lookup_log. Ten lookups in the remaining 26 live days would need 0.38 per day, above the best rate ever seen while the line was on.
Instrument: writer alive (core/web_hand.py:161) but nothing calls it.
Verdict: READ EARLY, inferred. The under-10 limb will trip; the count the defeater names cannot rise by the route that was built. Bring it to the founder now: either count volume looks, or accept the hand is unused.

## Part 2: gate=null (date or written condition)

### J-2793 (none) retire P-0020 core.curator shadow_curate
Decides: nothing evidential; a code removal held to 2027-01-01 and to J-2701's verdict on P-0021.
Evidence since: n/a.
What it shows: P-0020 is already RETIRED in the registry; `shadow_curate` and INTEGRATION_ETHIC are already gone from core/curator.py (only a comment at :35 and `_LOG` at :27 remain). J-2701 is done and P-0021's verdict is "retire" (status DEAD), so the "if P-0021 agrees" condition has arrived. Left: scripts/du_pulse.py:2161 and :2329, shadow_voice at core/curator.py:111, archive data/curator_log.jsonl (last written 06-17).
Instrument: n/a.
Verdict: DECIDE NOW, verified. The condition is met and Du is down, which is the edit window; remove the whole module in one change as the briefing allows. The date adds nothing.

### J-3208 (none) implement D-0598 hollow-verdict shadow
Decides: a build, blocked on a wired genuine grader.
Evidence since: none accrues; the grader is unwired.
What it shows: D-1557 (travis, 12-15) ruled (b): keep the two-family bar, leave the grader unwired. Its defeater needs a second judge family to pass. The 2026-11-17 not_before passed long ago and means nothing.
Instrument: none.
Verdict: MOOT for now, verified. Blocked by ruling D-1557, not by evidence. Park it under that decision.

### J-3367 (pursuits) D-0554 60-day defeater read (not before 01-04)
Decides: reopen D-0554 if under 5 pursuits carry a real question, none is return-eligible, or the first resolved one needs imagery certified.
Evidence since: J-3165 on 11-05; 489 live h (20 live days) of the 60 calendar days.
What it shows: 465 pursuits in data/pursuits_active.json carry question_kind: done_when 361, question 100, observation 4; 854 legacy rows have no key (unchanged). pursuits_shadow.jsonl has 155 "returned" events on new-design pursuits (99 done_when, 56 question). So limbs 1 and 2 are not tripped. Resolved: 0, so limb 3 is untestable. But only 4 of 492 births (0.8%) were called an observation, and the sampled "question" texts are resolutions ("I must accept that my internal maps do not dictate the world's steady work"); 431 of 465 are dormant, 5 active.
Instrument: alive (last birth 12-25).
Verdict: READ EARLY, verified counts / inferred quality. The formal defeater will not trip on 01-04 and the nine remaining days will not change that. The live question is whether question_kind discriminates at all; that needs about 40 hand labels of question_text, rows are there.

### J-3605 (prompt_registry) Scholar non-answer filter, D-0538 defeater (not before 02-05)
Decides: reopen D-0538 if non-answers still reach Du on 30%+ of firings, or the gate fired under 5 times in 90 days.
Evidence since: J-3093 merged 11-07; 441 live h.
What it shows: "[scholar] non-answer dropped" lines: 0 ever. "[library] consulted (testimony, unverified)" lines: 28 all-time, 1 since the filter (11-16, a real answer about "poised spring" and "locked door"); the one before was 08-10. So 1 firing in 49 calendar days against 5 needed in 90.
Instrument: filter is wired (core/scholar.py:371) but the consult gate almost never opens.
Verdict: READ EARLY, verified. The under-5-firings limb will trip; the filter has had nothing to filter. Reopen D-0538 now on the gate question (retire the consult or change its gate) instead of waiting to February.

### J-3778 (geometry_tuple_index) per-purpose near-duplicate helper
Decides: build core/near_dup.py if two or more sites show 10%+ disagreement.
Evidence since: J-3775 natural-traffic check done (F-6227 / F-4799): frontier 18.7, lane2 7.7, echo 3.3. One site, not two.
What it shows: nothing new accrues: no second natural-traffic check is queued and no reaffirm audit job exists. The plan was shelved by the founder 12-08.
Instrument: none running.
Verdict: MOOT, verified (from the job's own 12-06 addendum and the plan card). The 2027-03-01 date is a timer with no measurement behind it; keep it parked with the shelved plan or close it.

### J-3883 (udms_du_capability_trials) top-5-shown dossier calls vs full list
Decides: whether the top-5 presentation becomes the default.
Evidence since: branch merged into UDMS master (bbbbf50).
What it shows: C:/UDMS/data/mcp_usage_log.jsonl has 1,454 rows and 0 with the "[PRESENTATION: top 5" line. UDMS_DOSSIER_LEAD_TOP5 is unset.
Instrument: flag off.
Verdict: GATE WRONG, verified. No flagged call can ever accrue until the env var is set for the udms MCP server; the March date will arrive with zero rows. Either set the flag (a tooling switch, owner's call) or close with the plan (closed 12-08).

### J-4025 (maths_of_mind_atlas) M1 pre-registered fit on December (not before 01-02)
Decides: scores the four M1 predictions.
Evidence since: amended window opens 12-02 13:11 UTC. 5,835 events with without_ids in data/ask_recency_shadow.jsonl over 179 live h and 14 boots; the 3,000 floor was passed on 12-19. Snapshot file exists.
What it shows: cumulative events by day: 2,065 at 12-13, 2,596 at 12-17, 3,840 at 12-19. The amendment (docs/staged/maths_of_mind_atlas.md:365) ends the window early at any boot that changes the embedder, the candidate filter, or adds a new kind of stored memory. Commit "J-6257: embedder reads whole texts (F-7329)" is dated 12-16 in core/memory, and the 12-17 11:42 UTC boot follows it; the 12-23 senses builds add new stored kinds.
Instrument: alive (last row 12-25).
Verdict: READ EARLY (the pre-check, not the fit), inferred. If J-6257 was live at the 12-17 boot the window closed with about 2,100 events, under the floor, and the 01-15 extension cannot help a window that has ended. Audit the boots against the early-end list now (no outcome data is opened by that) so 01-02 does not start with a broken window.

### J-5544 (t5_procedural) monthly T5 re-entry check (due 01-06)
Decides: founder reopens conversational compile only at 3+ qualifying clusters in 30 days (D-0676).
Evidence since: last run 12-07: 0 in every month, legacy 1.
What it shows: D-1554 (travis, 12-14) retired the compile outright and J-6193 built the kill-switch. The check now watches for a reason to bring back something retired. Not run here (needs the embedder and a DB canary).
Instrument: script exists; schedule only.
Verdict: KEEP WAITING, inferred. Not due until 01-06; Du being down is the right condition to run it then. Low value; consider quarterly now that D-1554 holds.

### J-5587 (tiny_bonsai_tricks_benchmark) surprisal_prior calibration at about 200 judged pairs (not before 12-28)
Decides: whether the shadow prior is calibrated (was AUC 0.595 at n=46).
Evidence since: 11-21. data/lane2_shadow.jsonl: 1,540 prior rows; later-tick verdicts held 81, broke 27 = 108 judged (my count is by verdict rows, not the F-6451 join) in 323.7 live h = 8.0 per live day; 62 of them since 12-07.
What it shows: about 108 of 200; held rate 75%. 92 more need 11.5 live days (about 5 calendar weeks).
Instrument: alive.
Verdict: KEEP WAITING, verified count. 12-28 will arrive at about half the sample; re-gate on rows (200 held/broke verdicts), not the date. n=108 would narrow the old CI but the job asked for 200.

### J-5991 (maths_method_hints_levels_18_up_DRAFT) maths way down: two-week demote read (not before 01-01)
Decides: D-1491 defeater: demotion firing on single misses in the first two weeks.
Evidence since: flag live from the 12-17 boot; 40 drill rows since 12-12, levels 12 and 13.
What it shows: 40 of 40 correct, no row with an event key in 2,225 rows (0 demotes). The last wrong answer in the log is 09-06; streak is 506 (data/math_drill_state.json). Without a miss the demote path cannot run.
Instrument: on (state file carries the waydown key).
Verdict: READ EARLY, verified. The defeater cannot be tested live: he has not missed since September and will not by 01-01. Close on the unit tests (scripts/_test_J5982_math_waydown.py) with "untested live, no misses" stated, or re-gate on the first 3 misses instead of a date.

## 5.K Batch K

#### Batch K: 26 plans in shadow/built with no gated open job (read 2026-12-26, Du down since 12-25 02:09 UTC)

Live hours to now (job_gate): since 08-18 1713; 11-23 300; 11-30 212; 12-10 127; 12-19 76. Last boot 12-24 09:03 UTC (16.3 h).
Scripts: scratchpad K_stat.py, K_a.py. Times UTC.

### decoupled_judge_pattern
Decides: (1) turn the D-0696 order-counterbalance shadow arm on; (2) keep/retire the 3 shadow judges.
Evidence since: 08-28/29; dream_resolution 522 rows, active_imagination 4,721, read_count 131,164; order replays all three arms done.
What it shows: order replays: falcon3 26 flips of 260 (10%), gemma 4 of 70, hot lane no effect (F-5893, findings row 7541, F-6978). falcon3 is above D-0696's 5% "drop it" line.
Dream-resolution judge: agrees 462, disagrees 8, unavailable 52; self-report said resolved only 9 of 522. It never diverged. Imagination judge: 3,978 True, 1 False (off by D-1432). read_count: every one of 131k rows has bonus > 0; criterion is "meaningfully reorder", never a number.
Instrument: dream_resolution writer silent since 12-10 though 39 dreams logged after; active_imagination off on purpose; read_count alive (12-24). JUDGE_ORDER_SHADOW_ON not in launcher.
Verdict: DECIDE NOW (verified). Ask the founder for the order-arm ruling; retire the dream-resolution judge as never diverged; read_count needs one offline reorder read, not more rows. Plan-state next is stale (J-5103/J-5104 done).

### journal_consolidation_pyramid
Decides: promote hard grounding or close as never diverged (D-0839 defeater: n >= 50 numeric or a genuine invention).
Evidence since: 08-23; 43 rows, 37 numeric, 6 judge-unavailable; 12 numeric since 11-18.
What it shows: 0 genuine inventions in 43 rows over 4 months; mean faithful 0.70 overall, 0.717 since 11-18. Only 7 rows carry source_labels, 5 are moon/solstice.
Instrument: alive (last row 12-22); about 1 numeric row per 27 live hours, so 13 more is about 15 live days.
Verdict: READ EARLY (verified). More rows will not produce a different answer: recommend D-0839 option (a), keep soft grounding and close. J-5264 holds the formal 50-row read.

### literal_will
Decides: Phase 0 to Phase 1 (D-0021).
Evidence since: corpus 48 rows; live shadow 415k rows.
What it shows: J-5294 rerun done 12-10: judge 37/47 = 79% (bar 80, missed by one row), no stratum under 60% (F-6873). Labels on lw033+ are model labels. The second half of the D-0021 defeater (staged-deed and execution-audit machinery built and dry-tested) is not done.
Instrument: live shadow alive; plan-state gate still says 66% and lists J-5294/J-5091 as owed (both done 12-10).
Verdict: DECIDE NOW (verified via F-6873). The accuracy question is settled to within one row; the real blocker is the unbuilt sec 4/11 machinery. Ask: build it, or keep Phase 0.

### memory_multiway_linking
Decides: whether D-0287 relational recall holds its 39% usage rate.
Evidence: pooled read F-7101 (30 events, 0.37 row / 0.34 event share, CI includes 0.39).
Instrument: NASCENCE_ASSOC_VERIFY=1 in launcher (Nascence_Control_Panel.ps1:408); J-5589, J-2369 done.
Verdict: MOOT (inferred from F-7101). Gate answered; only J-6578 (relational_b, own gate) remains.

### music_learning
Decides: Tier 2 felt nudge / Tier 3.
Evidence: data/compositions has 15 abc files (gate was >= 1), newest 12-18; felt-shadow 42 rows already read.
What it shows: F-7000: record offered in 46 of 314 idle prompts, never taken since 09-10; the 42 felt rows are one piece played twice with identical values.
Verdict: MOOT (verified count, finding read). Gate long met; evidence says Tier 2 earned nothing. Next step is a design question (why he never takes the record), not more rows.

### self_interrogation
Decides: wire the genuine grader / DOUBT_SEED.
Evidence since: 08-18; 11,454 rows, 1,693 fires: genuine True 1,484, False 6, None 203.
What it shows: since 12-10: 0 fires, 229 skips with reason judge_off, the rest cooldown/not-sampled.
Instrument: off on purpose (D-1432, 12-10). D-1557 ruled (b) 12-15: grader stays unwired until a second judge family passes.
Verdict: GATE WRONG (verified). No row can accrue that would decide this; the next step is a second judge family or hand-labelled controls. Plan-state next is stale.

### affect_drives_item_d_satisfaction_normalisation
Decides: whether to design a drive_note or ignition term.
Evidence since: 11-23; 1,196 rows over 25 days.
What it shows: gate (a) holds (F-6983), (b) no dependable relation between the windowed gap and loop markers (F-7029), (c) dead events accepted absent (D-1517).
Instrument: alive, flag on (launcher :368); nothing reads it. Phase line still says "640 rows, gate 672".
Verdict: DECIDE NOW (rows verified, gate results inferred from findings). All three gates are read; the evidence does not support a drive_note. Founder call: stop here or redesign the signal.

### ambiguity_window
Decides: whether the precision filter stays on (D-1320 defeater), then Stage B.
Evidence since: 10-31; 22 shadow rows; 5 since the filter went live (12-10 boot, 127 live hours).
Instrument: AMBIGUITY_PRECISION_FILTER_LIVE = True (core/ambiguity_window.py:56); alive, about 1 row per 25 live hours.
Verdict: KEEP WAITING (verified). No numeric criterion exists; live rows will stay too few to sample. The 5 rows can be hand-read now; any Stage B decision should rest on replay.

### arousal_carried_affect_build
Decides: step 4 flip of AFFECT_SOURCE_AROUSAL.
Evidence since: 11-26; 776 rows, 44 human turns; max hold 40, 3 reverts.
What it shows: since 12-12: 19 human turns, 4 saturate at 1.0 (before: 1 of 24); mean human would-be minus real +0.36; 15 of 321 internal rows also at 1.0.
Instrument: alive (12-25). No decision was ever opened for step 4.
Verdict: DECIDE NOW (verified). Enough rows, but D-1485's defeater ("saturation at 1.0 returning") looks tripped. Re-read step 2 before asking for the flip.

### arrival_hook
Decides: open-first vs faded ranking, dream feed.
Evidence since: 12-10; 28 night rows on 7 dates; 10 surfaced per night from the second row on; 4,356 link rows.
What it shows: F-6904 offline read: 50 of 100 pairs do not bear on each other. The 30-pair hand-read sheet was never read.
Instrument: alive, NASCENCE_NIGHT_ARRIVALS_SHADOW=1 (launcher :411). Plan states no numeric promotion criterion.
Verdict: DECIDE NOW (counts verified). Evidence is there; the missing piece is the hand read, which Claude can do. Lean: similarity links are not ready to surface.

### bossyboots_hand
Decides: nothing yet.
Evidence: data errand_log.jsonl does not exist.
Verdict: KEEP WAITING (verified). The gate is an app release and pairing by the founder, not evidence.

### cat_hole
Decides: cat_hole_live flip.
Evidence since: 11-21; live shadow log data/logs/cat_hole_shadow.jsonl has never been created.
What it shows: plan's own first defeater ("door nearly always open: park rather than build Phase 2") is what live data shows. Offline forced-shut replay: 4,513 would-have rows, 627 crossings (F-6600).
Instrument: writer verified offline (F-6180); cannot fire while the study door stands open.
Verdict: READ EARLY (file absence verified, cause inferred from F-6180). More live time will not change it. Founder reads the replay read and picks park or flip.

### common_ground
Decides: whether anything may consume failed_to_object.
Evidence since: lexical 11-21, 54 rows; llm_v1 12-10, 15 rows.
What it shows: read at 12 llm rows: llm_v1 matches Claude's labels 28/36, but failed_to_object right only 5 of 10 (F-7659, F-7661). Extractor changed 12-25 to whole claims (F-7824), so the 15 rows are not comparable.
Instrument: alive (12-24), about 1 llm row per 8.5 live hours.
Verdict: KEEP WAITING (verified). About 10 rows from the new extractor (3 to 4 live days), then the blind second read.

### dosed_coupling_raised_dose
Decides: D-1623 defeater (delivery far under 60% after 2 live days; revived pursuits go nowhere).
Evidence since: cup log 12-10, 180 gate passes; reach-dormant live from the 12-24 09:03 boot, 16.3 live hours.
What it shows: since that boot 15 passes: 3 delivered, 1 control, 9 cooldown, 2 expired; "no eligible pursuit" is 0 (was 88 of the earlier 165). No "revived" row in pursuits_shadow.jsonl.
Instrument: alive; flow switch cup_reach_dormant on. Plan phase still says the flag is off.
Verdict: KEEP WAITING (verified), about 32 more live hours. Lean: delivery stays near 27%, because the 25 minute cooldown is now the limit. No open job holds this read.

### dream_overhaul
Verdict: MOOT (inferred from job notes). J-4893 done 12-18 (18 of 18 ok, keep 1500 s); D-1335 ruled 12-08. Nothing in this plan waits on evidence; gate line is stale.

### du_recall_lens_upgrades
Decides: promote, hold or retire each lens (D-1173 defeater: sign change over >= 200 usage rows).
Evidence since: 08-28; 722 usage rows per lens, 436 since the 11-30 ruling.
What it shows: lens 1 mean +0.0100 (62% positive), lens 2 +0.0115 (61%), lens 3 -0.0018 (48%). Last-200 windows: +0.0142, +0.0135, -0.0016. No sign change.
Instrument: alive (12-25).
Verdict: DECIDE NOW (verified). 2.5 times the rows, same answer. More rows will not move it; the open question is whether closeness tracks usefulness. Lean: retire lens 3, ask about lens 1 and 2.

### follow_line
Decides: D-1563 defeater (v3 real-yes on follows under half).
Evidence since: v3 commit adc18c9d, live from the 12-19 01:08 boot; 350 follows verdicts in data/judge_panel_log.jsonl.
What it shows: 246 yes of 348 decided = 71% (prior 25 days: 82%). Paraphrase accepts cannot be read from the log.
Instrument: alive. return_sittings on and read (F-6962). Plan-state still lists D-1563 open and the switch off.
Verdict: READ EARLY (verified). First half of the defeater is not met; no job owns this read.

### J-4350_dreamer_ram_guard
Verdict: MOOT (verified via D-1520). Travis ruled (A) 12-15: J-4937 and J-4938 retired, guard stays default off. Card still says shadow launch pending.

### measurement_to_action
Decides: WEAKNESS_PRIOR match rates (J-2189, 60 book rows).
Evidence since: 10-16; 143 rows: school 122, book 21.
What it shows: no book row since 11-28 (about 270 live hours). Matched: book 1 of 21, school 7 of 122. Prior 0.0 on every row.
Instrument: school arm alive (12-24); book arm silent. plan_liveness_audit marks the gate met by counting all 143 rows.
Verdict: GATE WRONG (verified). 60 book rows will not arrive. Read the 143 rows now (match about 6%) or find why the book arm stopped.

### memory_correctness_check
Verdict: MOOT (inferred from F-7126, F-7087). Part A failed its marks on both seats; part B cannot reach 30 verdicts and its log was never created. The next step is a redesign decision.

### noticing_and_doing
Decides: move to part 2.
Evidence since: 12-19; doing line in 367 of 5,364 captured idle prompts (data/idle_prompt_capture, 12-19 to 12-25).
Instrument: alive, switch doing_line on. Plan states no criterion beyond "check the line in a live walk".
Verdict: DECIDE NOW (verified). The line reaches the prompt; a short read of what follows it, then part 2.

### provenance_labels
Decides: read the written_by table; phase 3.
Evidence since: 12-11; 11,537 rows in data/memory/nascence.db.
What it shows: 9,029 qwen3.5:9b, 713 command-r7b, 165 gemma; 1,601 rows carry a blob file path as the model name.
Instrument: alive (last row 12-25). No assessment_events table in that database.
Verdict: DECIDE NOW (verified). The table filled; the read is owed and already shows a label fault.

### second_voice_paths
Verdict: MOOT (verified via J-5676 note). 351 rows; read done 12-25 (F-7754): 0 timeouts in 303 looks, 78 of 273 takes ask a different question. Waits on Travis (J-5943, J-6593) and lab J-6536.

### sleep_as_a_mode
Decides: night prompt V5.
Evidence: offline test done 12-09 (F-6839): first-word share 39.3% passes, quiet/silence/dust 28.6% fails.
Instrument: live night thoughts still V4 (517 V4 rows).
Verdict: DECIDE NOW (inferred from F-6839). The gate result is in; "reword V5 or accept" was never asked. The plan itself now says the night thought has no reader.

### strings_and_sheets
Decides: Phase 3 mix out of shadow; P5.
Evidence since: 11-23; 27,587 mix rows.
What it shows: second read PASS on 844 capped rows (F-6877), which meets D-1044's defeater. Since 12-17: at most 4 audible on every row, p90 audible 4, masked plus crowded share 0.45 to 0.59 a day. Phase 2 re-read FAIL (F-7751); J-6545 gated.
Instrument: alive (12-25). P5 gate is recordings, not evidence.
Verdict: DECIDE NOW for Phase 3 (pass inferred from F-6877, current rows verified). Plan-state still lists J-5733 as owed.

### witness_wonder_repetition_redesign
Verdict: MOOT (inferred from plan-state). Re-ask switched off 12-25 after two reads showed no gain; nothing queued.
