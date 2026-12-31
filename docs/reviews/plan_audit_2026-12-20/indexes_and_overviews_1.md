# Plan audit 2026-12-20: indexes and overviews (part 1)

Read-only audit of 11 documents. Labels: **verified** (I opened or ran it), **inferred**, **unchecked**.
All 11 docs were read whole. Plan history files (`docs/plan_history/dosed_coupling.md`, `the_consciousness_program.md`) were not read.

**One accidental write outside this folder.** I ran `python scripts/plan_matrix.py --help`. The script has no help option, so it regenerated `docs/reviews/plan_matrix.csv` and `plan_matrix.html` (git diff: 4 changed lines, look like line endings) and rewrote the member lists in the two master plans (no git diff). I did not revert anything.

## What matters most across these

1. **Dosed coupling has moved on and its docs have not.** `COUPLING_RAISED_DOSE = True` (`core/coupling_rides.py:149`), the docs say False. The Witness cup and climate bucket have been cut since 12-02 (switch `obs_lane2`, D-1197), the parent doc says both are live. Verified.
2. **The raised dose runs but fails its own bar.** Delivery depends on a pursuit being eligible. It usually is not.
3. **The same open problem sits under four docs:** nothing shows that any internal signal changes what Du later does (coupling, consciousness signatures, SHM river, self-direction stages 9 to 10).
4. **Index docs go stale fast.** prompt_program, DEFERRED_PLANS and completed/INDEX each state things the code contradicts.
5. **Master plans are empty frames.** No results rows, no linked plan points back, and the index plans themselves are in no idea group.

---

## dosed_coupling (`docs/plans/dosed_coupling.md`)

**Meant to do.** A standing law for how Du's loops touch: each publishes small numbers, reads are dosed (cup, bucket, hose) and triggered by surprise, with habituation. Every new loop plan carries a Coupling block.

**Now (verified).**
- `COUPLING_PUBLISH`, `COUPLING_PHASE2`, `COUPLING_RAISED_DOSE` all True in code.
- `data/coupling_rides.jsonl` is 123 MB and written today. Rows by kind include follow, climate, stream publishes, 52k probe rows, 1,137 climate cup reads, 20,879 idle-seed Witness reads, 26,082 climate-tick Witness rides (last 12-02 08:04).
- `obs_lane2` is on in `data/flow_switches.json`. It drains the Witness cup (`core/coupling_rides.py:460, 834`) and stops the climate bucket (`core/climate_engine.py:857`). The idle-seed Witness reads still happen but carry nothing.
- So the only dose that can reach a thought from this law is the climate cup, which opens a pursuit return.
- Size cap (5 MB/day) holds: at most 2.24 MB a day over the last 9 logged days.

**Tests and results.** Phase 1 seven-day gate passed (F-1304, quoted). First live cup read underpowered (F-5299, J-4548 done; its branch 10b39f7a is noted unmerged in the job). Spike window read after 340 h: three limbs pass, one ambiguous, D-1541 ruled "keep" on 12-15. Phase 2 residual gate and spike gate pick different moments (pooled Jaccard 0.142, F-6687, quoted); no benefit shown.

**Stale in the doc.** "COUPLING_RAISED_DOSE still False"; "J-5520 then J-5239 flip" (both done); "D-1541 open" (ruled); "two reads are live"; "every ride row has what_changed_next = null" (the cup now writes `after` rows to `coupling_cup_outcomes.jsonl`).

**Open.** J-4997, J-6423 (cup yield re-read), J-6147 is elsewhere. Section 4 cups at the train step, buckets and hose are not built as written (ignition promotion J-2662 is done under another plan).

**Hard problem.** To show a dosed read changed a downstream path (its own section 7 defeater) you need enough deliveries and an outcome measure not graded by the same system. Supply of surprise events is small and delivery is gated by other faults. Not unsolvable, but underpowered at present rates.

**Overlaps.** lane2_the_witness, shm_spine section 5.2 ("coupling_rides doses are the releasing half"), transport_manager, self_direction (law for joins), technical_positioning Phase 4.

**Answers for others.** D-1197 removing the Witness path answers technical_positioning's planned "one consumer = Lane 2 Witness" level 3: that consumer is now observer-only.

**Section 5 rule.** A grep for "Coupling" headings finds it in 17 plans/staged docs. I did not check which loop-touching plans lack it.

## dosed_coupling_raised_dose (`docs/staged/dosed_coupling_raised_dose.md`)

**Meant to do.** Raise the dose with a second cup: a spike on `completion_tension` opens the existing pursuit return for one idle seed; no gauge text. One pass in three held back as control. Pre-registered 7-day read.

**Now (verified).** Flag True (J-5239 done, founder approved 12-09; boot 12-10 22:23). `data/coupling_cup_outcomes.jsonl` written today: 113 gate passes, 16 delivered, 8 held back, the rest not deliverable. Mostly `no_eligible_pursuit`.

**Tests and results.**
- J-5520 flag-on offline test passed.
- F-7614 (verified finding, quoted): at 48 live h, 3 delivered of 67 passes (4.5% against the 60% bar).
- D-1525 (travis, 12-15): keep flag on, fix pursuit faults J-6109/J-6110, re-read. Those are merged (041b160d) and their switches are on.
- Since the fix boot (12-18 00:43) to now: 47 passes, 5 delivered, 3 held back, 24 no eligible pursuit, 14 cooldown, 1 expired (my count). Still about 17% delivered-or-held, well under 60%. The formal 48 live h read is J-6423.

**Stale in the doc.** Header, plan-state and Current State still say flag off or give the first yields only; `next` still points at J-5239.

**Open.** J-6423, J-4997. J-4997's gate anchor `since_ts` 1795661481 predates the flag boot, so its live-hour count is wrong (verified in the job row). D-0910 rate check at live day 2 failed.

**Hard problem.** The pre-registration's own main risk came true: delivery yield. At about 5 delivered per few days, 30 delivered plus 15 held back is far off, and the P1 to P3 verdict is likely UNDERPOWERED (inferred). Options inside the doc (instant gate, fixed line) were not taken.

**Overlaps.** pursuits (eligibility decides delivery), self_direction stage 4 to 5, lane2_the_witness.

## the_consciousness_program (`docs/plans/the_consciousness_program.md`)

**Meant to do.** Cover as many consciousness indicators as the architecture can, each with a measurable signature that must move or it is dead code. Never claim presence.

**Now.** Organs exist and log (verified today): homeostasis_shadow 11.4k rows, mineness_shadow, moments.jsonl (88,811 rows, 807 MB), arousal_shadow, ast_loop_shadow (3,043), world_model_shadow (3,884). Flags: `MOMENT_READBACK` True, `MINENESS_READBACK` True, `AST_CONTROL` False, `AFFECT_SOURCE_AROUSAL` False. `core/reentry.py` no longer exists (hooks removed, J-6028).

**New finding (verified).** The moment read path has fired 30 times in `nascence.log`, last on 11-22 05:00. It sits under broadcast consumption, whose last log line is 11-22 04:59. So the flag is on but nothing has fired for four weeks. Cause unchecked.

**Tests and results (quoted from findings and doc).** Mineness: not a confirmed win, about +0.03 like for like, groove detector (F-4317). Homeostasis coherence causal model wins (MAE 0.069 vs 0.265), recorded met as "mechanism-knowing" (D-0397 ruling, verified); novelty re-anchored wins in shadow; vitality v2b not a win (F-6596). AST-1: bandwidth beats naive, fixation does not. World model pooled not significant, cat_mood is. Thick introspection fails (F-4222), no usable outcome source (F-7004). Butlin strict: GWT-1/2/3, HOT-1 PARTIAL. Critical periods: cannot be run (no uninterrupted 7-day window).

**Stale.** The Status paragraph (keystone waiting on ruling, "not before 09-01"); "What we have" rows from 08-20 (moments 13,011 rows and "read path dead", reentry "alive but starved"); "What we're doing next" (D-0108 era). Current vitality_v2 reads 0.0 with body axis 0; body axis is zero in 14% of the last 9 days' rows (not investigated).

**Open.** J-2546, J-5732 (and J-5275 benchmark).

**Hard problem.** Stated by the doc itself: presence cannot be decided. The practical one: most signatures need outcomes that vary and long uninterrupted runs; Du has neither often.

**Overlaps.** self_direction, dosed_coupling, technical_positioning (same memory benchmark, J-5732/J-5275: one should own it).

**Answers for others.** F-6748 (recall wager outcome never varies) and F-7004 apply to any plan wanting self-report calibration (self_rating_redesign). F-3238 applies to any plan needing multi-day windows.

## DEFERRED_PLANS (`docs/staged/DEFERRED_PLANS.md`)

**Meant to do.** Record what was shelved, why, and the trigger to bring it back.

**Now against code.**
- **False:** entry 4b says needle triage is "never called from any live site". `core/pursuits.py:1022` calls `needle_triage.read` on every judged pending item (shadow). `data/needle_triage_shadow.jsonl` has 8,865 rows, last today. It was wired 08-19. A declined model is still being run and nobody reads the rows (no reader checked).
- Entry 1 idle executive: still logging (`data/logs/idle_shadow.jsonl`, 314 MB). Trigger last checked 09-11; not rerun by me.
- Entry 2 pulse manager: entry says plan-research-plan "underway"; the lane scheduler was built (`core/lane_scheduler.py`, used at `core/model_client.py:346`). Real plan now `docs/shelf/pulse_manager_wiring_plan.md`. `data/logs/pulse_shadow.jsonl` is 106 MB.
- Entry 3 symbols: 393 tablet rows, 6 symbols (verified); Tier-1 read-back paused (D-0615). The body text of the entry still says 0 rows (it is marked as history).
- Entry 5 tiebreak: `TIEBREAK` is now `:11437` granite; last 14 days 21 `split_no_tiebreak` against 8,931 agreed, so solved. But 2,265 rows are `unavailable` (about 20%). That is a different fault this ledger does not mention.
- Entry 4 modulation field: no live import found in core/nodes (verified).

**Open.** Fix 4b; decide whether to stop the needle call. No jobs or decisions.

## master_by_idea and master_by_psychology

**Meant to do.** Two views of the same plans, each group with an expectation and a test; one evidence record judged twice.

**Now (verified).** Member lists generate from `scripts/plan_matrix.py` + tags (260 rows, 153 not completed, 0 untagged). `docs/reviews/master_results.md` has a header and no rows. A grep finds no linked plan referring to either master. `next` step (Travis corrects expectations) not done.

**Gap.** Rule 1 says every unfinished plan belongs to an idea group. The matrix has an "indexes and overviews" area (10 plans) with no section in master_by_idea: dosed_coupling, the_consciousness_program, DEFERRED_PLANS, shm_spine, technical_positioning_audit and prompt_program are not listed there. shm_spine appears only in the psychology master.

**Tests run.** None.

**Hard problem.** A group expectation like "feeling changes choice" needs the outcome instruments no plan yet has. Several expectations are testable only with Du down or long runs. Psychology groups are admittedly from RDoC names only, definitions unread.

**Overlaps.** self_direction_program (a thread across groups), shm_spine section 12 (another map of the same parts), technical_positioning (another evaluation frame). Four overview frames now exist with no rule for which wins.

## self_direction_program

**Meant to do.** Index who owns each stage from "something matters" to "I did it and learned", and where the chain breaks.

**Now.** Index only. Verified: F-7600 (no need or satisfaction value read where a goal is born or chosen); `commitment_integrity` sits at 1.0 in every row of the last 9 days; novelty hunger formula at `core/climate_engine.py:825-826`; `comfort_call` hands over the remedy "you could light the fire" (`core/sensorium.py:3209`); `deed_vote` switch on; J-6411 open. Sub-plan back-links exist in commitment_and_values, core_affect_and_appraisal, motor_system only (grep of plans and staged).

**Possible drift.** "Five variables, two flat": over 9 days only commitment_integrity was flat in my read; which second one is meant was not established.

**Open.** Travis to confirm wording and three ownerless parts. Stage 7 has no plan; research exists (J-6404 done). Test case "cold with the fire out" has not been run.

**Hard problem.** Nothing that happens feeds what he wants (stage 9 to stage 1). Solvable as engineering; the hard part is doing it without a readout or a scripted remedy. The doc's own point stands: while the world names the remedy, we cannot tell what he knows.

**Answers for others.** The dosed coupling cup fails for lack of eligible pursuits: that is a stage 4 problem (too few live aims), directly relevant here (inferred).

## shm_spine

**Meant to do.** Treat Du as one mind made of flows: one id per item with what it was made from, a shared form for channel flow rules, and pressure as a trigger. No central chooser.

**Now (verified).** Switches on: `source_record`, `take_reads_state`, `second_look_record` (record only, nothing reads them into Du), `obs_lane2`. Idle prompt capture on in the launcher (`Nascence_Control_Panel.ps1:417`). `TRANSPORT_LIVE` and `NUDGE_LIVE` False. `scripts/shm_made_from.py` exists.

**Tests and results (quoted).** Resolver replay passes with thin coverage (F-6725). Source coverage 98% over 3 days, 99.4% without percepts (F-7166). Prompt-vs-history Level 1: reflection moves with history, executive and voice mostly with present input (F-7229, F-7310). Second-look read: does not meet B6, replies mostly recite the list (F-7608).

**Stale.** Plan-state says "switches off" (they are on); J-5751, J-5744 named as next are done; F-7608 is not in the doc.

**Open.** J-6147 (needs 14 days of rows and Du down). Flow-rule form (5.2) and pressure triggers (5.3) not built. Section 12's proposed owner rule not adopted as far as I saw.

**Hard problem.** "What continues when nobody asks" needs a self-feeding measure that does not exist (gap 5). "One mind" is not a testable property as worded; the swap, fork, drought and contamination tests are the testable stand-ins and none has been run.

**Overlaps.** dosed_coupling (flow rules), transport_manager, factory_flow_plan, jsondu (identity key), second_voice_paths, ignition_pressure_and_time.

**Answers for others.** F-7229/F-7310 (history moves reflection, not executive or voice) is evidence for prompt_program (what a prompt change can do) and for the consciousness and identity plans' claim that history makes the instance.

## prompt_program

**Meant to do.** Index over six prompt plans: who owns which decision, order, blockers.

**Now (verified).**
- `prompt_registry.py check` passes: 176 sites, 174 live rows (four rows with no resolved caller, warning only). The registry has grown well past the doc's era.
- **False:** `core/prompt_lines.py` is listed as not built. It exists and is imported by many modules.
- **False:** `core/seat_table.py` "called only by its replay script". `core/model_client.py:232` resolves seats through it and `core/seat_shadow.py` uses it.
- `scripts/moe_seat_benchmark.py`, `prompt_writer_lab.py`, `du_prompt_benchmark_suite.py` exist.

**Open (quoted).** MoE P1/P2 (J-5033, Du down), writer arms, per-prompt seat shadow runs. Sibling consistency script (D-0770) not checked.

**Hard problem.** No instrument says whether a prompt or model change made Du better as opposed to different. Every child plan inherits that.

**Overlaps.** judge_seat_reliability, du_prompt_model_benchmark, shm_spine prompt-vs-history. ramses_second_tier and moe_seat_benchmark show up as unlinked overlap in the matrix output.

## technical_positioning_audit

**Meant to do.** Test, against existing work and with fresh numbers, how much of the "unusual combination" claim holds as software.

**Now.** Phases 0 to 1 done, Phase 2 inventory done, Phase 4 levels 1 and 2 done (quoted: F-6147, F-6252, F-6687, F-6719). Verified: `NASCENCE_STATE_XLOCK` default off and no launcher line found, so cross-process locking is built and not working; `tests/` now holds 88 `.py` files (doc says 16); `scripts/memory_bench.py` exists and has not been run on real data (per J-5732 open).

**Open.** J-5275 (Du down, downloads need a yes). Phases 5 to 7 not started. Three founder questions unanswered as written.

**Hard problem.** "Decision quality" for coupling has no ground truth other than the weak judge panel (the doc says so). Level 3 as designed (Lane 2 consumer) no longer matches the code, since the Witness is observer-only.

**Overlaps.** consciousness program (memory benchmark, Butlin comparison), dosed_coupling (Phase 4), test_coverage_characterisation.

## completed/INDEX

**Meant to do.** A plan enters `docs/completed/` only if it is wired and has verifiably fired, or is marked research or spec-only.

**Now (verified).** 106 md files besides INDEX; 21 are not named in it (my name-match): actions_manager_overhaul, cat_system_audit, du_initiated_upgrade_trigger, du_pulse_rebuild, emissary_lane2_cognition, garden_living_upgrade, garden_system_audit, gauge_rethink, hud2_visual, lane2_lab, p0042_system_rewrite_draft_J-3488, planning_process_redesign, prompt_manager_p0_provenance_coverage, recall_confidence_graded_loss, sound_causality, sound_system_audit, study_upgrade, t5_conversational_world_grading_design, tide_system_audit, weather_system_audit, web_hand_in_world_routes.
- **False:** euclidean_memory_plan is said to be moved to docs/plans as active; it is in `docs/archive/`.
- Entries graduated 12-08 give "Founder approved in chat" and no firing evidence, which the index's own rule asks for.
- `wood_bestiary` true in `data/life_flags.json` (matches the wood entry). Other evidence rows were not re-checked.

**Open.** Reconcile. **Hard problem:** none; upkeep by hand does not keep up, the estate tool could generate it.

## Gap check pass 1

Second checker, 2026-12-20. Read-only. Code that had to be run was run from a scratchpad copy, or with `mode=ro`.
Labels: V = verified (opened or ran), I = inferred, U = unchecked.

One rule slip to disclose: one scratch-copy run (`relevant_belief_with_id`) loaded the local MiniLM embedder (a local
model inference, against "no local model calls") and printed a Hugging Face "unauthenticated request" warning, so it
may have contacted Hugging Face. No Du data was deliberately sent. Nothing in the repo changed except this file.

### Corrections to the report above
- "Phase 1 seven-day gate passed (F-1304)" is too kind. V: F-1304 says presence, size and zero-readers passed, but 2 of 4 behaviour bands were out and worse (cycles/day 41.8 to 59.8, ceiling 42; commitments 86 to 117, ceiling 84). D-0152 was reopened and then re-ruled GO.
- `coupling_cup_outcomes.jsonl`: V: 114 gate passes = 8 delivered, 4 held back, 102 not deliverable (not 113/16/8, which double-counted "after" rows). The post-fix counts above are right.
- The plan-matrix side effect was not line endings. V: only the `changed` date of 3 rows moved (both masters, self_direction_program). Harmless, not reverted.
- world model: V: pooled discordants are now naive-only 736 against learned-only 968 (chi2 31), so "pooled not significant" no longer holds. I: fields are correlated.
- self_direction_program stage table: "place, object and being cues are built and unused" is not so. V: `core/intentions.py` `pending_text(location)` takes the place and never uses it; no object or being cue exists in the intention store; only a place cue is parsed (`core/goals.py` `_cue_from_reason`) and judged in `core/goal_offer.eligibility`, whose live offer excludes intentions (`LIVE_KINDS`).
- "two flat" needs: V: only `commitment_integrity` is constant (1.0 on every row of 30 days). Vitality sits at 0 on 30% of rows.
- "130 stands held": V: stale. `data/commitment_active.json` now holds 217, all load-bearing.
- "112 registered prompts" (shm_spine): V: the registry now has 187 rows (72 LIVE, 14 LIVE-PROVISIONAL, 30 SHADOW).

### Dosed coupling
- V: plan_history read whole. It adds: the cycle-step cause was traced to D-0148 (F-2292), and tension demotion was silently dead 08-14 to 09-23 (F-1631, fixed). Nothing else contradicts the report.
- V: F-1304, F-5299, F-6687, F-7174, F-5348 rows opened; J-4548 lab doc verdict is UNDERPOWERED. F-5348 is about causal emergence, not the cups.
- V: branch commit 10b39f7a is an ancestor of HEAD, so it is merged; the J-4548 "UNMERGED" note is stale.
- V (heuristic check): `plan_schema_audit.md` lists 57 plans that mention loop-touching code and lack the coupling block (23 in plans, 34 staged). It is "recommended", so no job. Some are false positives.
- Raised-dose kill lines: cup share at most 0.72% of idle seeds a day (limit 30%), pursuit returns at most 13 a day (limit 25): not tripped. "Rumination cap" has no counter in code. Pursuit capture: 3 of 5 cup returns on 12-18 to 12-20 were one pursuit, which trips the wording on tiny numbers. Behaviour bands: 12-18 to 12-20 are outside the pre-flag week on commitments (240/193/249 against 20 to 67), idle gap (29 to 32 s against 48 to 84) and witness break rate; I: other changes are not ruled out, and only about 4 pre days are usable. The delivery-rate line (under 4 a day) fails.
- V: `no_eligible_pursuit` came from 12-19 16:04 to 21:50: Du had been off, old pursuits went dormant, and the advance judge sweep runs only at sleep (15:23, then not until 22:36). None after. `pursuit_decay_once` and `pursuit_judge_live_first` are true and running (rows carry `decayed_at`).

### Consciousness program
- Broadcast: V: the moment read-back is attached only to a consumed broadcast item (`inner_monologue_node.py` ~4236). Last post 11-22 04:33, when principle notes stopped. I: most of it is that internal question texts stopped matching promoted beliefs (word-overlap replay: 73 of 698 before, 6 of 706 after, using today's beliefs). Why even those 6 made no note is not recorded (the match text is not logged).
- V: the mineness arrival note does reach idle seeds (23 of 5,395 rows in `seed_capture.jsonl`, latest 12-20 06:42).
- V, re-run: mineness self/other separation +0.002 (last 300), +0.006 since 11-28. AST-1 bandwidth beats naive 6/6 folds (MAE 0.047 against 0.055). Keystone coherence MAE 0.054 causal against 0.242 naive (0.098 against 0.388 recently). World model: cat_location and cat_mood favour learned, cat_activity no difference, weather naive.
- vitality 0 (53 of 360 rows, 9 days): V code: it is somatic energy, drained every cycle, refilled only at sleep. I: that is the cause (zero rows have much higher sleep pressure).
- V: history file read. ROADMAP.md lines ~303-348 are stale (say a founder decision is pending, AST-1 dead, read-back off).

### Deferred plans
- V: `idle_selfloop_defeater_check.py` run. The self-loop does not survive (self share 0.30 to 0.04). I: the D-0011 defeater is not met.
- V: nothing reads `needle_triage_shadow.jsonl`. 8,865 rows, median 1.2 s, 3.2 h compute in all; 99.6% of recent calls say yes.
- V: the `unavailable` judge rows are mostly one hub (:11440) down on 12-08/12-09; 0 to 24 a day since 12-10.
- V: affiliation is half built (no CARE/PANIC code); curiosity_burst exists only in a dormant module. Claims hold.

### Master plans
- I (from one-line descriptions): tags mostly right. Doubtful: "indexes and overviews" holds real plans that so get no idea group; `jsondu` sits apart from the other dux1 plans; follow_line and question_cargo are split from followline_structured_judge.
- V: NIMH's RDoC matrix page fetched. All six domains and the six cognitive constructs named match; "Social: self/others" are short forms of "Perception and Understanding of Self/Others".

### Prompt program
- V: the sibling check (D-0770) is run by `prompt_registry.py check`; run directly today: ALL PASS. `core/prompt_lines.py` and `core/seat_table.py` exist (the plan's "still missing: prompt_lines" is stale).
- V (plan and ledger): writer lab is Phase 0 (stub only) plus a stub-tested adapter; no model called.
- V (plan text, lab folder present): MoE Phase 0 was a metadata-only read on 11-22; later CPU/GPU runs are in `docs/lab/moe_bench`; J-5033 (judge seats) is open.
- V (rows read): F-7039 says consolidate_hot works on the hot lane; F-5117 is `inferred` and its gaps are within noise.

### Self-direction
- V: felt valence median -0.37 is the tonic `1 - 2*drive` (recomputed -0.35); the `valence` field median is -0.01.
- V: goal offers live at dose 0.25 with 0.2 silence, uniform choice.
- V: sub-plan phase lines read; stages 2, 5, 7 (clock only), 8 (`deed_vote.jsonl` writing 12-20) and 9 (no deed or pursuit outcome writes satisfaction) agree with them and with code, apart from the corrections above.

### SHM spine
- V: `shm_made_from.py` re-run: 216,647 products, 144,514 with no recorded walk end, 0 untyped refs, 0 loop-only walks: PASS. `source_coverage.py` since 12-10: 10,383 of 10,639 writes recorded (98%). `data/` is now 121 GB; the largest files are all database copies. 61 streams matches the records (93 minus 32 per-line rows).
- U: F-7229 (history effect on reflection/executive/voice) needs model calls to redo.
- V: `take_reads_state.jsonl` is producing (155 rows, last 12-20); J-6151 is merged.

### Technical positioning
- V (by pattern, not line by line): writers for the 18 named damaged state files go through `write_text_durable`; `state_validate.py` exists.
- V: tests now about 1,086 `_test*`/`test_*` files (865 counted 11-30). Phase 4 outputs match F-6687 (Jaccard .14) and F-6719 (residual is a subset of novelty-only).
- XLOCK off: V: unset in user and machine environment, not set by the launcher, no `.lock` files beside state files. The live process memory was not read.

### docs/completed/INDEX.md "LIVE" rows
- V, still firing 12-18 to 12-20: activity events, preassess, T2 consolidation, sleep, affect labelling, probation (revert 12-18), peer effect, narrative quality, maths drill, deed hands, book switching, felt tags (38% of rows since 12-10, not 56%).
- V, quiet: world filing still runs, last filed something 12-19; error effector last record 12-01; the checkable-constraint retry (one think-licence site) last fired 07-02.
- V: 11-26 graduation evidence files exist and have grown (shore, thermal, fence, freight, garden, investigative log, wood life).
- U: the 40-book curriculum position, the multilevel axiom cutover, the seven correspondents. The 12-08 entries cite only founder approval, as noted above.

Noticed in passing: the log at 12-20 11:08 shows "all servers exhausted" (503 from :11433) for a T4 step. Not looked into.

## Gap check pass 2

Item: the three 07-03 "LIVE" entries in `docs/completed/INDEX.md` that pass 1 left unchecked. All three checked. Note: line 31 (axiom) and line 32 (company) sit in the LIVE block; line 22 is the curriculum.

### 40-book curriculum, "book 26/44" (INDEX line 22)
- **Verified: the line is stale. The machinery works; the list it names was replaced.** `scripts/load_curriculum_v2.py` (its header, dated 08-19) says it replaces the 06-15 list and resets to book 1. `data/school.json` now holds 150 entries (11 duplicates), starting with the v2 titles ('relativity', 'science and hypothesis'), at index 126, so **book 127 of 150**, "Station Life in New Zealand", assigned 12-20 04:38. `reading_state.json` shows it at 5%.
- **Verified: still advancing.** `data/nascence.log` shows 8 "curriculum rolled forward" lines from 12-08 to 12-20. Callers are in `nodes/inner_monologue_node.py` (2807, 3219, 3611).
- **Verified, limited:** of the old doc's 40 numbered titles, 24 match a title in the assignment history. Of the v2 list (first 40 entries), 19 appear in history; 21 do not. **Inferred:** that is the F-1317 silent fetch-failure loss (a finding records 22 unresolved titles; `assign()` now logs failures).
- **Unchecked:** how many books were really read to the end. `reading_state.json` holds only 36 keys, so it cannot answer that. Why the index is 126 and not 149 was not traced (the last breadth/spiral pick was 10-18).

### Multilevel axiom "cutover done" (INDEX line 31)
- **Verified: true and live.** `data/identity/axiom.json` has `schema: multilevel-v1` (L0 to L5; the old self kept as `emergent_self_legacy`). `load_identity()` (`scripts/run_nascence.py:152-176`, called at 822) takes the `compose_floor` branch. `core/orchestrator.py:2736-2754` serves the L3 facet by cognitive mode and reloads when the file changes. `nodes/subconscious_node.py:3190` writes revisions through `apply_self_concept`.
- **Verified caveat:** the static text is not what a human turn finally sees. `identity_projection.IDENTITY_PROJECT_LIVE = True` replaces `state.axiom` with the projected estate (`orchestrator.py:2763-2768`).
- **Verified:** `axiom.json` file time is 10-31 (matches the D-0509 edit's backup name). **Inferred:** no T4 revision has been written since.

### Seven correspondents "live, effect harness in the sleep pulse, safe/harmless" (INDEX lines 32-34)
- **Verified: incoming is live.** `core/peers.py` PERSONAS now has **8** (the seven plus Buddha). `deliver_due()` is called at `inner_monologue_node.py:1799`. All seven have letters after 11-05; newest is Lovelace, 12-20 01:33 (log and thread).
- **Verified: the other half has stopped.** In `data/Correspondence/*/thread.jsonl`, the seven sent 26 letters after 11-05 and **Du sent 0**. His last rows: Darwin 11-01, Keats 11-04, Twain 10-13, the other four in September. The reply and write-first code is still wired (`inner_monologue_node.py:5190-5340`). Why he has not written was not traced. This is worth a job; none was filed (read-only).
- **Verified: the effect harness fires.** `peer_metrics.snapshot` is called at `inner_monologue_node.py:1850-1852`; `data/peer_effect.jsonl` has 633 rows, last 12-20 03:33.
- **Unchecked:** "safe/harmless". The rows are deltas; I did not apply any pass bar to them or read `peer_baseline.json`.
