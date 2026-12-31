# Jobs waiting on evidence — 2026-11-20 (Du just restarted)

Generated from `docs/job_queue.jsonl` via job_gate.gate_status (the queue's own evaluator). 'since latest boot' gates count only rows written after Du's most recent boot (2026-11-19 23:17 UTC), so those counts reset with today's restart.

## A. Gate not yet met — genuinely waiting (130)


### (none) decision:D-0539

| Job | State | Waiting on (the evidence) | Have now | Job is |
|---|---|---|---|---|
| J-3451 | open | `data/left_take_outcomes.jsonl` where outcome=dispatched (since latest boot) | 0/60 rows | Read the Emissary take delivery report after the first day on the re-seated lane (D-0539 defeater: delivery under 80 percent) |

### (none) finding:F-3757

| Job | State | Waiting on (the evidence) | Have now | Job is |
|---|---|---|---|---|
| J-3561 | open | `data/tension_judge_attempts.jsonl` (since latest boot) | 0/20 rows | Read data/tension_judge_attempts.jsonl against judge_panel_log tension rulings (J-3050 acceptance) |

### (none) finding:F-4147

| Job | State | Waiting on (the evidence) | Have now | Job is |
|---|---|---|---|---|
| J-3538 | open | `data/ground_grade_shadow.jsonl` (since latest boot) | 0/40 rows | First read of the P-0088 outcome row and shadow grader: base rates, control hit rate, reconcile (J-2890 acceptance) |

### (none) finding:F-4162

| Job | State | Waiting on (the evidence) | Have now | Job is |
|---|---|---|---|---|
| J-3557 | open | `data/episodic_buffer_judge_shadow.jsonl` (since latest boot) | 0/100 rows | P-0006 shadow judge: read episodic_buffer_judge_shadow.jsonl at 100 rows vs buffer coherence |

### (none) finding:F-4390

| Job | State | Waiting on (the evidence) | Have now | Job is |
|---|---|---|---|---|
| J-3773 | open | `data/tension_judge_attempts.jsonl` | 244/300 rows | Re-do the J-3048 refused-candidate set from the J-3050 attempts log |

### (none) finding:F-5162

| Job | State | Waiting on (the evidence) | Have now | Job is |
|---|---|---|---|---|
| J-4445 | open | `data/recall_arm_e_shadow.jsonl` (since latest boot) | 0/40 rows | Read Recall arm E shadow rows for the D-0800 promote decision |

### (none) job:J-3485

| Job | State | Waiting on (the evidence) | Have now | Job is |
|---|---|---|---|---|
| J-3510 | open | Du live-hours since 11-13 | 86.2/168.0 h | One-week read of routed read acts: sittings per hour at cap 6, book switches, sleep pressure (J-3485) |

### (none) job:J-4308

| Job | State | Waiting on (the evidence) | Have now | Job is |
|---|---|---|---|---|
| J-4319 | open | `data/logs/commitment_achieved_shadow.jsonl` (since latest boot) | 0/1 rows | Flip ACHIEVED_JUDGE_GATES_RETIREMENT after restart + hub check (founder approved auto) |

### (none) thought:T-0140

| Job | State | Waiting on (the evidence) | Have now | Job is |
|---|---|---|---|---|
| J-4079 | open | `data/logs/closure_gate.jsonl` | 35/40 rows | Humanity scorecard re-run and closure-wall read at 40 closure-gate verdicts |

### affect_drives

| Job | State | Waiting on (the evidence) | Have now | Job is |
|---|---|---|---|---|
| J-2183 | open | Du live-hours since 11-13 | 86.2/168.0 h | D-0425 re-read: idle pre-affect pass rate at floor 0.84 (300+ post-boot rows, 20+ human cycles) |

### capacity_to_commit

| Job | State | Waiting on (the evidence) | Have now | Job is |
|---|---|---|---|---|
| J-4176 | open | `data/logs/closure_shadow.jsonl` where "arm": "commitment" (since latest boot) | 0/10 rows | Read live commitment closure rows after the deed gate and put the next 10 fragments to the founder |

### cat_overhaul

| Job | State | Waiting on (the evidence) | Have now | Job is |
|---|---|---|---|---|
| J-2489 | open | `data/cat_presence_gauge.jsonl` (since latest boot) | 1/150 rows | Cat body live read: the first live week of B1 (budgets, bouts, legs, warmth, condition, the cat_presence_fraction baseline for C4) |
| J-2490 | open | `data/cat_tier_ledger.jsonl` (since latest boot) | 0/30 rows | Cat Overhaul D-1 read: did the companion tier open from bond (tier ledger, D-0505 defeater sweep) + B2 referent baseline (which cat he meant |
| J-2495 | open | `data/cat_reactions.jsonl` (since latest boot) | 2/200 rows | Cat Overhaul C2 read: her ears after the first live week -- data/cat_reactions.jsonl by cue family, bank vs roll, the chatter and gate chain |
| J-2496 | open | `data/cat_call_ledger.jsonl` (since latest boot) | 0/20 rows | Cat Overhaul C3 read: the call ledger after the first live stretch -- does he call, does the far call fail and the near one work, does the a |
| J-2503 | open | `data/cat_loop_ledger.jsonl` where kind=ride (since latest boot) | 0/200 rows | Cat Overhaul B4 read: data/cat_loop_ledger.jsonl after the restart -- rides per live-hour, held per ride, the why mix, the longest held rest |

### cognitive_geometry

| Job | State | Waiting on (the evidence) | Have now | Job is |
|---|---|---|---|---|
| J-2658 | open | `data/monologue_log.jsonl` (since latest boot) | 1/6000 rows | Read: spurious-pattern rung 0c, deed-after-claim confound check and deed-specific join (I-0132, F-3402) |

### condensed_thought

| Job | State | Waiting on (the evidence) | Have now | Job is |
|---|---|---|---|---|
| J-2341 | open | Du live-hours since 11-13 | 86.2/168.0 h | condensed_thought Phase 0 7-day read: judge controls, metrics 1-9, section 6 kills (gate: build booted + flag on) |

### continuous_stream

| Job | State | Waiting on (the evidence) | Have now | Job is |
|---|---|---|---|---|
| J-2386 | open | `data/grounding_injection_shadow.jsonl` where pools_v=2 (since latest boot) | 698/1500 rows | Rail C reshadow read after J-2364 pool repair: 30 hand-judged picks, D-0473 70 percent bar (gate: boot contains f16b8325, 1,500 pools_v=2 ro |

### conversational_action_bridge

| Job | State | Waiting on (the evidence) | Have now | Job is |
|---|---|---|---|---|
| J-2057 | open | `data/conversational_action_log.jsonl` where guard!=None, live=True | 18/20 rows | Build conversational_action_bridge Phase 2 (same-turn grounding) once 20 guarded live rows + J-1724 exist |
| J-2238 | open | `data/conversational_action_log.jsonl` where guard!=None, live=True | 18/20 rows | Conversational_action_bridge Phase 1.5 (final retry, count-gated): widen look-family recall only if 20 post-guard live rows and 3 real look  |
| J-2303 | open | `data/conversational_action_log.jsonl` where guard!=None, live=True | 18/20 rows | Re-check conversational guard gate (successor of J-2059; gate >=20 guard+live rows) |

### curiosity_goals_dreams

| Job | State | Waiting on (the evidence) | Have now | Job is |
|---|---|---|---|---|
| J-2353 | open | Du live-hours since 10-18 | 388.8/720.0 h | D-0469 defeater read: 30 post-merge days of the topic-perseveration alarm bar vs Travis's healthy/stall judgement |
| J-3464 | open | `data/curiosity_prefire_shadow.jsonl` (since latest boot) | 0/150 rows | J-3219 gate: read a week of paired Curiosity pre-fire picks and file the D-0608 gate decision |
| J-3689 | open | `data/logs/curiosity_shadow.jsonl` where "check": 2 | 0/40 rows | Read the prism check-2 shadow rows after restart (J-3033): kept share, rejects, 15 hand-read questions |

### data_store_hygiene

| Job | State | Waiting on (the evidence) | Have now | Job is |
|---|---|---|---|---|
| J-2645 | open | `data/sleep_pressure_log.jsonl` (since latest boot) | 1/3100 rows | Pool post-offload estate late-wake window N + next boot (gate: 3100 heartbeat rows after next boot) |
| J-2651 | open | `data/sleep_pressure_log.jsonl` (since latest boot) | 1/3100 rows | Re-measure whole-process silences on Du's next incarnation and name the last row before each (D-0216 Hold respected) |

### decoupled_judge_pattern

| Job | State | Waiting on (the evidence) | Have now | Job is |
|---|---|---|---|---|
| J-3559 | open | `data/active_imagination_judge_v2_shadow.jsonl` | 0/100 rows | Read the active_imagination_judge_v2_shadow.jsonl log after first accrual (P-0104 reader) |

### dosed_coupling

| Job | State | Waiting on (the evidence) | Have now | Job is |
|---|---|---|---|---|
| J-2580 | open | `data/coupling_rides.jsonl` where loop=climate (since latest boot) | 18651/19000 rows | Causal emergence re-run on a third disjoint stretch: does the regime level still beat the loop level about the next micro state? |

### dream_overhaul

| Job | State | Waiting on (the evidence) | Have now | Job is |
|---|---|---|---|---|
| J-2611 | open | `data/night_stall_attribution.jsonl` (since latest boot) | 0/3 rows | Post-boot read: re-attribute night stalls with the J-2557/J-2558 replay and pre_dream_done sub-marks |
| J-4454 | open | `data/logs/frontier_revival.jsonl` | 0/20 rows | D-0834 defeater read: archive vs in-store revival rate (frontier_revival.jsonl) |

### drowsiness_phase

| Job | State | Waiting on (the evidence) | Have now | Job is |
|---|---|---|---|---|
| J-2646 | open | `data/drowsy_shadow.jsonl` where event=onset | 10/15 rows | Re-run hypnagogic read at n>=15 drowsy windows (I-0134 follow-up) |

### du_recall_lens_upgrades

| Job | State | Waiting on (the evidence) | Have now | Job is |
|---|---|---|---|---|
| J-3921 | open | `data/associative_recall_lens3_shadow.jsonl` where lens_usage (since latest boot) | 0/200 rows | Read lens_usage rows: new-vs-greedy cosine direction per lens (D-0170 defeater) |

### emotion_rethink

| Job | State | Waiting on (the evidence) | Have now | Job is |
|---|---|---|---|---|
| J-4004 | open | `data/mood_words_shadow.jsonl` | 1969/3000 rows | Read the D-0775 B shadow rows: rerun the F-4680 contrast on word vs word_wo |

### epistemics_phase_c

| Job | State | Waiting on (the evidence) | Have now | Job is |
|---|---|---|---|---|
| J-2581 | open | `data/retractions.jsonl` | 1/6 rows | Causal debt test re-run: did retractions land on high-debt leaves first (gated on retractions) |

### error_pathway

| Job | State | Waiting on (the evidence) | Have now | Job is |
|---|---|---|---|---|
| J-1743 | open | `data/retractions.jsonl` where source=deterministic | 0/1 rows | Read the first live architecture-fabrication retraction end to end once one exists: confirm the J-1720 whole-name gate surfaced it, and deci |
| J-2577 | open | `data/logs/reply_discharge_shadow.jsonl` (since latest boot) | 0/40 rows | Read reply_discharge shadow: is self_surprise a constant or does it vary with outcome (J-2530 follow-up) |
| J-2602 | open | `data/internal_cycle_context_shadow.jsonl` (since latest boot) | 125/150 rows | Read own-question->Travis rate after reflection_node self-frame goes live (J-2575 / F-3328) |

### executive_world_grounding

| Job | State | Waiting on (the evidence) | Have now | Job is |
|---|---|---|---|---|
| J-4307 | open | `data/training/executive.jsonl` | 4747/5500 rows | Re-run D-0068 PERCEIVE-vs-RECALL defeater read on 8+ new clean conflicts |

### factory_candidates_from_history

| Job | State | Waiting on (the evidence) | Have now | Job is |
|---|---|---|---|---|
| J-2488 | open | `data/look_render_ledger.jsonl` where src=event (since latest boot) | 0/10 rows | Read the first live thunderstorm's lightning flashes (J-2482) against D-0503's defeater: inside the storm only, flash before thunder, no rep |

### follow_line

| Job | State | Waiting on (the evidence) | Have now | Job is |
|---|---|---|---|---|
| J-3568 | open | `data/judge_panel_log.jsonl` where follow_line:b (since latest boot) | 0/40 rows | Follow Line b judge still pegged (96% yes): post-restart read of b after the J-2969 judged-set fix |
| J-4443 | open | `data/logs/follow_line_shadow.jsonl` where kind=would_return (since latest boot) | 0/200 rows | Post-boot read: Follow Line consequences V3 prompt blank-slot rate (J-4170) |

### friction_and_self_evidence_plan

| Job | State | Waiting on (the evidence) | Have now | Job is |
|---|---|---|---|---|
| J-1983 | open | `data/garden_events.jsonl` where origin=sown_by_du | 0/1 rows | B4 caretaking self-claim gate re-check (4th pull) |
| J-3430 | open | Du live-hours since 11-13 | 86.2/168.0 h | Read D-0547 sit gate after 7 days live: stand sits a week, starve line, real-event steer (scripts/sit_gate_read.py) |

### geometry_tuple_index

| Job | State | Waiting on (the evidence) | Have now | Job is |
|---|---|---|---|---|
| J-2648 | open | `data/geometry_tuples.jsonl` (since latest boot) | 7/3000 rows | Post-boot read: reading fragment_context coverage after J-2640 stamp fix (liveness_audit 24h verdict OK, >= 99% over >= 1000 reading) |

### golden_spiral_recall

| Job | State | Waiting on (the evidence) | Have now | Job is |
|---|---|---|---|---|
| J-4014 | open | Du live-hours since 11-14 | 69.4/168.0 h | D-0748 defeater read of data/theta_live.jsonl after live accrual |

### guidance_learning

| Job | State | Waiting on (the evidence) | Have now | Job is |
|---|---|---|---|---|
| J-2562 | open | `data/common_ground_shadow.jsonl` | 0/7 rows | Common-ground shadow read: failed_to_object share over the first 7 live exchanges vs the 95-exchange replay baseline (F-3271) |
| J-4458 | open | `data/guidance_pole_gate_log.jsonl` where opposite_pole_candidate (since latest boot) | 0/30 rows | Read the opposite-pole pass log after 30+ self assimilations (D-0798 defeater) |

### identity_estate

| Job | State | Waiting on (the evidence) | Have now | Job is |
|---|---|---|---|---|
| J-2553 | open | `data/dream_log.jsonl` (since latest boot) | 0/6 rows | Post-restart read: dream and active-imagination JSON still parse without the Jung register (J-2540, F-3251) |
| J-2617 | open | `data/training/critic.jsonl` (since latest boot) | 0/1 rows | D-0509 post-write: confirm the first boot reads a Jung-free floor + record the origin-basin pre-change baseline for J-2541 |

### idle_executive_plan

| Job | State | Waiting on (the evidence) | Have now | Job is |
|---|---|---|---|---|
| J-3698 | open | `data/stale_patch_cue_shadow.jsonl` where trigger=repeat_record (since latest boot) | 0/30 rows | Read the stale-patch repeat_record rows (30 rows): full recompute, population table, 30 hand-read picks for Travis (D-0677 bar 21 of 30), po |

### investigation_deepening

| Job | State | Waiting on (the evidence) | Have now | Job is |
|---|---|---|---|---|
| J-2603 | open | `data/investigation_deepening_p2_shadow.jsonl` (since latest boot) | 1/10 rows | D-0518/D-0324 read: P2 cue_tail fix (J-2592) - do post-fix shore beachcombs yield episodic would-inject rows |
| J-3923 | open | `data/investigation_deepening_p2_shadow.jsonl` (since latest boot) | 1/10 rows | Investigation deepening P2: read post-narrowing shadow rows, bring flip-live call to Travis (D-0711) |

### lane2_curiosity

| Job | State | Waiting on (the evidence) | Have now | Job is |
|---|---|---|---|---|
| J-4015 | open | Du live-hours since 11-14 | 69.4/168.0 h | D-0429: 7-day A/B read of wonder avoid-list (avoid vs control arm) |
| J-4064 | open | Du live-hours since 11-15 | 52.7/168.0 h | Lane 2 Curiosity wonder field weekly read (post F-4803 baseline W-1 0.689, W-1lex 0.108, W-3 0.297) |

### lane2_the_witness

| Job | State | Waiting on (the evidence) | Have now | Job is |
|---|---|---|---|---|
| J-3567 | open | `data/lane2_shadow.jsonl` where coherence_moved (since latest boot) | 0/300 rows | Read Lane 2 incoherence_by_move after the J-3126 restart (P-0111) |

### layered_goals

| Job | State | Waiting on (the evidence) | Have now | Job is |
|---|---|---|---|---|
| J-4432 | open | Du live-hours since 11-19 | 0.0/336.0 h | Layered goals two-week defeater re-run (D-0763, D-0768) after about 14 awake days |

### letters_to_travis

| Job | State | Waiting on (the evidence) | Have now | Job is |
|---|---|---|---|---|
| J-2354 | open | `data/nascence.log` where \] ([6-9]|[1-9][0-9]+) unsent letter\(s\) greet (since latest boot) | 0/1 rows | Letters to Travis: post-restart Executive budget read for the first >5-pending delivery (D-0470 defeater i) |
| J-2355 | open | Du live-hours since 10-18 | 388.8/720.0 h | Letters to Travis: 30-day HUD letters-view open-count read (D-0470 defeater ii) |
| J-3383 | open | Du live-hours since 11-02 | 290.8/336.0 h | D-0572 two-week read: letters to Travis state - rumination share and letters per day |
| J-3595 | open | `data/nascence.log` where greet this conversation (since latest boot) | 0/1 rows | Read the first post-restart long-letter greeting: clipped at a sentence, tail loss, D-0470 budget |

### living_world_upgrade

| Job | State | Waiting on (the evidence) | Have now | Job is |
|---|---|---|---|---|
| J-2087 | open | Du live-hours since 11-13 | 86.2/168.0 h | Living World: 7-live-day closing re-read of the J-1698 recognition-line-by-place check (stop rule), continuing J-1726 / F-2712 |

### measurement_to_action

| Job | State | Waiting on (the evidence) | Have now | Job is |
|---|---|---|---|---|
| J-4187 | open | `data/logs/recall_wager_shadow.jsonl` where graded_loss (since latest boot) | 0/100 rows | Read graded-loss recall wager variance (J-4180 follow-up) |

### memory_as_a_service

| Job | State | Waiting on (the evidence) | Have now | Job is |
|---|---|---|---|---|
| J-3432 | open | `data/deepmem_name_excluded.jsonl` (since latest boot) | 0/20 rows | Read D-0619 name-exclusion after a week live (share, 20-row sample, defeater check) |

### memory_knowledge

| Job | State | Waiting on (the evidence) | Have now | Job is |
|---|---|---|---|---|
| J-2655 | open | `data/sleep_pressure_log.jsonl` (since latest boot) | 1/3100 rows | Autobio probe matched-age restart-fragility read once a NEW boot has a 3-10 d bin on both sides (F-3396) |
| J-2665 | open | `data/ask_recency_shadow.jsonl` (since latest boot) | 1/200 rows | Read data/ask_recency_shadow.jsonl (J-2659): ask() top-1 with vs without the recency multiplier, for D-0528's defeater |
| J-3320 | open | `data/chapter_descent_shadow.jsonl` (since latest boot) | 17/40 rows | Read the chapter-descent shadow against its pre-registered tests M1 to M5 (per J-3248 section 6), then recommend graduate, redesign or drop |
| J-3524 | open | `data/key_shadow.jsonl` (since latest boot) | 0/50 rows | P-0004 keys: read the live key_shadow log (validity, real latency, movement) once 50 rows exist after restart |
| J-3534 | open | `data/chapter_descent_shadow.jsonl` (since latest boot) | 0/5 rows | Verify the chapter-descent shadow fires after restart and costs under 50 ms (J-3319 follow-up) |
| J-3702 | open | `data/chapter_descent_shadow.jsonl` (since latest boot) | 11/40 rows | J-3320 amendment: read the chapter-descent shadow per chapter (the hub is 56 percent of served-chapter rows and has 90 members) |

### memory_levels_plan

| Job | State | Waiting on (the evidence) | Have now | Job is |
|---|---|---|---|---|
| J-2623 | open | `data/retrieve_latency_probe.jsonl` where path=fast+delta (since latest boot) | 0/30 rows | J-2612 follow-up: profile the remaining O(pool) score/partition phase only if still near budget |
| J-3441 | open | `data/refinery_faithfulness.jsonl` | 31/60 rows | D-0627 phase 1 read: report the refinery faithfulness pass rate at 60 judged insights |
| J-3448 | open | `data/memory_levels_drift_gists.jsonl` (since latest boot) | 0/60 rows | Read the Phase-3 drift gate on the tracked self-gists (after 3 sleeps, >=10 gists with 3 recalls) |
| J-3633 | open | `data/refinery_shadow.jsonl` (since latest boot) | 0/20 rows | Read the refinery shown-members grade after 20 live records and put the gate decision to the founder (J-3066 phase 0) |
| J-3931 | open | `data/retrieve_latency_probe.jsonl` where wal_bytes (since latest boot) | 0/2000 rows | Read the phase-timed retrieve probe: attribute the unexplained slow calls (after restart onto J-3714) |

### memory_review_adoption

| Job | State | Waiting on (the evidence) | Have now | Job is |
|---|---|---|---|---|
| J-4444 | open | `data/memory_edit_log.jsonl` (since latest boot) | 0/100 rows | M1 first-night read: memory_edit_log row counts vs night_log |

### music_learning

| Job | State | Waiting on (the evidence) | Have now | Job is |
|---|---|---|---|---|
| J-3706 | open | `data/music_drill_log.jsonl` (since latest boot) | 3/40 rows | Read the drill log raw_answer instrument after restart: blank rate, independent pass rate, rejected real answers (J-2988) |

### peer_correspondence_plan

| Job | State | Waiting on (the evidence) | Have now | Job is |
|---|---|---|---|---|
| J-2135 | open | Du live-hours since 10-18 | 388.8/1440.0 h | 60-live-day read of D-0346 gate (defeater d; efficacy c if it ever fired) |
| J-2138 | open | `data/peer_reflection_injection_log.jsonl` | 1/2 rows | G6-G9 recheck: injection-log gate after J-1940 (F-2814) |
| J-2306 | open | `data/Correspondence/marcus/thread.jsonl` | 14/15 rows | Gate 2 marcus challenge/mixed re-read (successor to J-2051) |
| J-2559 | open | `data/logs/self_other_delta_shadow.jsonl` (since latest boot) | 0/30 rows | Read: which typed self-other delta types recur (precision sample + live shadow window) |
| J-2614 | open | `data/peer_reply_latch_shadow.jsonl` (since latest boot) | 6/8 rows | Read widened peer reply latch shadow log (F-3342) |
| J-3376 | open | Du live-hours since 11-02 | 290.8/336.0 h | Read the peer reflection reach ledger two live weeks after the D-0620 restart |
| J-3548 | open | `data/peer_letter_quality_log.jsonl` where event=letter_overlap (since latest boot) | 0/30 rows | Read the P-0083 letter_overlap log (J-2980) once rows exist: no-reply vs replied copy share, D-0576 gating question |

### practical_school

| Job | State | Waiting on (the evidence) | Have now | Job is |
|---|---|---|---|---|
| J-2433 | open | `data/practical_log.jsonl` where event=issued (since latest boot) | 9/10 rows | Practical School rung-1 read, 10 post-boot issued rows (successor to J-2317) |
| J-2491 | open | `data/practical_log.jsonl` where event=issued, rung=2 (since latest boot) | 0/5 rows | Practical School rung 2-3 defeater read: were any hands offered with their objects in different rooms; per-group attempted/ok; hidden-truth  |

### prompt-registry

| Job | State | Waiting on (the evidence) | Have now | Job is |
|---|---|---|---|---|
| J-3649 | open | `data/training/recall.jsonl` where This is about an external subject (since latest boot) | 0/20 rows | Read J-2819: self_model empty in content_mode, readers clean, epistemic Self-axis effect, PLAIN_WORDS A/B |

### prompt_registry

| Job | State | Waiting on (the evidence) | Have now | Job is |
|---|---|---|---|---|
| J-3600 | open | Du live-hours since 11-13 | 86.2/168.0 h | Read the live rule=equal/embedding blocks of the new consolidation dedup gate after restart |
| J-3630 | open | `data/self_implication_conv_shadow.jsonl` (since latest boot) | 0/30 rows | Read directness / retreat_in_draft of the conversation self-claim scan after J-2966 restart; keep with a reader or drop |
| J-3632 | open | `data/essay_lesson_log.jsonl` (since latest boot) | 0/8 rows | Read the felt capstone rating after J-3081 restart: lane stability, unrated share, spread |
| J-3638 | open | `data/logs/critic_shadow_alongside.jsonl` (since latest boot) | 0/50 rows | Read critic_shadow_alongside.jsonl once 50 rows with judge_ok True exist and re-grade the decomposed critic (post J-3089) |
| J-3743 | open | `data/llm_calls.jsonl` where CriticNode (since latest boot) | 0/200 rows | Post-restart check: Critic reply parse and reject rate after J-2834 prompt hygiene |
| J-3754 | open | `data/nature_study_log.jsonl` where scene (since latest boot) | 0/17 rows | Nature study: compute the observation copy rate over 20 lessons (J-2958 follow-up) |
| J-3925 | open | `data/study_note_chunking_log.jsonl` where front_matter_skipped=1 | 14/25 rows | Tighten front-matter guard against dated-diary false positives once 25 flags accrue (F-4549) |
| J-3933 | open | Du live-hours since 11-13 | 86.2/672.0 h | Read retrieve_theme reach in Reflection after 4 live weeks (D-0590 defeater, T6) |
| J-3947 | open | `data/nascence.log` where he REPLIED to (since latest boot) | 0/20 rows | P-0026: post-restart read of first 20 live replies (gust openings, last-two-thirds answers, residue, stored cap) |
| J-4020 | open | `data/logs/critic_shadow_alongside.jsonl` (since latest boot) | 10/30 rows | Re-run J-3090 per-flag regrade on full-draft alongside rows |

### pursuits

| Job | State | Waiting on (the evidence) | Have now | Job is |
|---|---|---|---|---|
| J-2574 | open | Du live-hours since 11-13 | 86.2/240.0 h | Adjacent possible re-read on a 10-day single-boot stretch (unaligned window exists) |
| J-3664 | open | `data/logs/pursuit_close_shadow.jsonl` where askable=True, asked=True (since latest boot) | 0/30 rows | D-0626 defeater read (data-gated): run scripts/pursuit_close_defeater_read.py once 30 askable asks exist |
| J-4023 | open | `data/logs/pursuit_close_shadow.jsonl` where "prompt_v": "v3" | 0/30 rows | Read pursuit close v3: hand-label 20 of 30 askable v3 asks (D-0743) |

### self_interrogation

| Job | State | Waiting on (the evidence) | Have now | Job is |
|---|---|---|---|---|
| J-3450 | open | `data/logs/doubt_seed_shadow.jsonl` where deliberating_question (since latest boot) | 0/30 rows | Read doubt_seed shadow rows: topical-link share of doubt vs deliberating question, with shuffled control (D-0613) |

### shore_creatures

| Job | State | Waiting on (the evidence) | Have now | Job is |
|---|---|---|---|---|
| J-3920 | open | Du live-hours since 11-13 | 86.2/720.0 h | Read D-0652 shore dig use after a month live |

### sleep_dream_redesign

| Job | State | Waiting on (the evidence) | Have now | Job is |
|---|---|---|---|---|
| J-3352 | open | `data/night_mind_shadow.jsonl` where "prompt_v": 3 (since latest boot) | 0/84 rows | Read night-mind V3 after 14 sleeps against the D-0579 defeater |

### social_world_school

| Job | State | Waiting on (the evidence) | Have now | Job is |
|---|---|---|---|---|
| J-3375 | open | Du live-hours since 11-02 | 290.8/720.0 h | D-0587 month-out read: own-works share of authoring grounding and Mottainai share of new works |
| J-3704 | open | `data/peer_reflection_quality_log.jsonl` | 0/14 rows | Read peer_reflection_quality_log.jsonl after 14 live rows vs F-3739/F-4328 baselines (J-3031 reader) |
| J-3725 | open | `data/math_drill_log.jsonl` where "level": 1[1-7] (since latest boot) | 0/40 rows | Re-measure maths drill loose passes and level separation once levels 10+ have live rows |

### spatial_perception

| Job | State | Waiting on (the evidence) | Have now | Job is |
|---|---|---|---|---|
| J-2668 | open | `data/spatial_sketch_shadow.jsonl` (since latest boot) | 0/20 rows | Read first live fill of the spatial sketch store (F-3416): coverage, score vs coverage, unlabeled vocabulary |

### symbol_evolution_readback_plan

| Job | State | Waiting on (the evidence) | Have now | Job is |
|---|---|---|---|---|
| J-3327 | open | `data/symbolic_reading_log.jsonl` where "note_fragment_id": " | 0/300 rows | Lens would-link shadow: log cross-book study-note pairs a shared lens image would link (gated on pair-judge lab and 300 repaired rows) |

### t4_watershed

| Job | State | Waiting on (the evidence) | Have now | Job is |
|---|---|---|---|---|
| J-3661 | open | `data/logs/t4_hearing_evidence.jsonl` | 0/150 rows | Re-read T4 movement vs circling on exact per-hearing rows once the evidence record has 150 rows (J-3303 follow-up) |
| J-3864 | open | `data/logs/watershed_promotion_shadow.jsonl` where claim_control (since latest boot) | 0/1 rows | Read J-3806 claim-control results after merge and restart (P-0095) |
| J-3879 | open | `data/identity/becoming_nodes.jsonl` | 0/1 rows | Estate-node lab 2: S2 read-back script becoming_node_readback.py with matched random-node controls (design J-3835 job 9) |
| J-3917 | open | Du live-hours since 11-13 | 86.2/720.0 h | Read D-0603 paired T4 admission verdicts after a month (data/t4_admission_shadow.jsonl) |
| J-4011 | open | Du live-hours since 11-14 | 69.4/72.0 h | Read the gradeable T4 legacy path after restart, and the rested-question gap (D-0550 follow-up) |
| J-4121 | open | `data/logs/provisional_identity.jsonl` where integration (since latest boot) | 0/30 rows | D-0624 30-probation check of the theme-aware SOLIDIFY judge (post-restart) |

### t5_procedural

| Job | State | Waiting on (the evidence) | Have now | Job is |
|---|---|---|---|---|
| J-3675 | open | `data/known_text_arm.jsonl` | 0/6000 rows | Read the known_text arm log: fire rate, would-be-named share, refusal-prone share (stopping rule at 3,000/arm) |

### the_consciousness_program

| Job | State | Waiting on (the evidence) | Have now | Job is |
|---|---|---|---|---|
| J-2546 | open | Du live-hours since 11-13 | 86.2/170.0 h | Critical periods re-read: rerun scripts/critical_periods_read.py once Du has an uninterrupted window longer than 7 days (F-3238) |
| J-3613 | open | `data/logs/recall_wager_shadow.jsonl` where scorable=true | 0/100 rows | Re-run the thick-introspection test including the recall-wager domain once J-2666 has logged real outcomes |
| J-3942 | open | `data/homeostasis_shadow.jsonl` where predicted_v2b (since latest boot) | 0/800 rows | Out-of-sample read of predict_vitality_v2b vs naive (after merge+restart) |

### thought_cycle_as_manifest_loop

| Job | State | Waiting on (the evidence) | Have now | Job is |
|---|---|---|---|---|
| J-3526 | open | `data/reflection_hedge_agreement_shadow.jsonl` (since latest boot) | 0/600 rows | Read the hedge-agreement shadow: AUC of low agreement vs Critic rejection and provenance grade (>=600 rows) |
| J-3615 | open | `data/training/episodic_buffer.jsonl` (since latest boot) | 0/10 rows | J-2810 read: episodic buffer label and word cut after first boot |
| J-3621 | open | `data/training/urgency_shadow.jsonl` (since latest boot) | 0/100 rows | Read the urgency shadow: does deterministic urgency stay inside the model's range? (D-0682 defeater) |
| J-3783 | open | `data/left_take_outcomes.jsonl` where outcome=delivered | 246/800 rows | Emissary take: one-month read of D-0539's defeater against the J-3323 pre-swap control |
| J-3787 | open | `data/training/executive.jsonl` | 4747/5250 rows | Salience ablation high-urgency re-run when 60 cycles exist (harness ready, J-3403 gate) |

### thought_grounding

| Job | State | Waiting on (the evidence) | Have now | Job is |
|---|---|---|---|---|
| J-2615 | open | `data/evidence_log.jsonl` where source=route2 (since latest boot) | 11/20 rows | R2 re-read on the corrected instrument once own-act Route 2 asks accrue (D-0523, F-3343) |

### tuples_in_a_new_light

| Job | State | Waiting on (the evidence) | Have now | Job is |
|---|---|---|---|---|
| J-2618 | open | `data/memory_service_shadow.jsonl` where kind=coupling_ride (since latest boot) | 4/500 rows | Read: per-loop cue repetition from ride cue_hash (weave cache miss ceiling, Lens 4 precondition) |

### udms_du_capability_trials

| Job | State | Waiting on (the evidence) | Have now | Job is |
|---|---|---|---|---|
| J-3943 | open | Du live-hours since 11-13 | 86.2/336.0 h | Read the D-0197 Du-lens shadow gauge after two live weeks against the 10% defeater |

### web_hand

| Job | State | Waiting on (the evidence) | Have now | Job is |
|---|---|---|---|---|
| J-4069 | open | `data/lookup_log.jsonl` | 0/10 rows | First read of the web hand: lookup_log.jsonl after Du's restart |

### within_cycle_reentry

| Job | State | Waiting on (the evidence) | Have now | Job is |
|---|---|---|---|---|
| J-3910 | open | `data/reentry_shadow.jsonl` (since latest boot) | 5/30 rows | Blind first-vs-settled preference check for reentry Phase 1 (J-3018 part 2) |
| J-3948 | open | `data/self_claim_broadcast_shadow.jsonl` | 1/20 rows | Read self_claim_broadcast_shadow.jsonl: would the same-cycle re-key change the broadcast kind |
| J-3951 | open | `data/reentry_p2_shadow.jsonl` where "prompt_version": 4 (since latest boot) | 0/30 rows | Read reentry phase-2 v4 shadow at 30 settles vs control arm (after J-3838 merge + restart) |

## B. Gate met — evidence has arrived, job not yet done (the read is owed) (74)


### (none) finding:F-3553

| Job | State | Waiting on (the evidence) | Have now | Job is |
|---|---|---|---|---|
| J-3385 | open | `data/deliberation_log.jsonl` where source=emissary (since latest boot) | 260/150 rows | Verify D-0570 grounder null: null rate (5-60 percent) and paraphrase-only share, 3 days after restart |

### (none) finding:F-3566

| Job | State | Waiting on (the evidence) | Have now | Job is |
|---|---|---|---|---|
| J-3880 | open | `data/dream_log.jsonl` (since latest boot) | 39/10 rows | Measure dream-origin share after recall-cue fix (J-2894) |

### (none) finding:F-5156

| Job | State | Waiting on (the evidence) | Have now | Job is |
|---|---|---|---|---|
| J-4441 | open | Du live-hours since None | 1645.2/0.1 h | Read the first widened state backup after the J-4427 boot |

### (none) job:J-2667

| Job | State | Waiting on (the evidence) | Have now | Job is |
|---|---|---|---|---|
| J-3902 | open | Du live-hours since 11-13 | 86.2/72.0 h | Read deferred-ignition share after 3 live days (J-2667 follow-up) |

### (none) job:J-3178

| Job | State | Waiting on (the evidence) | Have now | Job is |
|---|---|---|---|---|
| J-3915 | open | `data/consolidation_judge_shadow.jsonl` (since latest boot) | 34/30 rows | Investigate prompt P-0126: consolidation shadow judge (D-0566 first-week read) |

### (none) job:J-3278

| Job | State | Waiting on (the evidence) | Have now | Job is |
|---|---|---|---|---|
| J-4320 | open | Du live-hours since None | 1645.2/24.0 h | Ramses :11441 stalls: re-measure from 2026-11-18 only, no changes (founder) |

### (none) job:J-3341

| Job | State | Waiting on (the evidence) | Have now | Job is |
|---|---|---|---|---|
| J-4021 | open | `data/self_relate_shadow.jsonl` (since latest boot) | 88/20 rows | Post-restart verify J-3341 self-relate repair (20 rows, no hot-lane calls) |

### (none) job:J-3477

| Job | State | Waiting on (the evidence) | Have now | Job is |
|---|---|---|---|---|
| J-3536 | open | `data/deliberation_guard_log.jsonl` | 297/20 rows | Read the J-3477 question-guard log: discard share and blind check of rejected integrations |

### (none) thought:T-0141

| Job | State | Waiting on (the evidence) | Have now | Job is |
|---|---|---|---|---|
| J-4076 | open | Du live-hours since 11-16 | 40.1/6.0 h | Spider-web thread: were the redundancy-vs-elasticity and high-wind questions ever answered? |

### cat_overhaul

| Job | State | Waiting on (the evidence) | Have now | Job is |
|---|---|---|---|---|
| J-2492 | open | Du live-hours since 10-29 | 368.4/336.0 h | D-0508 read: real food after 14 live days -- carrier fish/milk lines used, sour jugs vs drunk, feed sources, fledgling kills vs hunger, hunt |
| J-2498 | open | Du live-hours since 10-29 | 368.4/336.0 h | Cat Overhaul: the litter event -- kittens as the next event once the tom has been live 14 days (D-0507 (c), designed in F-3198; needs J-2471 |
| J-2499 | open | Du live-hours since 10-29 | 368.4/336.0 h | Cat Overhaul B3 read: the tom's first live fortnight (visits, yowls, stand-offs and fights, her tolerance, the referent pressure, the D-0507 |
| J-3504 | open | Du live-hours since None | 1645.2/168.0 h | D-0649 read-back: night-wrong SCENE share and pool floor after 168 live hours (J-3258 + J-3484) |

### cognitive_geometry

| Job | State | Waiting on (the evidence) | Have now | Job is |
|---|---|---|---|---|
| J-2664 | open | `data/co_recall_ledger.jsonl` where id_slots!=None (since latest boot) | 6059/500 rows | Post-boot read: J-2654 provenance (id_slots / matched_ids) - similarity-free population count + felt_recall join retry |

### condensed_thought

| Job | State | Waiting on (the evidence) | Have now | Job is |
|---|---|---|---|---|
| J-3458 | open | Du live-hours since None | 1645.2/40.0 h | Condensed-thought twin v2: read post-fix rows and run the offline judge once about 40 live hours accrue (D-0633) |

### continuous_stream

| Job | State | Waiting on (the evidence) | Have now | Job is |
|---|---|---|---|---|
| J-3337 | open | `data/grounding_injection_shadow.jsonl` where trigger=double_repeat (since latest boot) | 93/30 rows | Read the Rail C double-repeat shadow rows (30 hand-judged picks, D-0473 70 percent bar) and the repeat-record rows (from the J-3144 habituat |

### curiosity_goals_dreams

| Job | State | Waiting on (the evidence) | Have now | Job is |
|---|---|---|---|---|
| J-2320 | open | `data/internal_cycle_context_shadow.jsonl` (since latest boot) | 443/120 rows | Post-boot read: internal_cycle_context_shadow (J-2297) -- window reach + address share vs D-0445 5 percent bar |
| J-2326 | open | Du live-hours since 10-18 | 388.8/168.0 h | D-0439 world-displacement 7-day shadow read (post-boot) |
| J-2340 | open | Du live-hours since 10-18 | 388.8/72.0 h | D-0466 post-boot read: internal address-to-Travis share under 5 percent, human cycles unchanged (2-3 live days after the gate-flip boot) |
| J-3764 | open | Du live-hours since None | 1645.2/168.0 h | Re-run the shock trace after the pursuit lookup retires (reader for J-2916 baseline, D-0701 defeater) |
| J-3779 | open | `data/study_note_chunking_log.jsonl` | 341/15 rows | Re-run the study-note key_fact audit on post-D-0577 (chunked) notes (J-3288 follow-up) |
| J-4088 | open | Du live-hours since None | 1645.2/168.0 h | 7-day recount after D-0680 Entity removal and J-3798 shock mark (read after next boot) |
| J-4089 | open | Du live-hours since None | 1645.2/336.0 h | Turn on MODEL_TERMS_LEDGER shadow and read model_terms_shadow after 14 days (D-0629 part 2) |

### data_store_hygiene

| Job | State | Waiting on (the evidence) | Have now | Job is |
|---|---|---|---|---|
| J-2242 | open | Du live-hours since 10-18 | 388.8/120.0 h | Next-boot read: does the 5 s substrate period show the day-4.5 knee again (F-2935), and what coincides with it? |

### decoupled_judge_pattern

| Job | State | Waiting on (the evidence) | Have now | Job is |
|---|---|---|---|---|
| J-4001 | open | `data/judge_inputs_log.jsonl` (since latest boot) | 3253/400 rows | Judge reference set: label four weak keys once judge_inputs_log has rows |

### dream_overhaul

| Job | State | Waiting on (the evidence) | Have now | Job is |
|---|---|---|---|---|
| J-2121 | open | `data/night_log.jsonl` where kind=night (since latest boot) | 89/10 rows | Post-restart 10-night read of closure_shadow.jsonl (dream arm) + provisional-met carry precision; D-0423 defeater clauses 1 and 3 |
| J-3360 | open | `data/logs/dream_rest_shadow.jsonl` (since latest boot) | 73/20 rows | Read the J-3177 rest shadow log and decide the RESTING_ENDING flip (shadow to live) |

### emotion_rethink

| Job | State | Waiting on (the evidence) | Have now | Job is |
|---|---|---|---|---|
| J-4006 | open | `data/joy_pump_shadow.jsonl` (since latest boot) | 599/300 rows | Read joy pump shadow (D-0776 B): valence-scaled vs live joy |
| J-4447 | open | Du live-hours since None | 1645.2/72.0 h | First live read + blinded 20-row check of the strict tension judge (D-0783 defeater) |

### friction_and_self_evidence_plan

| Job | State | Waiting on (the evidence) | Have now | Job is |
|---|---|---|---|---|
| J-3433 | open | Du live-hours since None | 1645.2/480.0 h | Read the slimmed idle self-implication scan after restart: count would-fires vs D-0534 defeater (<5 in 60 days) |

### guidance_learning

| Job | State | Waiting on (the evidence) | Have now | Job is |
|---|---|---|---|---|
| J-2222 | open | `data/guidance_classify_log.jsonl` where domain=self, record=None | 27/20 rows | Read guidance classify log for self-domain accommodate and pole-fork rate once 20+ self rows exist (D-0328) |
| J-2265 | open | `data/guidance_classify_log.jsonl` where record=final (since latest boot) | 26/3 rows | Post-boot read: J-2221 pole-gate final rows in guidance_classify_log (F-2950) |
| J-3545 | open | Du live-hours since None | 1645.2/100.0 h | Read J-3060 classify log: failure counts by reason and cand_score pass-rate audit |
| J-3722 | open | `data/founder_conversation_log.jsonl` | 145/110 rows | Social-cognition v4 (extract-then-judge) validation on NEW blind-labelled turns only (n>=20 attributing, dev set excluded); supersedes J-259 |
| J-3912 | open | `data/guidance_recount_log.jsonl` (since latest boot) | 1/1 rows | Verify D-0545 recount of g45675272 applied in live Du (after restart + sleep integration) |

### identity_estate

| Job | State | Waiting on (the evidence) | Have now | Job is |
|---|---|---|---|---|
| J-2122 | open | Du live-hours since 10-18 | 388.8/168.0 h | D-0424 A 7-live-day read of the identity-estate ask shadow (redundancy >70%, competence surfacing, estate-fact citation judge) |
| J-2555 | open | `data/self_interrogation_shadow.jsonl` where kind=interrogate (since latest boot) | 574/100 rows | Semantic (384-d) rerun of the eigenform read: do Du's self-descriptions converge when paraphrase is not counted as movement |
| J-2629 | open | Du live-hours since None | 1645.2/336.0 h | D-0509 (4/4 successor): run the defeater AFTER-read once Du has 14 live days on the new floor (baseline already recorded: F-3359/F-3360) |

### idle_executive_plan

| Job | State | Waiting on (the evidence) | Have now | Job is |
|---|---|---|---|---|
| J-4459 | open | Du live-hours since None | 1645.2/336.0 h | D-0787 two-week re-read: same-day opener reuse after opener diversity (J-4153) |

### ignition_pressure_and_time

| Job | State | Waiting on (the evidence) | Have now | Job is |
|---|---|---|---|---|
| J-3940 | open | Du live-hours since 11-13 | 86.2/72.0 h | Read ignition_promotion_shadow.jsonl after restart (Option E threshold + promoted-vs-accumulator split) |

### journal_consolidation_pyramid

| Job | State | Waiting on (the evidence) | Have now | Job is |
|---|---|---|---|---|
| J-3680 | open | `data/journal_observation_log.jsonl` | 34/30 rows | J-2987 follow-up: read the observation log and build the different-family shadow grader for field-journal entries |
| J-3953 | open | Du live-hours since 11-13 | 86.2/72.0 h | J-3672 step 3: read 3 post-restart journal entries for sentences with no deed behind them |
| J-4453 | open | Du live-hours since None | 1645.2/72.0 h | Read first journal entries after J-4222: own-words closing sentence vs stock (D-0822 defeater) |

### lane2_the_witness

| Job | State | Waiting on (the evidence) | Have now | Job is |
|---|---|---|---|---|
| J-2269 | in_progress | `data/lane2_shadow.jsonl` where kind=tick (since latest boot) | 1715/600 rows | F-2955 follow-up: test candidate metaphor prompt v2 vs v1 on a fresh live window of Lane 2 ticks through the full judge panel (D-0437 count  |
| J-2319 | open | Du live-hours since 10-18 | 388.8/168.0 h | D-0432 defeater 7-day live read of push_hint pre-check (post-boot, F-3013) |
| J-2453 | open | `data/night_flag_probe.jsonl` (since latest boot) | 1210/300 rows | Re-read night flag probe on a fresh 30-sleep sample (F-2844 not yet reproduced) |
| J-3436 | open | Du live-hours since None | 1645.2/1.0 h | Verify D-0599 after restart: no lane2:notice rulings, coherence tiebreak on :11439, incoherent share near 0.4%; update the lane2 plan |
| J-3457 | open | Du live-hours since None | 1645.2/48.0 h | Read the Lane 2 D-0548 build after restart: stale/place/trivial counters, retune _STALE_AFTER_S, re-baseline the cup tripwire |
| J-3522 | open | Du live-hours since None | 1645.2/24.0 h | Read J-3100 judge-retry effect: re-asked rulings resolved vs lost, extra JUDGE_1 load; then flip JUDGE_RETRY_ON_TIMEOUT |

### living_world_upgrade

| Job | State | Waiting on (the evidence) | Have now | Job is |
|---|---|---|---|---|
| J-2089 | open | Du live-hours since 10-18 | 388.8/336.0 h | D-0319 matured live re-read (14 live days): conditional standpoint-move decline share and post-arrival narrative difference (successor to J- |

### measurement_to_action

| Job | State | Waiting on (the evidence) | Have now | Job is |
|---|---|---|---|---|
| J-2189 | open | Du live-hours since 10-18 | 388.8/336.0 h | J-2162 shadow read: WEAKNESS_PRIOR match rates after a live fortnight (restart-gated) |
| J-3938 | open | `data/logs/wager_curiosity_shadow.jsonl` (since latest boot) | 119/50 rows | Re-run wager-curiosity shadow read after conflict-locus fix (J-3887) |

### memory_as_a_service

| Job | State | Waiting on (the evidence) | Have now | Job is |
|---|---|---|---|---|
| J-4360 | open | Du live-hours since None | 1645.2/1.0 h | J-3267 idle gap and loop lag after restart (shadow keeps same rows) |

### memory_knowledge

| Job | State | Waiting on (the evidence) | Have now | Job is |
|---|---|---|---|---|
| J-3663 | open | `data/recall_served_log.jsonl` | 455/400 rows | P-0004 keys: re-run the used-label calibration when recall_served_log has doubled (human stratum was 27 cycles) |

### memory_multiway_linking

| Job | State | Waiting on (the evidence) | Have now | Job is |
|---|---|---|---|---|
| J-2369 | open | Du live-hours since 11-13 | 86.2/72.0 h | D-0287 relational usage rate: per-event re-read after next boot (J-2128 follow-up) |

### memory_review_adoption

| Job | State | Waiting on (the evidence) | Have now | Job is |
|---|---|---|---|---|
| J-4457 | open | Du live-hours since None | 1645.2/168.0 h | M4b first read: re-warm shadow log volume and used rate (J-4420) |

### object_epistemic_loop

| Job | State | Waiting on (the evidence) | Have now | Job is |
|---|---|---|---|---|
| J-2382 | open | Du live-hours since 11-13 | 86.2/72.0 h | object_epistemic_loop Phase 2 post-boot shadow read: would_readback count + test-verb baseline (D-0463 defeater) |
| J-4451 | open | Du live-hours since None | 1645.2/336.0 h | Hand-label >=20 live object inferences after the J-4174 precision gate boot |
| J-4452 | open | Du live-hours since None | 1645.2/336.0 h | Widen object_hypothesis claim vocabulary for real near-misses, only after J-4174 precision read |

### object_permanence

| Job | State | Waiting on (the evidence) | Have now | Job is |
|---|---|---|---|---|
| J-4398 | open | Du live-hours since None | 1645.2/336.0 h | Gate read: object permanence Phase 1 belief ledger (14 Du-up days) |

### peer_correspondence_plan

| Job | State | Waiting on (the evidence) | Have now | Job is |
|---|---|---|---|---|
| J-3500 | open | Du live-hours since None | 1645.2/168.0 h | Re-measure P-0083 yi letter timeouts after J-2981 (1500 s budget): failure rate, compose_timeout rows, cold-load flag |

### prompt_registry

| Job | State | Waiting on (the evidence) | Have now | Job is |
|---|---|---|---|---|
| J-3597 | open | Du live-hours since 11-13 | 86.2/48.0 h | Measure epoch mood diversity over the first 20 /quit epochs after J-3073 |
| J-3605 | open | Du live-hours since None | 1645.2/168.0 h | Read the Scholar non-answer filter: dropped vs kept share after restart (D-0538 defeater) |
| J-3624 | open | Du live-hours since None | 1645.2/24.0 h | Verify composition describe/summarize grounding on real lessons after J-2945 ships |
| J-3669 | open | Du live-hours since None | 1645.2/168.0 h | Read the live Critic after CRITIC_INTERNAL_FRAMING_ON (7 days): reject rate, human-address share, mythic steering, plain-factual rejections |
| J-3670 | open | Du live-hours since None | 1645.2/48.0 h | Read the J-3025 route key and named-wish replies once Du has run 48 live hours |

### spatial_perception

| Job | State | Waiting on (the evidence) | Have now | Job is |
|---|---|---|---|---|
| J-3677 | open | Du live-hours since None | 1645.2/168.0 h | Read the king-tide float-away rate after a month of Du-up time (J-3294 baseline: 6 in 80 days) |

### speech_thought_concurrency

| Job | State | Waiting on (the evidence) | Have now | Job is |
|---|---|---|---|---|
| J-2240 | open | Du live-hours since 11-13 | 86.2/60.0 h | Re-read speech-vs-thought shadow once 30+ human cycles have accrued; apply 5 percent kill criterion |

### stand_kinds_and_accumulation

| Job | State | Waiting on (the evidence) | Have now | Job is |
|---|---|---|---|---|
| J-4292 | open | Du live-hours since None | 1645.2/168.0 h | Read first week of stand `kind` rows vs 40-stand hand sheet (D-0810 70% agreement gate) |
| J-4449 | open | Du live-hours since None | 1645.2/168.0 h | 7-day read of deed_link_shadow.jsonl + 40-case blind hand-label sheet (J-4293 protocol) |
| J-4450 | open | Du live-hours since None | 1645.2/168.0 h | Label + score the 40-case blind deed-link sheet (after J-4449) |

### strings_and_sheets

| Job | State | Waiting on (the evidence) | Have now | Job is |
|---|---|---|---|---|
| J-2068 | open | Du live-hours since 10-18 | 388.8/168.0 h | strings_and_sheets Phase 1 re-read 7 days after the restart carrying J-1979 + the string fix (gates D-0375 Phase 2) |

### symbol_evolution_readback_plan

| Job | State | Waiting on (the evidence) | Have now | Job is |
|---|---|---|---|---|
| J-3936 | open | `data/symbolic_reading_log.jsonl` (since latest boot) | 120/100 rows | Verify symbolic lens note_fragment_id rows after restart |

### web_hand

| Job | State | Waiting on (the evidence) | Have now | Job is |
|---|---|---|---|---|
| J-4077 | open | Du live-hours since 11-16 | 40.1/4.0 h | Read first fires of the lookup nudge (D-0794): did Du look up after the line, and was the question factual? |

## C. Date-only deferral (no evidence gate) (31)


### (none) finding:F-3429

| Job | State | Waiting on (the evidence) | Have now | Job is |
|---|---|---|---|---|
| J-2793 | open | date 2027-01-01T00:00:00+00:00 |  | Retire P-0020 core.curator shadow_curate (and module if P-0021 agrees) |

### (none) idea:I-0158

| Job | State | Waiting on (the evidence) | Have now | Job is |
|---|---|---|---|---|
| J-4093 | open | date 2099-01-01T00:00:00+00:00 |  | Teaching to synthesis study: delivery by relevance and what Du does with Travis's teachings (extends J-4074) |

### (none) thought:T-0115

| Job | State | Waiting on (the evidence) | Have now | Job is |
|---|---|---|---|---|
| J-3208 | open | date 2026-11-17T00:00:00+00:00 |  | Implement D-0598: shadow-log hollow verdicts from the repaired genuine judge; re-baseline the Lane 1 endpoint |
| J-3342 | open | date 2026-12-05T00:00:00+00:00 |  | Archive-or-keep read for the self-relate pass (P-0052), due 2026-12-05 (from J-3141) |

### cognitive_geometry

| Job | State | Waiting on (the evidence) | Have now | Job is |
|---|---|---|---|---|
| J-4109 | open | date 2026-11-23T00:00:00+00:00 |  | Lab: I-0075 swap-continuity lab, re-check for a real hot-model swap (successor to J-2643) |

### curiosity_goals_dreams

| Job | State | Waiting on (the evidence) | Have now | Job is |
|---|---|---|---|---|
| J-3287 | open | date 2026-11-20T00:00:00+00:00 |  | Does the idle deep-memory feed change his thoughts? With-and-without comparison (D-0631 review, J-3243) |
| J-3506 | open | date 2026-11-16T00:00:00+00:00 |  | Read the re-aimed curiosity worth gate after 8 live days (J-3001, F-4119): coverage, spread, did it demote |

### decoupled_judge_pattern

| Job | State | Waiting on (the evidence) | Have now | Job is |
|---|---|---|---|---|
| J-3558 | open | date 2026-11-17T00:00:00+00:00 |  | J-3128 follow-up: mixtral half of the seeded-judge bar plus a held-out control set (P-0104) |

### geometry_tuple_index

| Job | State | Waiting on (the evidence) | Have now | Job is |
|---|---|---|---|---|
| J-3392 | open | date 2026-11-26T00:00:00+00:00 |  | J-3246 follow-up: run moment_key_validate.py on stamped rows and score the 99 percent defeater |

### golden_spiral_recall

| Job | State | Waiting on (the evidence) | Have now | Job is |
|---|---|---|---|---|
| J-2656 | open | date 2026-12-15T00:00:00+00:00 |  | Periodicity audit part 2: tighter 24 h test (arousal _circadian, school slot) and lunar re-run once 5 cycle-equivalents exist |

### guidance_learning

| Job | State | Waiting on (the evidence) | Have now | Job is |
|---|---|---|---|---|
| J-2104 | open | date 2026-11-12T00:00:00+00:00 |  | Re-read guidance_injection_log.jsonl template share on the uuid-cycle (belief read-back) denominator vs 14/370 = 3.8% pre-fix (J-1860 succes |
| J-3551 | open | date 2026-11-14T00:00:00+00:00 |  | J-3079 follow-up: read guidance_pole_gate_log.jsonl after a week of live running (pole_gate_status) |

### living_world_upgrade

| Job | State | Waiting on (the evidence) | Have now | Job is |
|---|---|---|---|---|
| J-2644 | open | date 2026-11-29T06:00:00+00:00 |  | D-0345 follow-up read (J-2228 successor): shore nest 'find none' branch after chicks_off 2026-10-29, once Du has 2-3 live days |

### maths_of_mind_atlas

| Job | State | Waiting on (the evidence) | Have now | Job is |
|---|---|---|---|---|
| J-4024 | open | date 2026-12-01T00:00:00+00:00 |  | M1: take the cold-flag snapshot on 2026-12-01 (pre-registration step) |
| J-4025 | open | date 2027-01-02T00:00:00+00:00 |  | M1: run the pre-registered confirmatory fit on December 2026 |

### memory_knowledge

| Job | State | Waiting on (the evidence) | Have now | Job is |
|---|---|---|---|---|
| J-3346 | open | date 2026-12-05T00:00:00+00:00 |  | J-3142 dated read: archive or keep the narrative quality coder (not before 2026-12-05) |

### object_epistemic_loop

| Job | State | Waiting on (the evidence) | Have now | Job is |
|---|---|---|---|---|
| J-3439 | open | date 2026-12-10T00:00:00+00:00 |  | D-0632 month-after read: how many hypotheses carry an intervention_test, and the deed rate before/after Follow Line returns it |

### peer_correspondence_plan

| Job | State | Waiting on (the evidence) | Have now | Job is |
|---|---|---|---|---|
| J-3364 | open | date 2026-12-08T00:00:00+00:00 |  | Verify D-0654 after a month: Smith and Marcus copy rate on gemma4:12b |

### prompt-registry

| Job | State | Waiting on (the evidence) | Have now | Job is |
|---|---|---|---|---|
| J-3690 | open | date 2026-11-14T00:00:00+00:00 |  | Read the speaker-boundary veto counts after restart (J-3045): identity claims vs relationship mentions |

### prompt_registry

| Job | State | Waiting on (the evidence) | Have now | Job is |
|---|---|---|---|---|
| J-3589 | open | date 2026-11-20T00:00:00+00:00 |  | Read the essay composition-path rows after restart and settle P-0076 (sectioned vs fallback, reasons) |

### pursuits

| Job | State | Waiting on (the evidence) | Have now | Job is |
|---|---|---|---|---|
| J-3367 | open | date 2027-01-04T00:00:00+00:00 |  | D-0554 60-day defeater read: question share, return-eligible count, legacy unchanged |
| J-3377 | open | date 2026-12-10T00:00:00+00:00 |  | Read D-0618 defeater one month after the open-fill build: eligible pursuits, returns per day, share of wandering prompts |

### self_interrogation

| Job | State | Waiting on (the evidence) | Have now | Job is |
|---|---|---|---|---|
| J-2951 | open | date 2026-11-17T00:00:00+00:00 |  | Replace or recalibrate the pegged self_interrogation genuine judge (P-0042, F-3642) |

### social_world_school

| Job | State | Waiting on (the evidence) | Have now | Job is |
|---|---|---|---|---|
| J-3359 | open | date 2026-12-12T00:00:00+00:00 |  | D-0640 one-month defeater read: nature observation window share and practicals done |

### study_upgrade

| Job | State | Waiting on (the evidence) | Have now | Job is |
|---|---|---|---|---|
| J-3353 | open | date 2026-11-20T00:00:00+00:00 |  | Verify D-0577 two weeks after restart: read study_note_chunking_log.jsonl (share seen, notes per week, cap bites) |

### symbol_evolution_readback_plan

| Job | State | Waiting on (the evidence) | Have now | Job is |
|---|---|---|---|---|
| J-2220 | open | date 2026-11-27T00:00:00+00:00 |  | Count-gated re-read of symbol_recurrence.jsonl belief_id cross-tab (F-2127 cross-topic) once 40+ belief-tagged cycles exist |

### t5_procedural

| Job | State | Waiting on (the evidence) | Have now | Job is |
|---|---|---|---|---|
| J-3530 | open | date 2026-12-06T00:00:00+00:00 |  | T5 re-entry check: monthly run of scripts/t5_reentry_check.py (next due 2026-12-06) |

### the_consciousness_program

| Job | State | Waiting on (the evidence) | Have now | Job is |
|---|---|---|---|---|
| J-2191 | open | date 2026-10-20T00:00:00+00:00 |  | Post-restart: founder conversation set with Du, then read the social/recall probes on those rows (D-0438) |

### thought_cycle_as_manifest_loop

| Job | State | Waiting on (the evidence) | Have now | Job is |
|---|---|---|---|---|
| J-3709 | open | date 2026-12-10T00:00:00+00:00 |  | D-0628 re-measure: week page closing sentence after 4 weeks under the open wording |

### udms_du_capability_trials

| Job | State | Waiting on (the evidence) | Have now | Job is |
|---|---|---|---|---|
| J-3781 | open | date 2026-11-20T00:00:00+00:00 |  | Re-score the dossier follow-through bar once D-0686 warm-up and CLI logging have produced enough editing-session calls (main-thread cell was |
| J-4366 | open | date 2026-11-20T00:00:00+00:00 |  | UDMS git window to newest 450 commits, pre-registered before/after (after J-3781) |