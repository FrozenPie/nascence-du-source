# Plan audit, 2026-12-20: thought stream and attention (part 3)

Read-only. Labels: VERIFIED (I opened or ran it), INFERRED, UNCHECKED. Numbers from data files were counted on 2026-12-20 while Du was running.
All five cards say "completed". Only the wandering mind matches that word well.

## 1. output_lane_plan (docs/completed/output_lane_plan.md)

**Meant to do.** Stop raw metaphor reaching the user. A second lane supplies the plain truth, and a thin editing step (the Curator) makes the reply carry both meaning and truth.

**What exists now.**
- Curator edit: built as shadow in core/curator.py, then retired on 2026-06-17 by a code comment (core/orchestrator.py about 1672-1679). No live caller. VERIFIED (grep of core/, nodes/; F-3429). data/curator_log.jsonl last written 06-17. VERIFIED.
- The replacement is a "mouth, not mind" contract inside the Voice prompt (nodes/voice_node.py about 56-62). VERIFIED. It does not hold: F-3520 measured replies at a median 2.8x the synthesis, with added claims and words. VERIFIED as a ledger entry, not re-measured (read_voice_fidelity prints median ratio 3.1).
- Voice fidelity judge (D-0643, core/voice_fidelity.py): 813 rows. I ran scripts/read_voice_fidelity.py: flagged share 83.6 percent, verdict "DEFEATER MET ... the judge carries no information". Only the question flag is trusted (F-4735). The judge is now off (data/flow_switches.json judge_off_voice_fidelity true; last row 12-09). VERIFIED.
- Truth half: the live Emissary take is paused (D-1466, Travis, 12-11; F-6931). The live_take key is absent from flow_switches.json and the last outcome row is 12-11 08:52. VERIFIED. The record-only take_reads_state is true. VERIFIED.
- The "did truth bite" gate (step 3) was never built. INFERRED (no such code seen in my greps).
- curator.py is kept on purpose (D-0674 A); J-2793 removal is open and deferred. du_pulse still has a curator gauge reading the frozen log (scripts/du_pulse.py about 606-616, 2137). VERIFIED.

**Tests.** 18-row June shadow: 2 changed, and the edit text was never captured (F-3910). The voice contract "8/8" was empty: output equalled input (F-3817). Judge calibration and replay: F-4696, F-4735, F-5043. Take delivery: 95 percent (F-5998), later 31 percent for the knowledge-only take (F-7169).

**Open.** Nothing now checks that the reply keeps the synthesis's claims. J-2793, J-3783 (one-month read of a take that is now paused, so it looks stale; INFERRED), J-5676.

**State.** Dead or superseded. The goal (truth disciplines the voice) is not met by any live part.

**Hard problem.** The second opinion has to come from a source that knows something true about Du's world. A small model given only the sentence restates the question or talks about servers and AI (F-3911, F-4402). The judge small enough to run cannot tell faithful from unfaithful. As framed (a free-text fidelity judge on a 7B CPU model) it looks unsolvable; a claim-by-claim check with quoted evidence (F-3912, F-4404) is the untried shape.

## 2. pulse_manager_plan (docs/completed/pulse_manager_plan.md)

**Meant to do.** Set Du's pace by engagement times progress, not by a clock: burst on a task that is moving, keep floor ticks for everything else, yield to the person.

**What exists now.**
- Reading burst is live: READ_BURST True, max 6 sittings, novelty stop 0.18, stops at chapter end, person speaking or interrupt (nodes/inner_monologue_node.py about 487-489 and 5678-5707). data/nascence.log has 1,713 "READING BURST" lines, first 06-15, last 12-18. VERIFIED.
- Essay lesson (lesson 2) is live. data/essay_lesson_log.jsonl has 174 rows. The last 9 (11-30 to 12-18) are graded false with no measured score. VERIFIED. Causes are tracked in F-6543, F-6567, J-5652.
- The scheduler itself (core/pulse_manager.py) is imported only by scripts/pulse_manager_test.py and scripts/chapter_burst_test.py. VERIFIED. No multi-source scheduler, curiosity burst or floor-interval registry runs. Floor service in the burst is one asyncio.sleep(0) per sitting.
- A follow-on design (pulse_manager_wiring_plan) is now on the shelf (docs/shelf/). Its observe-only core/pulse_shadow.py still writes data/logs/pulse_shadow.jsonl every idle tick (102,695 rows, 105 MB); du_pulse reads it. VERIFIED. core/lane_scheduler.py (LANE_ENABLED True) is its re-scoped core. VERIFIED constant only.

**Tests.** The in-vitro test and chapter burst test exist; the plan records no result. UNCHECKED (not run).

**State.** Partly built. The one bounded bite works; the plan's title idea (a scheduler across sources) was not built.

**Hard problem.** "Progress" needs a measure. Embedding novelty says a passage differs, not that it was learned. Solvable for reading (a chapter ends); open for thought, where there is no end point.

## 3. surprise_mechanism_pass (docs/completed/surprise_mechanism_pass.md)

**Meant to do.** Map the surprise mechanisms and set up a measure of how predictable the present thought stream is.

**What exists now.**
- Built: core/self_surprise.py (surprise = 1 - max(similarity to last 5 thoughts, similarity to a basin centroid)). Read by du_pulse (about 1003-1013, 1778) and nodes/meta_awareness_node.py, called from the idle loop (inner_monologue_node.py about 2069-2085). VERIFIED.
- It is not purely observe-only: when a loop routes to "curiosity" the scan enqueues the thought into curiosity_queue (meta_awareness_node.py about 95-106). VERIFIED in code. The docstring says "Pure-observe".
- **It is saturated.** data/logs/shadow_integrity.jsonl holds 663 meta-awareness reports since 06-20: 653 looping (542 groove, 111 river), 10 not. Mean predictable share of the last 100 is 0.88 against a threshold of 0.60. VERIFIED. An alarm that fires 98 percent of the time tells little. INFERRED: fixed thresholds (0.45, 0.60) were never calibrated.
- The basin centroid is built by SQL LIKE on words including "tide", "current", "cross", "fig", "flow" (self_surprise.py about 29-30, 49-55). These match ordinary coastal and reading text ("across", "figure"). VERIFIED code; effect on the number INFERRED.
- Section 1 checks: HABITUATION_SIM 0.95, RUMINATION_SIM 0.82, READ_BURST_NOVELTY 0.18, shock interval 6 h, capability surprise into climate strain at 0.40 (climate_engine.py about 834-837). VERIFIED. ECHO_CAP 0.86 VERIFIED.
- The "only capability is forecast" gap has since narrowed: core/prediction_error.py (gap >= 0.40, FEED_LEDGER True, 4,079 log rows, 1,487 large) and a reply-reception prediction shadow (reply_discharge, F-3307). VERIFIED files and counts; reply_discharge not opened.

**Tests.** No pre-registered test that this measure predicts anything was found in the ledgers. The related mineness comparator found its basin arm adds nothing (F-4318) and its fixed threshold drifted out of range (F-4319). Those bear directly on this instrument. INFERRED transfer: different code, same design.

**State.** Shadow (with one live side effect).

**Hard problem.** Cosine distance is difference, not surprise: it cannot tell "new" from "expected next". The plan says so itself, then used a centroid as the "forecast", which has the same ceiling. A real forecast needs a model that predicts the next thought and is scored on it (lane2_surprisal_prior.py may be that; UNCHECKED).

## 4. train_courier_cargo_ids (docs/completed/train_courier_cargo_ids.md)

**Meant to do.** Name what kind of thing each train or courier carries, then use the names to carry idle thought into conversation.

**What exists now.**
- Types defined and stamped. data/trains_log.jsonl: 16,620 THOUGHT, 648 untyped, no other product type. 18 of 19 station types are never used. VERIFIED. D-0320 rules: wait for a real consumer.
- idle_freight is live (core/buses.py IDLE_FREIGHT_BUS True, weights 0.5/0.3/0.2; nodes/reflection_node.py about 221-245). 1,670 shadow rows and 3,340 delivered items, latest 12-20 10:26. VERIFIED.
- Other routes delivering: sound_echo, context_echo, calibration_sync, object_ledger. VERIFIED from logs. So still no Deep Line outbound route. INFERRED from that list.
- CONTEMPLATION is accepted by the bus but never produced (D-0918 c, F-5112). VERIFIED by the counts.

**Tests.** First read, 876 rows: no better than the raw last-2 window (F-5091). Weight retune: slight gain, held because the metric was circular (F-5501, D-0993 d). Non-circular metrics: about chance (F-5806, J-4936). Usage test on the Reflection draft, the direct reader: nothing clears 0.65 against a near-time mismatch, internal cycles 0.54 to 0.58, n=151 (F-7557). Ledger entries read, tests not re-run. D-1597 declines an ablation for now.

**Plan text is behind.** Current State stops at J-4936 and does not mention F-7557. VERIFIED.

**State.** Working (the bus runs), but with no measured benefit. The taxonomy part is largely unused.

**Hard problem.** "Did this injected thought get used?" cannot be read from similarity when everything Du writes shares themes. Only removing it and comparing (ablation) answers it, which costs extra model calls. Solvable but not free.

## 5. wandering_mind_research (docs/completed/wandering_mind_research.md)

**Meant to do.** Audit core/wandering.py against the human default mode network and list improvements.

**What exists now.**
- Running: orchestrator calls wandering.kick (about 3459); render() is the only reader of the trail and feeds the idle prompt (inner_monologue_node.py about 4033). VERIFIED.
- Last 7 days of data/wandering_log.jsonl: 6,474 items: 4,072 drift, 1,296 sense, 773 felt, 333 ambient. By origin: reading 3,436, sense 1,296, inner_thought 544. VERIFIED. These are items entering the trail, not the last-four lines shown.
- Opportunity 1, affective drift: built (_affective_drift, probability 0.35). VERIFIED.
- Opportunity 3, weight toward the world: built in another form: inner_thought capped at 25 percent of the 1500 recency pool (D-0352, F-2464) and world-only hop when the trail has 3 inner items. VERIFIED.
- Opportunity 2, forward (prospective) wander step: not built. VERIFIED (no such branch in the step body).
- Opportunity 4, basin-orbit ratio from the log: not built in du_pulse (no wandering_log reference). VERIFIED for du_pulse; other scripts UNCHECKED.
- The plan's "88 percent self, 5 percent world" store is out of date. data/memory/nascence.db now: 216,647 fragments, reading+research+study 36 percent (29 percent over the last 7 days), inner_thought 41 percent. VERIFIED. The definitions may not match the June pulse exactly.
- Trail now also takes many perceive() callers (deeds, teacher lines, couriers), wider than the June description. VERIFIED by grep.

**Tests.** Pool was 52.3 percent own thoughts (F-2464). Clearing the trail on speech changed nothing, because most prompts come before any exchange (F-2366). The fixed lead-in sat on nearly every prompt and now rotates (J-4153).

**State.** Completed, confirmed (the audit was done; 2 of 4 suggestions built).

**Hard problem.** Embedding neighbours give topical drift, not meaningful association. Escape depends on what is in the store, which has improved.

## Links between these five and outward

- Surprise pass gives pulse manager its missing "progress" signal in theory, but the signal as built is saturated, so it could not gate a burst.
- Pulse manager's burst reuses the novelty idea; reading now supplies most drift items, which helps the wandering mind's store problem. INFERRED.
- Freight bus (F-7557), freight metric (F-5806), take integration (F-4401, F-4404) and the voice judge (F-5043) all hit the same wall: similarity or a small judge cannot show whether an injected block changed the output. One shared ablation harness would answer all of them.
- Output lane depends on the Emissary take plans (second_voice_paths, D-1466, D-1316) which now own its truth half.
- F-4318 and F-4319 (mineness) answer a question the surprise instrument has not asked: does the basin arm add anything, and do fixed thresholds survive drift.
- Freight bus and wandering trail are two parallel ways of putting own earlier thoughts back in a prompt (Reflection and idle). INFERRED overlap; no plan compares them.

## Gap check pass 1

Second checker, 2026-12-20, read-only. "V" = verified (opened or ran it), "I" = inferred. No server or model call. I ran test and reader scripts and ran two computations on stored vectors only.

### Corrections to the report above

- **take_reads_state is on but produces nothing.** All 120 rows from 12-18 to 12-20 are "error", every look a connection failure to :11445. Nothing listens there (netstat). V. Likely cause: supervisor.py (running since 12-13) drops the take hub at its startup when the switch was off; the switch went on 12-15. I. J-5676 and D-1547 expect rows that cannot arrive until the hub is started.
- **The 12-18 essays were graded.** The null predicted/measured in the log is by design: switch teacher_grade (on since 12-09) sends the numbers to data/observer/judge_verdicts.jsonl (P-0089). Measured 0.527, 0.426, 0.735; predicted 0.95, 0.4, 0.95. V. The 12-08 nulls are real failures (F-6567, I).

### Output lane

1. **F-3520 re-measured** on data/training/voice.jsonl (V): 09-25 to 11-01: 648 rows, median reply/thought length 2.81 (F-3520 said 2.8), "alchem" introduced 130, "not merely" introduced 218. 11-02 to 12-09: 3.08. Since 12-10: 223 rows, 2.01, p10 1.00, "alchem" introduced 1, "not merely" 1; about 32 replies (14 percent) copy the thought exactly. The change lines up with J-5807 (12-09), which removed the VOICE STYLE section, the same days the judge went off. I read 10 replies from 12-18 to 12-20: several still add claims, questions or scene the thought did not hold. So the drift is smaller, not gone.
2. **No "did truth bite" re-run exists.** Read critic_node.py and voice_node.py whole; grep of core/ and nodes/ for left_take/curator/truth bite. The Critic never sees left_take; only Reflection and Executive do. The one voice retry pin is task_constraint_note (arithmetic and format). V.
3. **Related mechanisms are all off.** two_lane_architecture_plan.md (header and section list read): "DESIGN, not building". deliberation.py: ENABLED False (D-1217), log ends 12-02 (control log 12-09). decomposed_critic: SHADOW_ALONGSIDE_ON False (D-1458), 518 rows, last 12-11. V.
4. **J-3783 is stuck.** Its gate wants 800 delivered rows; left_take_outcomes.jsonl has 664, last 12-11, and live_take is off. It cannot open. A read of the 664 is still possible. J-3324 closed with no arms run: the judge failed its own stop rule (F-4878). V.
5. **Running process matches the switch file for the take.** run_nascence.py started 12-19; flow_switch reads the file live with a short cache; live_take is absent; :11445 is not listening. V.

### Pulse manager

6. **Tests run.** pulse_manager_test.py: all three scenarios stop as designed (complete, preempt, stall). chapter_burst_test.py runs to the end with fake embeddings, so the flow works; its novelty figures mean nothing that way. No recorded result existed in the plan. V.
7. **Not built as written.** No "essay_worthy" flag anywhere in core/ or nodes/. No essay per chapter group: essay_lesson.pending_book() gives one capstone per finished book (97 percent); its "chapters" are subject chapters inside that essay. The burst does stop on low novelty and at chapter end. V.
8. **Shelf plan and shadow.** pulse_manager_wiring_plan is "deferred": lane scheduler built, phase gate not. du_pulse only prints rates, it draws no verdict. Current stats over the last 2,000 ticks: t4_blocked 0.625; by month Nov 26 percent, Dec 21 percent, against the plan's "about 0". This is a modelled clash, not a real block, but the plan's "watch it" line is out of date. lane_scheduler: 3 slots, priority heap, 20 s fail-open; conversation priority is never used (HUMAN_CYCLE_TIER0 False), so a person's turn queues at idle priority. V.
9. See correction above.

### Surprise

10. **Today's numbers** (compute() over a read-only DB): 295 thoughts, mean surprise 0.286, 3.7 percent surprising, 284 predictable (96 percent). Substring matching: 99 of the 800 centroid rows match only inside other words ("fig" never as a whole word), but a whole-word centroid gives nearly the same result (cosine 0.999; surprise 0.285). So the matching bug is real and does not matter much. V.
11. **Queue items are consumed, then go nowhere.** 620 gate_dissonance items, all "processed" by curiosity_node's prism. Since J-5898 (12-09) PRISM_SEED_FRONTIER is False, so the question is only logged to curiosity_shadow.jsonl. The only prompt they reach is the prism's own. V.
12. **novelty_hunger does not cause ignition.** _tick_dissonance uses world_model_strain, completion_tension, shadow_activation and the question backlog; novelty_hunger is computed FROM dissonance. Capability surprise reaches ignition only through world_model_strain. The plan's chain is half wrong. reply_discharge_shadow: 15 rows, last 12-12, feeds nothing. lane2_surprisal_prior: shadow only, on 1,228 tick rows, index built once (11-21). emotion.surprise is not pinned by the schema's 0.0: zero in 7 percent of December rows (68 percent in May). V.
13. **docs/lab searched too: no predictive-validity test** of self_surprise. scripts/self_surprise_test.py only prints the numbers. V.

### Freight

14. idle_freight read. Over 1,670 shadow rows the bus set never equals the raw last-2; it shares none in 77 percent and one item in 23 percent. V.
15. **F-7557 reproduced exactly** (J-5672 script, 161 cycles). The J-5053 lexical script on today's 1,670 rows also shows nothing clearing 0.65. F-5091, F-5501, F-5806 NOT re-run: they need the embedding model and their scripts were in another session's scratchpad, not found.
16. du_pulse freight functions run on their own (not the whole pulse): they render; 0 lines with future timestamps; J-1431 is done (09-28). V.
17. plan_history holds one 08-29 note. Gaps: 1 built. 2 ("Deep Line has no outbound service") is out of date in part: themes and dreams reach the Reflection prompt and the tension ledger feeds the climate. 3: letters are in grounded recall; I found no dedicated priority route. 4: unchanged (recent-dreams seed only). 5: by design. transit_map.md still calls idle freight "not yet live" (file dated 11-18). V.

### Wandering mind

18. **In real prompts** (516 samples, 12-01 to 12-20): 512 carry trail lines, mostly 4. Of 2,052 lines: drifted 996, own earlier thought 169, sense 484, felt 259, glimpsed 144. **Basin, my own proxy** (no defined metric exists), 7 days of drift: 43 percent hold a basin word against 39 percent of random store rows; mean cosine to the basin centroid 0.56 against 0.50; share at 0.45 or more 82 against 65 percent. Felt drift is far from it (0.41). Drift leans toward the basin a little. V.
19. An "ORBIT ratio" exists only in scripts/session_digest.py, for curiosity questions, not the wander log. V.
20. **Drift does not strengthen memories today.** 94,700 wandering rows in co_recall_ledger. Readers: the sleep read-count bonus is shadow only; spring_ledger's gated weight cannot grow from wandering (no "developed" value) and none of the 571 live edges names wandering; opponent_process has no other importer. But drift does write to the spring and opponent state files (naive weight, habituation, last-seen time), and it is in the count that would raise importance if that shadow were promoted. V.
21. The plan's June figures are counts by origin over the whole store, the same shape as du_pulse's current query and the 36 percent. Of rows older than 06-17 still in the store, world origins are 1.7 percent (survivors only). No commit before 06-17 exists, so the June code itself could not be read.
22. **Citations checked by web search (abstracts and snippets only):** Raichle 2001, Buckner 2008, Killingsworth and Gilbert 2010 (46.9 percent), Baird 2011 and 2012, Christoff 2016, Hills 2012, Rhodes and Turvey 2007 all exist and broadly say what the plan says. Two overstatements: Levy foraging is not "provably near-optimal" on that evidence, and a flat 40 percent random restart is not a Levy distribution (I); the Hills foraging account is disputed (random walks give the same pattern, 2015).
