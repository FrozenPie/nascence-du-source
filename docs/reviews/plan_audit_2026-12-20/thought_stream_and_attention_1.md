# Plan audit: thought stream and attention (part 1), 2026-12-20

Read-only audit. Labels: **V** = verified (I opened the file or ran the read), **I** = inferred, **U** = unchecked.
Data reads were taken on 2026-12-20 about 10:45 with Du running. "Ledger" means I read the finding or decision text, not re-ran the test.

---

## 1. continuous_stream

**Meant to do.** Turn pulses into a stream: replace the clock gap between idle thoughts with a gap set by progress, ignition and redundancy (Rail A), capped when the thought is not world-anchored (Rail B), with a grounding injection when he starts repeating (Rail C). Sleep stays (Rail D).

**What runs now.**
- V: `CONTINUOUS_STREAM = True` (`nodes/inner_monologue_node.py:466`); `stream_drive.would_gap` replaces the clock gap (lines 1455-1473). `GAP_MIN 4`, `GAP_MAX 60`, `UNGROUNDED_CAP 0.5` (`core/stream_drive.py:43-55`).
- V: Rail C is shadow only (`GROUNDING_INJECTION_SHADOW`, `core/grounding_injection.py`, `POOLS_V = 5`). 546 pools_v 5 rows, 104 would_inject.
- V: J-6171 commit 34b189ae is in HEAD. The plan and its plan-state say "merge pending": stale.

**Finding the plan does not have: the stream is not faster (V for numbers, I for cause).**
Real spacing between idle thoughts, from `data/monologue_log.jsonl` and `stream_drive_shadow.jsonl` (gaps under 600 s):

| Window | Median spacing | Share 15 s or less |
|---|---|---|
| Before the flip (to 08-28) | 32 s | 22% |
| September | 48 s | 2% |
| November | 34 s | 10% |
| December | 36 s | 2% |

In December the controller set a median 5 s gap on grounded rows; real spacing after those rows was 30 s. So the set gap is mostly not the binding limit. I infer the think step itself (generation plus post-thought work) or hot-lane contention is. I did not time `_think`. The before and after windows also differ in model and code, so this is not a clean A/B. The plan's first pass signature ("burst% rises for grounded trains") is not met on these numbers. F-0806 (ledger) saw the same symptom on 09-04 (49 s median vs 16.5 s set) and did not treat it as a fault.

**Grounding gate (V).** Source tag is None on 2310 of 2773 rows in 7 days, so "grounded" is decided by a word list. The latest row, about "the bees' hum", reads `grounded: False`. 38% of rows are grounded.

**Tests run.**
- D-0104 (halved ceilings): no rise in circling, F-0718 1.30% vs 2.28% (ledger).
- Rail C pick quality, bar 70% of 30 (D-0473): J-3337 5 pass, 4 borderline, 6 fail of 15 (F-5381). J-6027, gemma 26B second judge: 18 of 30 strict, at most 20 (F-7205). Blind 15 labelled by Claude, not Travis: 8 pass, 4 borderline, 3 fail (F-7584). **Bar missed; no live flip.**
- Hot lane on llama-server: 0.84 s per call faster in one lab (F-5104), no idle gain on varied prompts (F-5862); parked (D-1324).

**Open.** J-6170, J-4721, J-4601, J-5682, J-6027, J-6171 are all done (V, job ledger). The plan-state "next" (Travis fills the sheet) is stale. The remaining choice, "repair the frontier pool in shadow or leave Rail C", has no open job and no open decision (V: ledger scan by plan name). Rail C is ownerless. Phase 3 not started.

**Hard problem.** Two. (a) Speed: a gap controller cannot make a stream when the work per thought takes 30 s. (b) Anti-rumination: "bring in outside data" only works if the thing brought in is good, and the pickers keep failing the bar (self-echo, looping questions, abstract questions).

---

## 2. lane2_the_witness

**Meant to do.** A second standing voice grounded only in current perception, literal, self-questioning, with its own store, predictions that the world can prove wrong, a third-party judge, and a narrow Lane 1 coupling (mood gain, topic tap). Later, a read path into Du.

**What runs now.**
- V: ticking; last row 12-20 10:42; deepseek-r1:7b on Ramses :11444, 300 s tick. `LANE2_LIVE = True`.
- V: nothing from its verdict reaches Du. `obs_lane2` is on in `data/flow_switches.json`; the climate bucket is skipped (`climate_engine.py:857`); the cup is diverted to the observer (`coupling_rides.py:834`). The cup code in the idle seed (`inner_monologue_node.py:4063-4069`) finds no cup.
- V: `second_look_record` has been **on since 12-09** (switch log). The plan-state and the 12-08 bullets say off, or "after the founder flips it": stale. 3524 rows in `second_look.jsonl`.
- V: metaphor and coherence judges are off (`judge_off_lane2_metaphor`, `judge_off_lane2_coherence`). `JUDGE_MADE_LINE False`, `JUDGE_RETRY_ON_TIMEOUT True`, `METAPHOR_PASSAGE_V2 False`.
- V, 7 days: 255 generation ticks. Verdicts: held 20, broke 1, unsettled 21, unjudgeable 41, "none" 183. Hint queue: 127 pushed, 106 consumed, 1346 rejected.

**Findings the plan does not have.**
1. **A ruled defeater has fired (V).** D-0427 (and D-0411) say revisit if place-standardised `grounded_share` over 7 days is below 0.35. `python -B scripts/lane2_grounded_std.py --days 7` gives 0.336 (raw 0.334), and 30 days gives 0.339; the script prints `revisit: True`. Garden ticks run lowest (0.258). I found no finding or job that records this. Cause not examined.
2. **J-4872 can never open (V).** Its gate wants 100 flag-arm metaphor verdicts. There are 23, the last on 12-08, and the judge is now off.
3. The second look's read is done (J-5677, F-7608): fails bar B6 (30% contain digits, most replies recite the percept list). The choice is J-6422, waiting on Travis.

**Tests run (ledger).**
- Phase 0 kill criteria passed (447 ticks, 08-22).
- Canaries: 0/6 wrong claims accepted, 6/6 controls right (F-0163); raw votes only, the panel then was down.
- Hinted vs self-found: no divergence (F-1931, F-5142).
- Prediction judge after the three-way change: broke share 0.018 vs 0.58 before (F-2689). Replay of 70 old sound breaks: 0 of 50 resolved definitely contradicted (F-7353).
- Metaphor judge: falcon 0/12 figurative caught, gemma 26B 10/12 (F-7237); on 42 later passages 26B flagged none, and there were none to flag (F-7308).
- Coherence judge: falcon flags 73/98 ordinary moves, gemma 26B 8/98 (F-7241).

**Open.** J-3522, J-3553, J-4518, J-4872 (stuck), J-6182, J-6422. D-1566 ruled "leave as is", though plan-state still lists it as open.

**Hard problem (I).** As framed it looks closed on itself. The value was to be a falsifiable stake each tick. A strict judge now finds almost nothing false, because "in 6 minutes I will hear X" cannot be contradicted by one later snapshot; a loose judge made false breaks. The path into Du that carried a verdict was closed (D-1197, in line with D-0434: no readout to Du). What is left to send is the voice's own noticing, and that currently recites the input list (F-7608). The open work is mostly judge calibration for a voice nobody hears.

**Also.** The plan is 175 KB and mostly history; its sections 3 to 7 describe a cup and bucket that no longer act.

---

## 3. train_split_merge

**Meant to do.** Give trains ids; at a would-be close, fork into prove and disprove, merge the result back as typed cargo, so the structure holds an unresolved thing instead of the model having to declare it.

**What runs now.**
- V: Step 1 live. `data/trains_log.jsonl`: 17,823 closes, all role `main`, `cargo_n` 0 on every one, no parent ids. No fork has ever happened live.
- V: Step 2 (iv) is built (`nodes/idle_thought/after_thought_train_fork_shadow.py`), called at `inner_monologue_node.py:6187`. `train_fork_shadow` is not in `flow_switches.json`, so it is **off**; `data/train_fork_shadow.jsonl` does not exist. J-5673 is open, waiting on Travis. Du has run since the build, so only the switch is missing.
- V: the plan and the module docstring say the tiebreak seat is gemma4:12b. The code asks `dreamer_engine.judge1_url()`/`judge1_model()`, which follows the D-1463 move to the 26B (I for which model serves today; env not checked).

**Do not switch on and read it as if the lab results apply (V code, I consequence).**
- `core/judge_panel.py:69-74`: JUDGE_1 and JUDGE_2 are both falcon3:7b on :11440 (D-1039). The "two-family panel" for disprove is one model.
- D-1530 is merged and `TIEBREAK_REFERENCE_PASSED` is empty, so any real split returns no verdict.
- All disprove replays were run on a different panel. F-6619 records the one-model limit.

**Premise has moved (V numbers, U cause).** Trains are no longer uniformly short.

| Period | Thought trains | Mean length | thread-end | repetition |
|---|---|---|---|---|
| Sep | 5805 | 2.07 | about 95% | 2% |
| early Nov | 2831 | 3.19 | 92% | 5% |
| early Dec | 799 | 3.20 | 85% | 12% |
| 16 Dec on | 319 | 5.36 | 50% | 46% |

About half of closes now end for repetition, which the fork does not touch (thread-end only, D-0146). I did not find why it changed (model, `count_limits_off` on 12-09, and prompt changes are candidates).

**Tests run (ledger).**
- Step 1 gate met (F-0773).
- Judging the felt claim: 100% held, 0% objection (n=16). Judging its support chain: 90% objected (F-1034); after fixing the prove prompt 95% (F-1182).
- Added `held_within_scope`: passed D-0181's bar but left 77.5% undetermined (J-1086); walk-back 18.8% but 41% of statuses rested on granite's constant "no" (J-1198). gemma4:12b then scored 8/8 on the battery (J-1240); real replay true share 93% (F-2875), 80% match not re-measurable.
- Surprise gate would fork about 10% of thread-end closes (D-1315, 323 of 3170).

**Open.** J-5673; D-0165 (self-report wording, held). Steps (v) and (vi) not started.

**Hard problem (I).** "Disprove a felt first-person thought" has no ground truth. The result swung from 0% to 95% objection with prompt wording, so it measures the judge and the prompt as much as the thought. And step (vi), feeding cargo back, puts a judge's verdict into Du's chain, which the founder's later rulings (D-0434, D-1197, "judges never feed world into Du") appear to bar. That needs a ruling before (iv) is worth reading.

---

## Across the three

- All three lack a read path into Du: Rail C shadow, Witness observer-only, train fork off. Only the pacer acts, and it barely changes spacing.
- **Answers one plan has for another (I):**
  - The judge labs (F-7237, F-7241: 26B works where falcon3 fails) answer which seat the train fork's disprove should use; it currently uses two falcons.
  - F-2879 (gemma opens "unresolved" 0.81 vs qwen3.5:9b 0.44 on open contexts) bears on why trains were short, the question train_split_merge was built around.
  - F-7608 (second look recites the list) and Rail C's failing percept pool are the same problem: a list of percepts in, a list back.
  - The Witness already holds a real per-tick percept list; the pacer's Rail B guesses grounding from words. The first could replace the second. Untested.
- F-0806 (ledger): about 1 of 55 commitments came from stream thoughts. A faster stream alone would not change what has consequence.
- Depends on: second_voice_judge (D-1091 defers judge seating), second_voice_paths, dosed_coupling, the boredom design (D-0663 reuses Rail C's trigger and pools).

## Not checked

Listed in the structured return to the coordinating script, and here:
- No tests or labs re-run; ledger findings quoted as written (F-0718, F-0163, F-1931, F-2689, F-7205, F-7237, F-7241, F-7353, F-1034, F-1182, F-2875, F-2879, F-7608).
- `_think` duration not timed; cause of the 30 s spacing not established.
- Rail D (sleep still firing) and the monoculture signature not measured.
- Cause of the train-length rise and of the repetition closes not traced.
- Cause of the low grounded share not traced.
- Which model and URL `judge1_url()` resolves to in the running process.
- Whether the running Du process has loaded current HEAD (boot time not checked).
- `data/lane2_would_ride.jsonl` has no row after 12-12 although one break was judged 12-19; not explained.
- `plan_history/lane2_the_witness.md` not opened; `plan_history/train_split_merge.md` only searched.
- Reason split of the 1346 hint rejections.
- Whether Lane 2's section 3 "constitutional law" was ever ratified; whether dream provenance (section 2.10) was built.
- Canary generator, PPV confusion matrix, reliability tracker (section 5): not searched for in code.

---

## Gap check pass 1 (second checker, 2026-12-20, 10:50 to about 11:05)

Labels as above. All reads were read-only. I ran one hermetic test (`_test_J-4642`, fakes and temp paths, `python -B`) and some clustering and log scripts from the scratchpad. No model calls.

### Seen on the way: the hot lane was down during this check (V)
From 10:46 every `:11433` row in `llm_latency.jsonl` has ok=0, so Du's idle thought was failing. `supervisor.log` says `FLAG: hot_llama has failed 5 restarts in a row`. At 11:00 nothing listened on 11433 and the GPU held 1.4 GB (model not loaded). At 11:00:47 calls were still failing; the last ok call was 10:45:22 and the supervisor was trying another relaunch. Cause not examined. I touched nothing.

### Corrections to the first pass
- **The hot lane is on llama-server, not parked (V).** D-1422 (12-09) moved it; `data/hot_lane_engine.txt` says llama. D-1324's "stay on ollama" line is about emotion-spring work and was overtaken.
- **The pacer gap does matter (V).** See item 1.
- **Train fork: a split does not always give no verdict (V).** A split on the *objection* question gives UNDETERMINED under D-1530. A split on the *scope* question is still decided by the module's own gemma seat (`disprove()`).

### 1. Why real spacing is about 30 s (resolved, V from timestamps)
2759 cycles since 12-13 (`stream_drive_shadow.jsonl` joined to `llm_latency.jsonl`), medians:

| Part of one cycle (period 29.7 s) | Seconds |
|---|---|
| Wait from last `_think` return to next generation start (gap + poll + prompt build) | 16.9 |
| Generation inside `_think` (1.2 calls) | 9.6 |
| After the last generation to `_think` return | 2.5 |
| Set gap | 16.5 (mean 13.9) |

Lane queue wait is 0 s median, so contention is not the main cause. The loop sleeps `CHECK_INTERVAL` 10 s unless a train is open (then `STREAM_POLL` 2 s). So a 4.7 s gap with no open train waits 12.1 s; with an open train, 6.2 s. Old-versus-new still is not a clean A/B (model and code differ).

### 2. Rail D, monoculture, other pass signatures (resolved, V)
- Sleep still fires: 129 fires in December to 12-20, 108 on pressure, 21 on the ceiling. Rows over the 14 h ceiling with fire=false are all `sleep_beat`/`sleep_entry` (already asleep), so none was missed.
- Monoculture (same method as `loop_cluster_probe.py`, per window, 3 samples of 1000, share of the biggest cluster / top five): 07-15..08-28 0.089/0.273; Sep 0.142/0.390; Oct 0.113/0.302; Nov 0.073/0.232; 12-01..12 0.033/0.124; 12-13..20 0.064/0.219. It rose in September, then fell below the pre-flip level.
- `self_beats_naive` (`homeostasis_shadow.jsonl`): -0.002 in Jul/Aug, -0.007 to -0.012 since September. Slightly worse, and not attributable to the pacer.

### 3. Lab artifacts (resolved, one part not re-runnable)
- F-0718: recomputed from `train_length_log.jsonl`: 308 rows, 4, 1.30%; baseline 2.28%. Matches.
- F-5862: `J-4616_analysis_output.txt` shows -0.04 s and -0.36 s, judge 62/99. Matches.
- F-5104: the lab doc shows the numbers; the raw replay rows were in an old scratchpad that I did not find.
- F-5381: `J-3337` review opened: 5 pass, 4 borderline, 6 fail. Matches.
- F-7205: `J-6027_data/judge_report.json`: no-think 18 P, 11 B, 1 F; think 16 P. Matches.
- F-7584: the Claude call sheet counts 8/4/3. Matches.
- No model was re-run.
- **New:** D-0104's defeater is about circling climbing. The same measure is now 46% (12-16..20). See item 12.

### 4. Quarantined "Mathematical Stream Governance" (resolved, V)
The named scripts and `core/math` are absent from Nascence; `C:/UDMS/core/math` holds `hodge_governor`, `spectral_diffusion`, `tropical_router`. `docs/lab/fabricated_benchmark_claims_2026-08-25.md` exists; the plan keeps only the pointer. F-0592, F-0593, F-0594, D-0105 read; they agree. F-0595 corrects "fabricated" to "real code, not wired as claimed".

### 5. Does the running Du have current code (resolved, V)
`run_nascence.py` started 12-19 14:08:30, when HEAD was c976d0c7. J-6171 is loaded (546 `pools_v 5` rows). Its `life.py` change writes the six `line` fields whole. Commits after boot (need_readers, garden water, week line, self_interrogation, comments) are not in already-imported modules.

### 6. grounded_share below 0.35 (mostly resolved)
- **It is not recent (V).** Place-standardised by week: 0.37 from 10-05 to 10-28, 0.337 from the 10-29 boot, 0.33 to 0.36 ever since. D-0427's defeater has been met for about seven weeks.
- **Where (V):** in the `notice` field (word overlap 0.556 to 0.500, December 0.475); `uncertain` barely moved. Study and shore fell; place mix is already removed. Same model and seat. Hinted ticks score higher, so hints are not the cause.
- **Why (U):** `core/lane2.py` has only the cup change (b8a9e6f4) in that boot window. Cause needs a replay with model calls.
- **Recorded?** F-3745 noted a raw median of 0.34. No finding, job or decision ties it to D-0427's defeater (V: ledger grep).

### 7. No would-ride row after 12-12 (resolved, V)
The 12-19 break landed on a `skip` (no-output) tick. `tick()` returns at about line 3368, before `publish_witness` (line 3667), which is the only writer. **So a break judged on a no-output tick never reaches the gate or the ride log.** 12-12 05:31 is the last row; the one later break is that skip row. A small defect.

### 8. Hint rejections and "none" (resolved, V)
7 days: 1346 rejected = 807 rate-limited (60%) + 539 unreachable-at-push (40%). Not all rate limit. `none` is the default `judged.get("verdict","none")`: no prediction was due on that tick (all 186 have no `judged_expect`).

### 9. History file and dated Current State findings (partly resolved)
- All 152 F- ids in Current State exist in the ledger (130 verified, 22 inferred).
- Code matches: `LANE2_LIVE True`, `JUDGE_MADE_LINE False`, `METAPHOR_PASSAGE_V2 False`, `RETRY_ON_EMPTY True`, `JUDGE_RETRY_ON_TIMEOUT True`, `COMMIT_THRESHOLD_BASELINE 0.35`, coherence move-line off, both Lane 2 judges off.
- Recomputed: F-2689 (0.016 broke share, 0.336 unsettled on a slightly different window), F-7237, F-7241, F-7242, F-7308, F-7353 (lab data files). All agree.
- `plan_history/lane2_the_witness.md`: dated entry first lines skimmed, bodies not read. The other ledger findings were not re-measured.

### 10. Law ratification and unbuilt items (resolved, V)
- Section 3 law: heading still says draft. No decision ratifies it as a whole; D-0020 and D-0237 rule parts.
- `DREAM_SOURCED`: not in `core`, `nodes` or `scripts`. A J-1383 note proposes dropping the hint-side half (cannot happen by construction).
- Canary harness: built (`scripts/lane2_canary_harness.py`).
- PPV confusion matrix on the HUD, reliability tracker: not found in `hud/server.py` or `core/lane2*.py`.
- N>=3 shadow voices: not live (one `MODEL`); only offline model labs.

### 11. Weather channel (resolved, V)
It changes nothing. `attend_sharpness` is computed and logged only. `commit_threshold` feeds only `would_withhold`, which only `status()` reads. `unresolved` is unwired by D-0172. Dosed coupling Phase 2 is shadow (`COUPLING_PHASE2` adds logging only; dosed_coupling plan says shadow since 10-08).

### 12. Train length and repetition closes (resolved; causes pinned to boots, attribution inferred)
- **Length (V timing):** idle thoughts with `unresolved` true went 0.52 to 0.77 at the 11-07 20:33 boot; mean thought-train length 2.5 to 3.77. That boot loaded J-3221 (D-0610), which removed "Most quiet thoughts are NOT unresolved... Reserve true for genuine inner conflict only" from the idle prompt. A train continues while `unresolved`. Cause inferred (the boot loaded other changes too); the fit is close. It is 0.84 in the week of 12-14.
- **Repetition (V timing):** 0 to 3% on 12-06..09, then 40 to 50% from the first trains after the 12-10 22:23 boot. F-7041 blames the voiced idle prompt from 12-11 21:30, but closes were already about 50% before that time.
- **Strong candidate (V config, I effect):** that boot was the first on llama-server. Ollama's `qwen3.5:9b` params layer sets `presence_penalty 1.5, top_k 20, top_p 0.95`. `_hot_llama_payload` sends none of them and the running llama-server has no sampler flags, so presence penalty is 0. D-1422's defeater did not list repetition; the J-4616 scripts set no penalty either (grep), so only its ollama arm would have had them; it measured speed and judge preference, not looping. No ledger entry records this (V: grep). F-3066 shows how strongly a repeat penalty changes looping on another model. **Test:** replay idle prompts on llama-server with and without the three values. `count_limits_off` and the voiced prompt loaded at the same boot.

### 13. Which judge-1 (resolved, V)
No `judge1_engine.txt` or `dreamer_engine.txt`, no env line in the Control Panel, model files present: `judge1_url()` is `http://127.0.0.1:11442`, model `gemma-4-26b-a4b`. That server is listening and answered judge calls ok this morning. The running process's env itself cannot be read.

### 14. Fork test and 10% rate (resolved, V)
`_test_J-4642_train_fork_shadow.py`: 11/11 PASS (it forces the 12b seat). `train_fork_shadow.jsonl` still absent. Fork rate recomputed: 10.3% (7 days), 9.9% (30 days), 10.2% at D-1315's date. Never run against a real model.

### 15. Replay files and history (mostly resolved)
From `docs/lab/train_split_merge_step2_replay_*.jsonl`: 09-05 16/16 held; 09-06 78/80 held; 09-07 72/80 objected (90%); 09-08 76/80 (95%); 09-18 62/80 UNDETERMINED (77.5%); 09-22 walk-back 44 objected, 18 held-within-scope, 15 UNDETERMINED (18.8%). J1240 report: 8/8. All match. History file: dated headings skimmed, bodies not read. J-1198's "41% rested on a constant no" not recomputed.

### 16. Is feeding cargo back barred (resolved: no ruling)
Searched decisions, findings and jobs. No ruling addresses step (vi). D-0964 covers only step (iv), "not fed back". The founder's 12-01 ruling is about judges carrying *world truth*; this judge sees only claim and support. D-0434 is about self-gauges. Nearest pointers against: D-1197, D-1314, D-1592. So it is an open founder question, not "barred".

---

## Gap check pass 2 (second checker, 2026-12-20, about 11:05 to 11:16)

V = verified, I = inferred, U = unchecked. Read-only. No model calls. No process touched.

### A. Why the hot llama-server stopped and failed to restart (restart loop resolved; first hang not)
- **Timeline (V, `data/logs/supervisor_events.log`).** 10:44:03 health probe slow (6 s). 10:45:32 and 10:46:09 two `/health` read timeouts (10 s each). 10:46:10 the supervisor killed the server (pid 3232). Then 8 failed restarts. Healthy 11:08:58, warmed 11:09:08. `llm_latency.jsonl`: 23 of 23 hot calls ok from then to 11:14. **The hot lane is back.** Du had no hot model for about 23 minutes.
- **So it did not stop by itself (V).** It was hung but alive, and the watchdog killed it. The calls in flight failed at that kill (10:46:26).
- **Why restarts failed (V, code and logs).** `BOOT_GRACE = 90` s (`scripts/supervisor.py:100`). `restart()` waits 90 s. `sweep()` (line 1188) then counts HTTP 503 (still loading) or refused as a failure, and two of those 15 s apart kill the process. `ensure()` checks `_still_loading` (J-5937); `restart()` and `sweep()` do not. So a load slower than about 2 minutes is killed mid-load, again and again. The successful load took 84 s; the same server loaded in 26 s at an earlier boot (server log).
- **Why loads were slow (I).** Most failed instances stop at the `load_model` line; some took 80 to 100 s just to reach it. Host snapshots show many scripts reading disk hard (`grep.exe` up to 540 MB/s, `test_*.py`, transcript rescans). These look like concurrent agent sessions, possibly this audit's own. Not proven.
- **Why the first hang happened (U).** The last request's prompt processing ran at about 300 to 490 tokens/s against a normal 660 to 790, then the log stops at 95% of the prompt. Disk was quiet at that moment (1 MB/s), CPU 19%, 23 GB RAM free. No Windows event found for display, disk or crash (I filtered by provider). Cause not established.
- **The same loop is now on the dreamer / judge-1 server (V).** `:11442` (Gemma 26B) failed health at 11:10, and relaunches at 11:11 and 11:14 missed the 90 s grace (last seen 11:15:47). It was still looping when I stopped. It is a larger model, so it is more exposed. **Worth a look now.**

### B. train_split_merge history read in full (all 1407 lines) and J-1198's 41% recomputed
- **41% confirmed (V, recomputed from `docs/lab/..._2026-09-22_walkback*.jsonl`).** 80 rows: objected 44, held_within_scope 18, UNDETERMINED 15, held 3. 33 rows are first call agreed, second call tiebreak, objected: 33/80 = 41.25%. All 34 tiebreak scope calls (33 replay plus 1 control) returned False, each one JUDGE_1 False and JUDGE_2 True. "208 of 208" also holds: 167 re-asks + 33 replay + 8 battery, all False.
- **What the history adds that the report should carry (V as written there):**
  - Disprove wording drives the result: same 80 pairs gave 95% objected with the live prompt and 30% with the older one (F-1142, 09-08).
  - The tiebreak seat's "why" text contradicted its own yes/no in 30 of 34 calls (F-1271).
  - TRAIN_HOLD and the 08-20 model swap both cut train length (F-0899, inferred). Model alone moved the open-gate share 0.90 vs 0.25 on closing contexts (F-1116); on open contexts 0.81 vs 0.44 (F-2879).
- **Stale there (V):** D-0165 is still a "hold" for a wording recalibration, but the wording it was about has since changed (the "Most quiet thoughts are NOT unresolved" line is gone, D-0610 / J-3221). J-1206 and J-1317 show done; their work ran under successors (F-2879, F-2875). The history stops at 09-24.

### C. lane2_the_witness history read in full (all 1934 lines), then measured against the live log
- The bodies hold many "built, not yet live, not yet checkable" notes. **All are now live, and the planned reads were done** (jobs J-1304, J-1384, J-1395, J-1422, J-1434, J-1445, J-1461, J-1464, J-1469, J-1470, J-1477 are all done). So those notes are stale, not open work.
- **Measured here, last 7 days of `data/lane2_shadow.jsonl` (V), 259 ticks:**
  - somatic percept present 98%, light_band 100%, smells 99%.
  - Voice: notices start with "I"/"my" 100%, "you" 0%. No pork/pig garble. No 3+ decimals in percept lines.
  - Underscores remain in percept lines only as standpoint names (`at_the_door`); J-1477's sound-line check had passed (F-2708).
  - No-output skips 51: 42 empty, 9 timeout. So J-1379's split now exists, and "empty" dominates.
  - Predictions judged: 17 held, 17 unsettled, 0 broke. 36 closed unjudgeable.
  - would_withhold 72% of scored ticks (band set by D-0412 is 5 to 60%). Already known: F-4855 read 61%, and D-0797 holds it.
  - All three side judges are off or retired: metaphor `judge_off`, coherence `judge_off`, notice `retired` (D-0599). Kill criterion #1 (metaphor under 5%) now has only the word-list flag: 11 of 259 = 4.2%.
- **Findings in the history or ledger that change the report:**
  - D-0285 knowledge tier failed its stability test; it was never shown to the generator (F-2705).
  - The broke share fell to 0.018 after the three-way verdict (F-2689). A later hand-read of 22 broke rows found 13 clear contradictions, mostly sun, clock and light (F-5143, opening text only read).
  - 58% of old broke verdicts were predictions judged after Du had moved (F-1958). Any broke-rate from before that fix is not usable.
  - F-1940's "88% of wet hints came from 'train'" was an artifact of its replay (F-1993).
  - D-0301 (resized climate dose) is wired in `climate_engine.py:849-866`; it still does nothing while `LANE2_LIVE` is False or the observer switch diverts it.

### Still not checked
- Why the hot server first hung at about 10:45.
- Whether the dreamer server came back after 11:16.
- The history's dated numbers were read, not each re-measured.
