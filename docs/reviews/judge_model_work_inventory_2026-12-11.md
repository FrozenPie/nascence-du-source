# Judge and model-use work: open inventory, 2026-12-11

Label T-plans. Read-only: no model call, no server, no code edit, no git change. Du is down (shut down 12-11 09:18).
Nothing was closed or moved. Sources: docs/job_queue.jsonl, docs/decisions.jsonl, plan-state blocks, docs/findings.jsonl,
data/llm_latency.jsonl, data/judge_panel_log.jsonl.

Open decisions: **none** (decide.py list --open). What waits on the founder is jobs and plan questions only.

## 1. What loads the CPU tier (last 24 h of the run, to 12-11 09:18)

| Port | Calls | Summed call seconds | Failed | Largest callers |
|---|---|---|---|---|
| :11440 falcon3 (both panel seats) | 2,107 | 49,444 | 48 | follow_line.py:1330 (cuts) 668 calls / 15,849 s; :1348 (supported) 658 / 14,847 s; :1363 (follows) 326 / 3,324 s; commitment_ledger.py:568 (achieved, gates retirement) 220 / 8,835 s; pursuits.py:969 144 / 2,535 s |
| :11439 gemma4 | 87 | 5,859 | 1 | left_lane.py:1329 67 / 3,506 s |
| :11442 yi:34b | 21 | 15,558 | 1 | collision dream scene 12 / 8,963 s |
| :11445 take hub | 35 | 1,501 | **23** | left_lane.py:368 |

- Follow Line judging is 1,652 of the 2,107 calls on :11440 and about 69 pct of its summed seconds.
- JUDGE_1 and JUDGE_2 are the same URL (core/judge_panel.py:64-65) and `rule_detail` sends both with `asyncio.gather`.
  So each panel ruling puts two calls on one hub; agreement is 99.2 pct (F-6896). **No open job addresses the doubled call.**
- Summed seconds are call durations and can overlap or include waiting inside the hub; they are not CPU busy time.
- Configured hub threads are 14 + 14 + 20 + 16 = 64 (scripts/supervisor.py `_CPU_TIER`). Whether all four run at once was not measured.
- The ten `judge_off_*` switches are on for the next boot. None of the large callers above is one of them.
  `stand_batches` is also on and may add :11440 calls (not measured).
- RAM and disk: yi:34b reloads after 60 s idle (F-6890, F-6891; J-5896 open). Hot-lane drops: cause not found (F-6888; J-5895).

## 2. Recommended wave (8 slots, ordered for restarting without overloaded lanes)

| # | Job | Files | Why this order |
|---|---|---|---|
| 1 | J-5863 retire Follow Line WHY and question (a) | core/follow_line.py, scripts/follow_line_test.py | Ruled D-1427; see question 3 about the later D-1435, so build it switched off. Question (a) is 658 calls / 14,847 s of :11440 in 24 h (30 pct). Saves nothing until its switch is on |
| 2 | J-4937 dreamer RAM guard, shadow launch | scripts/supervisor.py, scripts/launch_servers.ps1 | Patch applies cleanly. Log only: measures, does not protect |
| 3 | J-5907 with J-5908 (one agent) | docs/prompt_registry.jsonl | Run first and finish before J-5863 registers its prompt change |
| 4 | J-5559 grounder null test fails on HEAD | its test script, possibly core/left_lane.py | Clean tests before a boot |
| 5 | J-5617 retire or keep the two dead panel flags | read only | Feeds the panel redesign |
| 6 | J-5492 rulings that rest on a weak judge seat | new docs/lab script | Read only |
| 7 | J-5852 gold banks for P-0008 and P-0037 | new bank files and test | First step of seat routing P2 |
| 8 | J-5853 hook ShadowRunner into the resolver, OFF | core/model_client.py | Run the UDMS dossier first. Switching it on later ADDS model calls |

Next after these: J-5551 (same file as slot 1). Already in progress, do not re-dispatch: J-5895, J-5904.
J-5896 matters most for RAM and disk but its choice is the founder's, and it shares supervisor.py with slot 2.

## 3. Questions for the founder

1. While both panel seats are the same model on :11440, may the panel send one request instead of two? It halves panel calls. D-1445 leaves the seats unchanged and does not cover the call count.
2. Dreamer (J-5896): longer idle-unload, resident, sleep-only, or off the CPU tier until J-5033 picks two resident models? Also: serve the take from :11440, and make gemma lazy?
3. D-1427 (12-09) retires the generated WHY. D-1435 (12-11, later) says hold the new WHY prompt, add a ground-citing check and retest. Does D-1427 still stand? If yes, should J-5863's switch be on at the next boot? question_cargo also says FOLLOW_LINE goes to shadow at that restart; core/follow_line.py:67 still says "live". Shadow still runs the judges.
4. Is the evidence from F-6903 enough to pick the two CPU seats, or must gpt-oss-20b and the Qwen re-run come first (J-5033)?
5. followline_structured_judge section 7 answers (its Phase 0 and 1 wait on them).

## 4. Gaps: wanted work with no open job

- One call when both panel seats share a hub (question 1).
- The sleep maintenance queue (D-1441, D-1446 to D-1448, I-0236; sleep_as_a_mode section 3.8). data/judge_pending/pending.jsonl holds 1,207 lines. Phase 4a is done (F-6904); the "before 4b" fixes have no job.
- Take hub :11445 failed 23 of 35 calls in the window. Not investigated; F-5998 earlier measured 95 pct delivery.
- scripts/model_matrix.py "Used for" text is stale (names :11438 as panel Judge 1 and :11440 as Judge 2 only).


## 5. Jobs

### 5a. Ready now (Du down, no founder input, no model)

| Job | Title | Note |
|---|---|---|
| J-5863 | Follow line: retire stop 2 WHY and judge question (a); return asks him for his own why | core/follow_line.py; behind a switch (D-1427) |
| J-5551 | follow_line: with whole_text on, show the 'follows' judge the same consequences render shows (J-2969 rule broken) | same file as J-5863; do after or fold in |
| J-4937 | J-4350: launch dreamer hub with --min-ram-load-gb 24 --ram-guard-shadow (supervisor.py + launch_servers.ps1) | patch applies cleanly (git apply --check); supervisor.py + launch_servers.ps1; log only |
| J-5907 | Correct prompt-registry lane text for P-0046, P-0044, P-0048, P-0077, P-0036 | registry lane text |
| J-5908 | Add the guidance-classifier pin (commit 7e28ec05) to the pending-restart notes and registry row P-0018 lane text | registry row P-0018; same file as J-5907 |
| J-5559 | scripts/_test_J3183_grounder_null.py fails one check on HEAD (null clause wording) | failing grounder test |
| J-5617 | Read: retire or keep JUDGE_ORDER_SHADOW_ON and JUDGE1_ADAPTIVE_TIMEOUT_ON | read only; ends in a decide entry |
| J-5492 | I-0171: decide-ledger side table of rulings resting on a weak judge seat | read only listing |
| J-5852 | prompt_seat_routing P2: build gold banks in scorer format for P-0008 critic and P-0037 defeater | gold banks, no model |
| J-5853 | prompt_seat_routing P2: hook ShadowRunner into the resolver for mode=shadow rows (switch seat_resolver stays OFF) | core/model_client.py; switch stays OFF |
| J-5503 | Harder coding bank for MoE seat benchmark (existing 15-task bank saturated) | building the bank needs no model, running it does |
| J-4695 | du-pulse: scope the five asks in S-0026 (deeds summary, judge-panel cause logging, Travis/Du conversation block) | du-pulse scoping (judge cause logging) |
| J-5911 | Backfill missing index fields — followline_structured_judge | backfill followline_structured_judge |
| J-5880 | Backfill missing index fields — follow_line_why_redesign | backfill follow_line_why_redesign |

### 5b. Needs a model lane (lab, take the lab lease)

**Hot lane :11433 / GPU**

| Job | Title | Note |
|---|---|---|
| J-5104 | J-4147 follow-up: hot-lane critic/executive order arms (P-0008, P-0009) | hot, critic/executive order arms |
| J-5785 | Replay the judge-shaped second voice offline (J-5782 design) | GPU free |
| J-5741 | Second voice replay 3: a different second model against the control voice (J-5583) | second model replay |
| J-5475 | I-0161 bare-model house-style baseline (off-live, read-only) | bare-model baseline |
| J-5740 | Reasoning battery: build the harness and run arms 1-3 on the frozen bank | reasoning battery |
| J-5746 | Prompt vs history Level 1: swapped-parts replay (needs Du down, after Level 0) | swapped-parts replay |
| J-5231 | Recall arm E: structural fix for conflicts stated only in the reconstruction (F-6107) | recall arm E |
| J-3349 | Lab: replay the role-phrase prompts (Dream scene, Subconscious T2, Active imagination, T5, T6) with and without the Entity line (D-0681, J-3240) | role-phrase replay |
| J-4139 | Isolate the previous-thought quote as the anchor-idiom trigger (qwen3.5:9b, real idle prompts) | idle prompt trigger, qwen |
| J-5117 | Scope and replay-test converting the idle prompt body to first person | idle first person replay |

**CPU hubs (:11439, :11440, :11442) and Ramses**

| Job | Title | Note |
|---|---|---|
| J-5811 | Lab: test the identity Critic (P-0008) on a different model, with planted faults | different model for the Critic; D-1443 waits on it |
| J-5847 | Lab: run the planted wrong-recall test (memory correctness check, part A) on a judge seat | one judge seat |
| J-5900 | Judge replay of tightened watershed classifier on 58 born candidates (D-1263) | :11439 + :11440 only |
| J-5103 | J-4147 follow-up: gemma4 :11439 arm of R1 order replay | :11439 gemma |
| J-5130 | Part 3 second judge (gemma4:12b) and kappa vs 0.60 bar | :11439 |
| J-5131 | Teaching-to-synthesis: second-model applicability judge (gemma) or founder labels | :11439 or founder labels |
| J-5188 | Build specificity (negative-control) check for the grounding Q1 judge before any port | :11439 and/or :11441 |
| J-5641 | Lab: replay the Lane 2 metaphor judge on the 33 J-4872 passages to find why it misses every figurative one | metaphor replay (live judge now off, D-1433) |
| J-5704 | Lab (Du down): falcon coherence judge flags ordinary place moves as incoherent, replay against a second family | coherence replay (live judge now off, D-1433) |
| J-5141 | Fix the social-cognition refs_earlier judge: first judge votes true on 54 of 56, panel agrees with blind hand labels on 11 of 30; also remove the _clip cuts in its prompt builder | refs_earlier judge |
| J-5779 | Echo vs enactment: try a two-step check or another judge model | second judge model |
| J-5319 | Decoupled hub labels for 20 v2 valence-shadow retrievals (F-6232) | decoupled hub labels |
| J-5094 | Lab: finish v3 metaphor panel on remaining 173 ticks for full-frame precision (J-3401 follow-up) | metaphor panel, 173 ticks |
| J-5198 | Lane 2 empty-prone payloads: which percept feature flips empty to non-empty (ablation replay, from J-5037) | Lane 2 ablation (:11444 on Ramses) |
| J-5871 | Lane 2 MADE line: three-arm replay (old / MADE only / MADE + figure-gated tolerance) with noise repeat | Lane 2 three arm replay |
| J-5170 | Lane 2 break collapse: replay old breaks through current held/contradicted judge, label falsifiability of 6-minute sound predictions | Lane 2 break replay |
| J-3328 | T5 retrospective control arm: decoupled judge on recognised versus matched unrecognised answers (164 pairs plus null calibration) | 164 pairs |
| J-4688 | Label the 40 flagged address rows with a non-Claude local judge; build founder check sheet (all judge-positives plus a few negatives) | local non-Claude judge |
| J-4964 | Shadow motor-model: score a small model's act/muse reading of each thought against the dispatcher | small model, needs labelled set first |
| J-5102 | SOLIDIFY control arm: fill 2 unmatched probations, second control offset | SOLIDIFY control arm |
| J-5572 | Replay the J-3048 gold v2 set (attempts-log tension ids) through the resolves prompt variants | resolves prompt replay |
| J-5580 | Docket sealed-ruling experiment step 1: blind rulings on the 60-id sample, sealed (D-0859, D-1176) | sealed docket rulings |
| J-4518 | Second-reader labels for the J-3048 tension gold set (F-4387) and re-score | second reader labels |
| J-3344 | J-3142 option 2: agency-over-time on ordinary self-stance thoughts, two different-family coders (the deferred Adler test) | two different-family coders |
| J-2928 | Lab: continuity input for Grand Work parts (stop restating the carried tail) (P-0029) | Grand Work continuity lab |
| J-5107 | Lab: finish J-3593 social backfill (2213 rows, ~49 h) and re-cut the voice set | about 49 h, long |
| J-5099 | Study notes wrong-referent: widen pool (notes in subfolders) and window, remaining sample | study note referent |
| J-4721 | Rail C pool repair 3: frontier concreteness check and reading-pool verification, then non-Claude re-judge | non-Claude re-judge |
| J-5695 | tiny_bonsai follow-ups: targeted control vector and downstream answer-quality test (offline, Du down) | tiny Bonsai |
| J-5089 | Drawing hand: one render under real hub contention, 16 vs 32 threads | render under hub contention (hubs up) |
| J-2900 | Offline A/B of the dreamer's schema and phase-note wording (movement pegged, 'find myself' openings) | :11442 dreamer wording A/B |
| J-5215 | Dream collision offline A/B (flag off vs on, same seeds, commit=False) | :11442 dream A/B |
| J-4657 | Ramses hub: forward logit_bias/schema options and test as the fix for the wonder-avoid empty-reply fault | Ramses :11444; founder must copy the hub patch there |
| J-4131 | Finish mixtral arm of J-3411 judge calibration | Ramses :11438 mixtral (off the panel since 11-25) |
| J-5115 | Lab: finish cur_mixtral full-size run (dwell-release judge, option B of D-1092) | :11438 mixtral run |

### 5c. Needs the founder or his hands

| Job | Title | Note |
|---|---|---|
| J-5033 | Run MoE seat benchmark P1+P2 with moe_seat_benchmark.py (Du down) | needs hands (Du down, BIOS values). Gemma-26B and Qwen3.6-35B label runs done (F-6903); gpt-oss-20b owed |
| J-5896 | Stop yi:34b reload thrash: longer idle-unload or sequential prefetch of the blob (disk pegged for minutes) | RAM against load time; see questions |
| J-4928 | Ramses :11444 deepseek-r1 stops near 1,075 tokens; record Mixtral's real quant and the DIMM layout | Ramses side facts |
| J-5854 | prompt_seat_routing P2: one week of shadow rows scored per prompt (first moves P-0008, P-0037) | one week of shadow rows; seat moves are per-prompt rulings (D-0876) |
| J-5087 | [DEFERRED: second_voice_judge] Second-family or founder labels for expressed valence; decide D-0671 call 2 on hand labels | second-family or founder labels |
| J-5111 | [DEFERRED: second_voice_judge] Founder call: guidance judge volume too low to quote a rate (about 5 judged/week) | judge volume call |
| J-4278 | [DEFERRED: second_voice_judge] LOD shadow read: judge >=100 live pairs and rule LOD within-tier vs full replacement | deferred to second_voice_judge |
| J-4450 | [DEFERRED: second_voice_judge] Label + score the 40-case blind deed-link sheet (after J-4449) | blind labels |
| J-3522 | [DEFERRED: second_voice_judge] Read J-3100 judge-retry effect: re-asked rulings resolved vs lost, extra JUDGE_1 load; then flip JUDGE_RETRY_ON_TIMEOUT | flip of JUDGE_RETRY_ON_TIMEOUT |
| J-5167 | Finish J-5120 idle ask read: classifier run and founder read of 20 | founder read of 20 |
| J-5171 | Founder read of consolidation shadow judge flags (D-0566, P-0126) | founder read (queue says ready) |
| J-4584 | [DEFERRED: second_voice_judge] Founder read of 3 tiebreak-overruled consolidation wisdoms | founder read (queue says ready) |
| J-5566 | Founder blind labels (~60) to validate World Ledger cue-form would-block | about 60 blind labels |
| J-5732 | Head-to-head memory benchmark: Du and Mem0/Zep/Hindsight arms on memory_bench (needs download yes and Du down) | download yes |
| J-5275 | Positioning audit Phase 3: memory lifecycle benchmark subsets on a store copy (needs Du down); feasibility note first | feasibility note exists; downloads need a yes (D-1414) |
| J-5676 | Read the record-only take rows (take_reads_state) | Travis owns the take_reads_state flip |
| J-5677 | Read the record-only second look rows (second_look_record) | Travis owns second_look_record |
| J-5638 | after the founder restarts the :11442 hub: check the 16384 window, RAM and long-compose quality | needs hands after hub restart |
| J-5761 | Flip and read: essay source labels (founder launcher line, then 3 capstones) | launcher line |
| J-5726 | Watched restart: apply the flips ruled in D-1255, D-1256, D-1257 (no job held them) | watched restart flips |
| J-4705 | Stand up lab-only resident falcon3/gemma hub so lab jobs avoid :11440 (D-0925 part 1) | needs founder OK and RAM headroom |
| J-5387 | Factory flow: design talks for the items not built (self-assent, Visitor and school judge, study calls, workshop reader, canon backfill) | design talks |

### 5d. Blocked on a restart or on live data

| Job | Title | Note |
|---|---|---|
| J-5895 | Hot lane ServerDisconnectedError burst on 12-11 (149 vs 1-4 a day): find the trigger | in progress; --cache-ram 2048 and error line need a boot |
| J-5894 | Read data/critic_replies.jsonl: reject rate vs prior 500 calls, after the J-5892 log line is live | Critic reply log |
| J-5888 | Night likelihood sensor, shadow (D-1429): core/night_likelihood.py + one call in night_arrivals | first night read |
| J-4938 | J-4350: read dreamer RAM-GUARD(shadow) hub log vs hot_ollama slow probes (D-0761 week read) | after J-4937 |
| J-4893 | Re-measure nodes.dream_node failure rate on :11442 after the J-4481 1500 s budget (7 live days) | dreamer failure rate |
| J-5861 | Re-read Judge2 :11440 failed share on a boot where the hub is up (12-09 boot read void: hub refused connections) | :11440 failed share |
| J-5286 | Judge seat reliability: re-check the 10 pct defeater over 7 clean days on :11440 | 7 days with traffic |
| J-4595 | Re-measure hub1 unavailability over D-0815's live gating window | live-hours gate |
| J-4870 | D-0815 one-week defeater check after judge gate flip | live-hours gate |
| J-5634 | Turn on stand_batches and read the batched stand judge | stand_batches switch already on |
| J-5648 | Confirm a common_ground LLM shadow row after the boot carrying J-5575 | common_ground row |
| J-3553 | Read Lane 2 prediction_claim_class after restart; hand-check the class rule (J-3101 follow-up) | live hours |
| J-3557 | P-0006 shadow judge: read episodic_buffer_judge_shadow.jsonl at 100 rows vs buffer coherence | shadow rows |
| J-3568 | Follow Line b judge still pegged (96% yes): post-restart read of b after the J-2969 judged-set fix | Follow Line b read |
| J-3567 | Read Lane 2 incoherence_by_move after the J-3126 restart (P-0111) | coherence judge off, read saved inputs (D-1433) |
| J-3638 | Read critic_shadow_alongside.jsonl once 50 rows with judge_ok True exist and re-grade the decomposed critic (post J-3089) | critic shadow rows |
| J-3538 | First read of the P-0088 outcome row and shadow grader: base rates, control hit rate, reconcile (J-2890 acceptance) | ground grade rows |
| J-3632 | Read the felt capstone rating after J-3081 restart: lane stability, unrated share, spread | capstone rows |
| J-3743 | Post-restart check: Critic reply parse and reject rate after J-2834 prompt hygiene | marked in progress, gate 0/200 |
| J-3526 | Read the hedge-agreement shadow: AUC of low agreement vs Critic rejection and provenance grade (>=600 rows) | hedge shadow rows |
| J-3621 | Read the urgency shadow: does deterministic urgency stay inside the model's range? (D-0682 defeater) | urgency shadow rows |
| J-3441 | D-0627 phase 1 read: report the refinery faithfulness pass rate at 60 judged insights | 53 of 60 |
| J-4872 | Hand-label ~100 flag-arm metaphor verdicts, report flag-arm precision (F-3837) | 25 of 100 |
| J-5142 | Pre-speech latency second read: confirm the lane-waiting rise since 11-24 on 20 more human rows (typed against quit message) | 49 of 51 |
| J-5155 | Re-read the estate-ask shadow under the tightened gate (20 rows with gate_version J-4995) | 8 of 20 |
| J-5553 | Log the raw settled value on follow_line delivery ticks | follow_line rows |
| J-5558 | D-1217 c: stop the grounder too, after 14 days of the pass 3 skip | 14 days of skip |
| J-5574 | Read the Lane 2 self-sound shadow log (J-5483) and rule on promoting the tag | 50 of 500 |
| J-5762 | Confirm the real hub error text on the next ungraded essay (F-6567) | next ungraded essay |
| J-4480 | Re-read Lane 2 cup at 20 judged breaks; trivial filter gap; cup report ride count | Lane 2 breaks |
| J-5324 | Lane 2 Curiosity wonder field weekly read (post F-6240 baseline W-1 0.753, W-1lex 0.208, W-3 0.306) | weekly read |
| J-4121 | D-0624 30-probation check of the theme-aware SOLIDIFY judge (post-restart) | probation rows |
| J-5587 | tiny_bonsai: re-read surprisal_prior calibration at about 200 judged pairs | not before 12-28 |
| J-4931 | Flip core/thermal.py WIND_SKIN_SHADOW at next Du restart, then read data/touch_percepts_shadow.jsonl after 14 live days (J-4335 defeater) | flip then 14 days |

### 5e. Stale or superseded (not closed)

| Job | Title | Note |
|---|---|---|
| J-2951 | Replace or recalibrate the pegged self_interrogation genuine judge (P-0042, F-3642) | D-1413 says stop judge variants, grade by consequence; D-1432 switched the judge off |
| J-3208 | Implement D-0598: shadow-log hollow verdicts from the repaired genuine judge; re-baseline the Lane 1 endpoint | depends on J-2951; same rulings |
| J-5382 | Judge charter audit: for every judge, its purpose and what it can, does, should and could receive and where its output goes | docs/reviews/judge_charter_audit_2026-12-09.md appears to be this deliverable (not compared line by line) |
| J-5132 | Follow line review: is it doing its job? Self-grounding, first-sentence cuts, findings read as known | review done 11-28 (question_cargo state); rulings D-1419 to D-1427 |
| J-4604 | Condensed-thought judge rerun once Ramses judge hubs are back (concurrency 1-2, retry nulls) | waits for Ramses JUDGE_1; seat moved to :11440 (D-1039). The need for a bigger judged sample lives on in D-1439 |
| J-3476 | Lane 2 coherence: labelled fixture and a judge that discriminates (founder: sharpen, J-3435) | Lane 2 coherence judge switched off (D-1433) |
| J-5285 | Third closure-gate/lookup read before kill criterion | closure gate switched off (D-1433) |
| J-5714 | Measure control vector vs worded mood on qwen3.5:9b (Du down; waits on D-1324) | D-1324 parked it |
| J-5292 | Founder go: WONDER_REASK flag on (shadow re-ask, J-5061) | WONDER_REASK already flipped (commit 79fa3b3b); only the read is left |

## 6. Plans

| Plan | Stage | State for this work |
|---|---|---|
| decoupled_judge_pattern | shadow | Ready: J-5907, J-5908. Panel is one voter (D-1445). Saved judge inputs wait for a night queue (D-1441) |
| moe_seat_benchmark | designed | Needs hands (J-5033). Incumbents in the doc are stale; D-1415 says restate them offline first (no job found for that step) |
| prompt_seat_routing | partial | Ready: J-5852, J-5853. P1 built, seat_resolver off. Hot lane is llama-server (D-1422) |
| du_prompt_model_benchmark | partial | No seat change; more evidence first (J-5296) |
| prompt_writer_llm | designed | After J-5033 (J-5326) |
| judge_seat_reliability | designed | Restart (J-5286). J-4705 needs founder |
| J-4350_dreamer_ram_guard | built, off | Ready: J-4937; then J-4938 after a week |
| lane_scheduler (job slug; pulse_manager_wiring_plan card says deferred) | none found as a live plan doc | J-5895 in progress, J-5896 founder |
| ramses_second_tier | live, frozen | Only J-4928 (founder, Ramses) |
| followline_structured_judge | staged | Founder section 7, then offline comparison after J-5033 |
| question_cargo / follow_line | live | Ready: J-5863, J-5551 |
| follow_line_why_redesign | no state block | D-1427 retires the stop; the later D-1435 asks for a stricter check and retest (question 3). No open job found for that retest |
| second_voice_judge | designed | Lab J-5785, J-5741 (D-1334: panel stays until tried; D-1438: redesign the objection step) |
| second_voice_paths | shadow | Founder flips, then reads J-5676, J-5677 |
| self_interrogation | shadow | Judge off (D-1432); consequence grading ruled (D-1413) |
| sleep_as_a_mode | shadow | D-1446 to D-1448 ruled; no open job for 4b |
| factory_flow_plan | partial | Switches on; after-flip reads owed (restart) |
| judgement_visitor | designed | Founder hand read |
| tiny_bonsai_tricks_benchmark | partial | J-5695 (lab), J-5587 (12-28) |
| common_ground, teacher_grade, code_hand | shadow / live / partial | Waiting on a boot |

Prompt registry: 29 judge rows (6 LIVE, 2 LIVE-PROVISIONAL, 7 SHADOW, 3 WRITE-ONLY, 9 DORMANT, 2 RETIRED). `check` reports every site registered, with warnings.

## 7. Not verified

- Scope came from a word filter over the 398 not-done jobs plus hand sorting; a judge job worded another way can be missing. Shadow reads with no judge or model content were left out.
- Most job briefings were read by title and first lines only; "ready" was not tested by starting the job.
- Row gates in 5d come from job_queue.py list where shown; live-hour gates were not recomputed.
- The hub servers' request serialisation, CPU use under load and RAM now were not measured. Ramses was not contacted.
- Which of D-1427 and D-1435 the founder means to govern.
