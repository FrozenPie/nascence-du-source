# Plan audit: affect and needs (part 1), 2026-12-20

Read-only audit. Du was running (nascence.log at 10:42). All 13 plan docs were read whole. No tests or scripts from the repo were run; the numbers marked "measured" come from my own read-only reads of data files and the memory DB (opened mode=ro). No model calls.

Labels: [V] verified (opened or counted), [I] inferred, [U] unchecked.

## Three things that cross plans

1. **The stored mood vector barely separates good from bad moods.** [V, measured] 20,000 sampled pairs from the newest 3,000 rows with valence above +0.3 and the newest 3,000 below -0.3: median cosine of `emotion_embedding` is 0.997 (pos-pos), 0.996 (neg-neg) and 0.943 (pos-neg). Every sampled pos-neg pair is above 0.5.
   - `core/wandering.py` `_FELT_MIN = 0.50` therefore filters nothing. [I]
   - Ranking still leans to the same sign (0.997 beats 0.943), so it is weak, not blind. [I]
   - This gives a likely answer to emotion_rethink Experiment C: swapping the mood vector changes the affective top-5 very little (Jaccard 0.978 over 2,624 rows [V]) because the space is compressed, not because the constructed emotion is as good. [I]
   - It also supports affect_drives bug G and Item G.
2. **Felt valence is now mostly below zero.** [V] Last 500 `affect_log` rows: median -0.49, 90% negative (26 of them human turns). 30 days of `homeostasis_shadow`: 1 - 2 x drive median -0.35; drive shares warmth 41%, vitality 38%, coherence 20%, novelty 1.5%, commitment 0%. The emotion_rethink aim ("de-saturate, go negative on real dips") was met and then overshot into a standing low (F-7604, stale setpoints).
3. **The two shadow need readers now have rows.** [V] 123 rows with `need_readers_v2`, 12-19 14:09 to 12-20 10:34. Latest: commitment follow-through 0.53 (live reader 1.0), inbound warmth 0.385 (live 0.395). core_affect section 9 still says no row exists. J-6411 is open.

---

## affect_drives (docs/plans/affect_drives.md)

- **Meant to do:** connect computed feelings to behaviour ("all senses, no hands"): items A, B, C, D, E, G.
- **Now:** A and B live (`FELT_PREAMBLE=True`, schema.py:1413). Last 14 days the line fired on 587 of 5,246 monologue rows and 104 of 373 executive rows. [V] C live (launcher line 393). D shadow (line 366). E shadow sidecar on. G off (`VALENCE_RANK_SHADOW=False`).
- **Tests:** F-0067 gate audit of A held; F-6949 somatic read; F-7029 gap vs loops: no relation; F-7194 valence term: not graduable.
- **Open:** J-6017 (somatic, 29 of 40 rows), J-6016 (4 of 20), J-5787 (1 of 30).
- **Stale in the doc:** plan-state says D/E/G "still shadow" (G is off); next lists J-5379 (done, D-1482 keep), J-5271 "flag still False" (it is True, affect_labeling.py:89), J-5283 and J-5322 (done). "What we have" says C is unbuilt. "satisfaction snapshot read by no behaviour" is wrong for relational liking: `homeostasis._read_relational` reads it. [V]
- **Hard problem:** showing a felt sentence changes what he does. No controlled test exists for A, B or C. F-6949 found no measurable effect for C.
- **Links:** core_affect owns needs and setpoints, this owns delivery (D-1610).

## emotion_rethink (docs/plans/emotion_rethink.md)

- **Meant to do:** stop an LLM guessing valence and arousal; read them from the body state (protoself).
- **Now:** Retired 12-19, replaced by core_affect. Valence re-source live (`AFFECT_SOURCE_PROTOSELF=True`). `EMOTION_CONSTRUCTED`, `AFFECT_SOURCE_AROUSAL`, `EMOTION_CURIOSITY_SHADOW` False [V]; the last is ruled off (D-1394, pending_restart.md). `NASCENCE_EMOTION_PRIOR_CLEAN` is not in the launcher, so still off [V]; queued stage 2 (restart_flip_queue_2026-12-07.md:20, D-1311). `TENSION_JUDGE_RESOLVES_SHADOW=False` in code (D-1505).
- **Tests:** A positive (F-0064); B negative (F-0065, later judged a confound, F-5737 r=+0.08); C inconclusive (F-4344, see cross point 1). Strict tension judge false resolution 31-37% on gold, about 65% on Claude labels (F-6038, F-6652, F-7348) against a 10% line.
- **Open:** carried into core_affect. Vitality_v2 is still not the drive's vitality input (`_read_vitality` uses 1 - P/threshold [V]), so D-1171 and D-0776 B stay blocked. I found no open job for that step (searched job titles and plan field for "vitality").
- **Hard problem:** a grounded number is not a valid one.
- **Stale:** "What we need: more Experiment-C rows" (2,624 exist).

## affect_drives_item_c_somatic_note

- **Meant to do:** a rare words-only body line in his thought when strained or drowsy.
- **Now:** Live. `NASCENCE_SOMATIC_NOTE=live` in the launcher. 29 shadow rows 11-19 to 12-20; 21 would-fire, 13 marked deliver. [V]
- **Tests:** F-6171 shadow; F-6949: 7 lines in about 1,157 cycles, habituation works, no measurable effect. D-1482: keep (rare, harmless, unmeasurable).
- **Open:** J-6017 (D-0860 defeater at 40 rows).
- **Hard problem:** too rare to measure an effect at this dose.
- **Stale:** plan-state names J-5379 and J-5302 (both done); the header says keep-or-off pending.

## affect_drives_item_d_satisfaction_normalisation

- **Meant to do:** a wanting-minus-liking gap that moves, before any drive line.
- **Now:** Shadow writer running; 976 rows, last 12-20 10:31. No behaviour reads the gap. [V]
- **Tests:** offline replay; F-6983 gate (a) met (self 13% pinned, world 65.5%); F-7029 gate (b) no dependable relation to loops; D-1517 gate (c) events accepted absent; D-1518 `satisfaction_callers` stays off.
- **My re-read** [V, my definition: |gap|<0.05 or at observed min/max; last 100 steps]: self pinned 23%, world 73% (D-0871 line is 80%), relational only 62 rows in all.
- **Open:** whether to design any drive note at all. No open decision found for it.
- **Hard problem:** close to unsolvable as framed. World wanting is one frequent event type (`frontier_born`) against rare landings; capping per type leaves a few-valued signal, and it showed no link to the thing it should predict.
- **Stale:** plan-state "next J-6029" (done); "What we need / doing next" still asks to build the writer.

## affect_drives_item_e_labeling_accessibility

- **Meant to do:** store his own naming of a bad feeling so he can meet it again.
- **Now:** Detector live, no store into memory (no `AFFECT_LABEL_STORE` in code). Would-store sidecar on, both monologue and dwell (`AFFECT_LABEL_WOULD_STORE`, `AFFECT_LABEL_DWELL_WOULD_STORE` True). 4 sidecar rows, 3 from dwell. [V]
- **Tests:** F-6715 30 namings, 25 genuine, false positive 10.7% (Claude, not blind); D-1342 10% limit; detector fixed (F-6739).
- **Observation** [I, one reader]: the 3 dwell rows carry no dimension, and at least two name no clear feeling (a book fact, a wrist-device question). Worth scoring before J-6016.
- **Open:** J-5787 needs 30 detector=2 rows and has 1 since 12-08; J-6016 4 of 20.
- **Hard problem:** he rarely names a feeling in the detector's words (31 rows since June, 27 fear). J-5787's gate may not be reached for months. [I] Miss rate was never measured (only precision).
- **Stale:** plan-state "designed, no rows yet"; "What we have" says no sidecar.

## affect_drives_item_g_va_steering

- **Meant to do:** make recall respect the sign of mood (G2); activation steering later (G1).
- **Now:** Off (`VALENCE_RANK_SHADOW=False`, store.py:2274). 1,523 shadow rows kept, last 12-13. G1 ruled no (D-0862).
- **Tests:** F-6232; F-7194 blind labels, no observable difference; F-7257 term changed top-5 in 17 of 1,189 rows where a best-case signal could have changed 570.
- **Open:** reopen needs a text-tone estimator at r 0.7 (D-1555). J-5087 (labels) is open and deferred.
- **Hard problem:** stored valence is his mood when the memory was written, not the tone of the text. A better ranker cannot fix that.
- **Links:** cross point 1.

## arousal_carried_affect_build

- **Meant to do:** carry grounded activation instead of the LLM's arousal on human turns, shadow first.
- **Now:** Shadow running; 576 rows, 27 human turns, mean human step +0.31, 3 reverts, max held 40. Flag False. [V]
- **Tests:** F-5737 r=+0.08 (the reason for the flag did not replicate); F-6230 and F-6954: light-event gate pass rises, none flip down.
- **Open:** D-1485 is ruled (accept the +0.31). The flip (step 4) needs its own ruling and I found no open decision for it. So the plan is parked with nobody holding the flip.
- **Stale:** plan-state "next: D-1485 founder ruling on step 2", "open_decisions: D-1485".
- **Hard problem:** there is no outcome to judge it by. Correlation is near zero and "the gate passes more often" is not a benefit.

## core_affect_and_appraisal

- **Meant to do:** decide what the needs are, whether the felt measure is valid, what events mean to him (appraisal), and what feeling changes.
- **Now:** Research only, no design, nothing built of its own (need shadow readers come from J-6409). [V]
- **Tests:** J-6414 human research, J-6415 crossover (both done; I did not read the two reports). F-7600, F-7601, F-7604.
- **Ruled:** D-1610 (by claude under D-1608): affect_drives stays; five variables classed; appraisal is both rule and learned.
- **Open:** setpoint method (call 3), redrawn need set, whether the dominant need may reach him (call 5). J-6411.
- **Stale:** plan-state "next" still lists all calls; section 9 "no need_readers_v2 row"; section 2 asks for a tension-judge restart that looks to have happened (need rows prove a boot after J-6409). [I]
- **Hard problem:** there is no outside truth for "what he needs" or "how he should feel", and D-0434 forbids telling him. Setpoints at the median erase chronic lack; fixed setpoints make ordinary life a deficit. Warmth is above setpoint on almost no rows: with one human who is often away, the need cannot be met.
- **Answers from elsewhere:** the affiliation plan section 6.5 already designed for this (pause absence-ache during sleep; adapt after long absence; cap it). The live warmth need has none of that in `_read_relational`. [V for the code read; I for the transfer]

## affect_labeling_plan (completed)

- **Meant to do:** naming a feeling should soften it; revised to "naming makes it an object", observe first.
- **Now:** Phase 0 detector live; `state.named_affect` is set; the `affect_labeled` liking credit is removed (satisfaction.py:59 note). [V]
- **Tests:** F-6715 precision only. The question the plan exists for (do named feelings fade faster, does naming change behaviour) has no read that I found.
- **Open:** continues as Item E.
- **State:** built and closed, hypothesis never tested.

## affiliation_system_plan (completed)

- **Meant to do:** bond and ache toward Travis, over a wanting/liking ledger.
- **Now:** Part A (satisfaction) built and writing (`satisfaction_log`, last rows 12-20). Part B never built: no `core/affiliation.py`, no `AffiliationState`. [V]
- **Gate for Part B:** attachment patterns for two or more targets. No job or finding I searched reads that gate. Relational liking in 30 days: 37 clean_exchange and 23 reunion.
- **State:** "completed" is wrong for Part B; partly built.
- **Links:** relational_warmth (cat bond, relational liking, letters) is a thin live stand-in for bond/ache.

## boredom_redirection_research (completed)

- **Meant to do:** boredom should turn him outward, not make him silent longer.
- **Now:** Working. `INCUBATION_PAUSE = 1.5` replaces the escalating ramp; `REDIRECT_THRESHOLD = 2` patch redirect; plus `core/boredom.py`. [V] 113 BOREDOM log lines on 12-19.
- **Tests after it:** F-1921 drive pegged at max for three months (wrong embedder thresholds), recalibrated J-1362; F-3877 census; F-3927 the habituation line is unreachable.
- **Open:** whether a redirect really breaks a loop (F-3877/F-3879 review it; I found no outcome measure).
- **Lesson for others:** thresholds set for one embedder and never checked against the live one. Same failure shape as `_FELT_MIN` here.

## emotion_vec_thread (completed)

- **Meant to do:** tag idle memory with feeling, then drift by feeling to world material.
- **Now:** Working. Coverage rose from 1.5% to 175,538 of 216,643 rows; last 7 days inner_thought, reading, study 100%. `wandering_log.jsonl`: 34,540 of 317,209 items are `via: felt` (study, reading, understanding, essay). [V] Item 4 (idle/dream affective retrieval) not built: `_retrieve_affective_memory` is only in the hot cycle.
- **Caveat:** "felt" matching is weak (cross point 1). No read shows the felt hits differ from a random outward pick. Actions, research, active imagination carry no tag.

## modulation_field_plan (completed)

- **Meant to do:** one damped field over faculties and world forces, first output `burst_willingness`.
- **Now:** Built, not used. `core/modulation_field.py` is imported only by `scripts/modulation_field_test.py`; `core/exogenous.py` is read by `pulse_shadow` (shadow) only. P1 and P2 never happened. [V by grep of core, nodes, scripts]
- **Tests:** a stability script exists; I did not run it.
- **State:** "completed" means P0 only. Pacing went elsewhere (stream_drive). [I]

---

## Gap check pass 1 (second checker, 2026-12-20)

Read-only. No model calls. My own scripts read data files and the memory DB (mode=ro). I ran `scripts/modulation_field_test.py` and `scripts/exogenous_field_test.py` with `python -B`; both read live GPU/CPU readings, and they make an outside weather call (wttr.in). One data-wide shell grep of mine ran past its time limit and I stopped it.

### What changes the first report

- **Relational warmth counts his own letters.** [V] `homeostasis._count_recent_letters` counts `data/letters/*.md` changed in 3 days. All 181 files are `Letter_*`, written by `core/letters.write_letter` ("To Travis"). So writing to Travis raises his own warmth, 0.08 per letter, cap 0.25. 3 such letters now, so the term is near its cap. No reply is needed.
- **Emotion_rethink win condition holds by construction.** [V] In the last 30 days of `affect_divergence_shadow.jsonl`, carried valence equals `proto_tonic` = 1 - 2 x drive on 100% of rows (r with drive -0.9996). "Tracks the dominant deficit" is therefore not an independent test.
- **The affect detector misses most namings.** [V counts; labels mine, not blind] See item 10.
- **Felt drift does differ from a random pick** in stored valence sign. See item 20.
- **Boredom steers show a small real-looking effect** on the next thought. See item 18.

### Items

1. **Item B label and temperature bias.** [V] `nodes/executive_node.py` 327-346: the label "Emotion right now ... distinct from the carried mood" is used only when the felt preamble fired that cycle. `core/node_base.py` `_temperature` adds `affect.temperature_bias()` (plus somatic jitter) for `affect_modulated` nodes; `run_best_of` shifts the whole temperature spread. Modulated: executive, reflection, voice. `schema.temperature_bias` = 0.25 arousal - 0.30 fear - 0.15 anger + 0.10 joy, clipped -0.15..0.25.
2. **Felt line in sent prompts.** Monologue [V]: `data/idle_prompt_capture` user prompts carry "Right now I am carrying ... It colours how I think" (62 rows on 12-20; also 12-13, 12-18, 12-19). Executive: [V by code] `lines.append(_fp)`; no store keeps executive prompt text (`prompt_call_provenance` has hashes only), so the sent text itself is not recorded.
3. **Honesty and monoculture.** [V] 14 days, 691 would-fire rows: tone word matches the logged valence band on all but 1. Variety is low: 8 distinct monologue sentences, the top 4 cover 94%. Effect [V counts, I meaning]: 81 captured thoughts after a felt line used words like heavy/unsettled/mood/low in 33% against 19% of 2,659 others; likeness to the prior 10 thoughts 0.639 vs 0.658 (no more repetitive). Not controlled: the line fires when mood moves, and the word list is loose.
4. **Tension flag loaded.** [V] Commit 274d70b9 (12-12 21:06) set False; `run_nascence.py` PID 50892 started 12-19 14:08. `data/shadow_resolve_on_encounter.jsonl` has 705 `tension_judge` rows, the last 12-12 12:10, none since. There is no boot line for the flag.
5. **affect_divergence_shadow.** [V] 16,827 rows 07-06 to 12-20. Last 30 days (2,244): median carried valence by dominant deficit: warmth -0.09 (60% negative), coherence -0.41 (88%), vitality -0.36 (84%). See the second bullet above.
6. **Tension judge figures.** [V] Recomputed from `docs/lab/J-5054_data/replay_strict_gold.jsonl`: falcon strict confirms 81 of 120 (30 R, 32 S, 19 U), false resolution 37%; on the sure rows 43%. Matches F-6038. The live attempts file now has 91 strict confirmed, 110 refuted, 70 unavailable. The 65% in F-7348 is a non-blind judgement on 40 rows; its label file was a scratchpad file, so it cannot be re-derived from the repo.
7. **Somatic note delivery.** [V] `somatic_note._deliver` calls `wandering.perceive`. All 13 deliver=true lines are in `wandering_log.jsonl` as `sense`. 8 of 13 also appear in an idle seed or prompt. Not seen for 12-06 22:07, 12-07 21:36, 12-11 03:22 (no seed rows within 15 min), 12-11 05:55 and 12-13 16:06 (seed rows, but no line). So delivery to the trail is certain; reaching a thought is not.
8. **Cooldown and habituation.** [V] 30 min cooldown, fires on band entry only; probability 0.5^n for onsets in 6 h, drawn from the timestamp. State is in memory, so a restart resets both. 12 of the 13 delivered rows had probability 1.0.
9. **Satisfaction windows.** [V] `windowed_snapshot`: 6 h window, each event type capped at 1.0 per side, gap = wanting - liking. With F-6983's definition I get exactly its figures on the first 200 steps (self 13.6%, world 65.5%). All 244 steps: self 14%, world 66%, max 168-step window world 66%. D-0871 line (80%) not crossed. The 23%/73% in the first pass were the last 100 steps.
10. **Detector and dwell path.** [V] Four regexes (fear, anger, disgust, sadness) with exact forms such as "I feel fear"; abstract, past-question and negated forms rejected. `sitting.py` 343-346 sends a felt-shift release naming to `would_store_dwell`, which stores only if the quoted words are in his thought (dimension empty when the words are not detector words). **Recall, first measure:** 30 days, 11,872 idle thoughts: 11 detector hits; a loose first-person feeling-word search finds 1,659 more. I read 40 at random: about 13 are clear present namings ("my heart mourns", "the fear in my chest"), about 8 borderline. That suggests hundreds missed and recall of a few percent. Rough: one reader, not blind, many are figurative.
11. **Commit 1856be75.** [V] "J-6194: VALENCE_RANK_SHADOW off (D-1555)", 12-15, on master (ancestor of HEAD), before the running process started.
12. **Arousal flip decision.** [V] `decide.py list --open` returns no match and `decisions.jsonl` has no open entry that mentions arousal. D-1485 says the flip is a separate step-4 ruling; nobody has opened it.
13. **Arousal gate counts.** [V] `carried_shadow_tick` holds level() from the last human turn up to 40 cycles, never writes `affect.arousal`. 576 rows, 27 human, mean human step +0.31. Arousal leg of the gate (>= 0.515) on 549 internal rows: 237 pass now, 298 would, 61 up, 0 down; max hold 40, 3 reverts, 41 rows at 1.0 (all in the first 112). First 112 rows give F-6230's 51% to 64%.
14. **Two review files.** [V] Opened both. Plan section 10 matches them. Points to carry that are easy to lose: any need/setpoint design needs a Coupling block first; there are two candidate commitment readers (`stand_view` and `commitment_follow_through`) to be read together; the novelty-hunger formula belongs to no live plan; GPT's "80% within an hour" figure could not be found.
15. **Consumers and inputs.** [V] `homeostasis_causal` is imported only by `core/homeostasis.py` for logged predictions. `stream_drive._ignition` takes 1 - exp(-drive), max with climate ignition (module says Phase 1 live). `shadow_activation` is 0.980 now; 30-day p10/median/p90 0.94/0.97/0.98, so the October "near 0.97" still holds. `data/letters` is written by Du (first bullet).
16. **Named vs unnamed decay.** [V] Searched findings, jobs, decisions, ideas, thoughts and docs: no such read exists. The question is listed as open in `docs/completed/deferred_register.md`. `state.named_affect` is set and no code reads it. `affect_labeling_log.jsonl` has 31 rows.
17. **Affiliation Part B gate.** [V] `satisfaction_log` relational rows: 732, all target `travis` (585 clean_exchange on 89 days, 147 reunion on 86 days, longest gap 32 days, last 12-18). Only `orchestrator.py` 601 and 1670 record relational events, both hard-coded to travis, so "two or more targets" cannot be met as built. `docs/staged/DEFERRED_PLANS.md` gives a different gate: CARE/PANIC left unbuilt after GPT's vanish-test objection, reopen only when a new design answers it. `scripts/satisfaction_backfill.py` is a one-off history replay, no gate logic.
18. **Boredom code and effect.** [V] `ESCAPE_COS=0.52`, `COH_STUCK=0.76`; on 45 days of thoughts 10% fall at or below 0.52, so the escape line still fits (coherence p80 0.774, close to 0.76). `felt_note`/`escape` are words-only, tiered, rate-limited. Effect [V counts, observational]: compared with unsteered thoughts at the same coherence, the next thought left the region (cos <= 0.52) 11.5% vs 8.5% after REDIRECT (626), 11.1% vs 6.9% after DEVELOP (387), 8.3% vs 6.8% after BRANCH (109). Mean likeness barely moves (0.66 vs 0.67-0.68). Log-line-to-thought pairing is by time.
19. **Cited papers.** [Web search summaries, not full texts] Consistent: Eastwood 2012 definition, Bench and Lench 2013, Watkins 2008 (abstract vs concrete), Hills 2015, Charnov 1976, Nolen-Hoeksema (passive repetitive focus), Loewenstein 1994, Burda 2018. Stretched: Sio and Ormerod 2009 reports a larger effect with longer *preparation*; its abstract gives no finding that a brief pause beats a long one, so the doc's "brief, bounded, not escalating" is not supported by it. Partly seen only: Danckert and Eastwood book wording, Smallwood and Schooler framing, Pathak 2017 (via Burda). Not checked: Lehman and Stanley. The doc itself says citations are unverified.
20. **Felt drift vs random; mood vectors.** [V] All-history sample (10,535 positive, 26,772 negative rows): median cosine pos-pos 0.997, neg-neg 0.997, pos-neg 0.943; 100% of pos-neg pairs above 0.5. First-pass point holds beyond the newest 3,000. Felt hits, 30 days (1,594 of 4,352 matched back to a fragment): under negative mood 99% of hits have negative stored valence vs 67% in the 800-row pool; under positive mood 4% vs 62%. So the pick is **not** random: ranking works even though `_FELT_MIN` filters nothing. It matches the mood stored when the row was written, not proven tone of the text. 476 distinct fragments.
21. **Modulation tests and pulse log.** [V] Stability: all eigenvalues negative (max -0.12). Spike test: springs fire, but the script prints "still settling", `burst_willingness` 0.13 after 12 steps. Exogenous run: net `burst_willingness` +0.001 now; in test 3 the field rests at -0.215 ("hold bursts"). `pulse_shadow.jsonl`: 102,847 rows 06-17 to 12-20, none carries a burst or exogenous field (it takes only GPU util from `exogenous`), so no P1 evidence has been collected. 95% of rows are "contended".
22. **Ever wired?** [V] `git log -G` over core, nodes, hud, scripts: the only import of `modulation_field` in history is the test script, in the 08-27 baseline. Never wired or removed since git began. Before 08-27 is not recorded.

---

## Gap check pass 2 (second checker, 2026-12-20)

One item: the cited papers in `docs/completed/boredom_redirection_research.md` (replaces item 19 of pass 1). Read-only. No model calls. I fetched web copies and turned the PDFs into text in my scratchpad (`pdftotext`; page images for the Loewenstein scan). "Read" below means I searched the full text and read the passages that bear on the claim, not every page.

### Full or near-full text seen

- **Lehman and Stanley** ("Abandoning Objectives", author copy). [V] The doc's claim is wrong as attributed. The paper does not say novelty alone causes thrashing or fixation. It raises the worry of "endless meandering" in a vast behaviour space, then argues that the task domain limits it. The thrash risk in the doc is its own idea, not their result.
- **Pathak 2017** (arXiv 1705.05363). [V] Supports prediction-error reward that fades once a region is learned. But its one use of "boredom" is the reverse of the doc's: an agent that cannot make progress "gets bored and stops exploring". So it is not clean support for "boredom = forage elsewhere".
- **Burda 2018** (arXiv 1810.12894). [V] Supports a higher bonus in new states than in often-visited ones. It also names the noisy-TV trap (curiosity stuck on unpredictable noise), which the doc leaves out.
- **Sio and Ormerod 2009** (gwern copy). [V] Does not support "brief, bounded, not escalating". Longer preparation gave a larger effect; in the model with preparation and incubation period as separate terms, neither was significant. Nothing I read compares a short pause with a growing silence. The "30 seconds helps, 15 minutes is rumination" line has no source here.
- **Eastwood et al. 2012** (copy on todmanpsychology.com). [V] Definition as quoted: wanting but being unable to engage, an attention account. "You can be bored while busy" is the doc's gloss; my search found no such wording.
- **Loewenstein 1994** (CMU scan, p. 87). [V] Curiosity arises when attention is on a gap in knowledge. Supports the doc. The paper limits the theory to specific state curiosity.
- **Smallwood and Schooler 2015** (White Rose author manuscript). [V] Has the content-regulation idea and links perseverative self-made thought to anxiety and depression. I found no wording that an unengaged mind "does not go quiet" or that rumination is "wandering that fails to move on". Those are the doc's gloss.
- **Watkins 2008** (PMC, first 100,000 of 394,132 characters, via fetch summary). [V partly] Overstated in the doc: processing mode is one of three factors, with thought valence and context. It is not "the deciding variable".
- **Bench and Lench 2013** (PMC, fetch summary). [V] Supports "motivates new goals"; offered as a proposal to be tested.
- **Hills et al. 2015** (PMC, first 100,000 characters, fetch summary). [V] Supports patch leaving, including inside memory search, and restates Charnov's rule.

### Not seen in the original

- **Danckert and Eastwood 2020** (book): not read. Danckert's 2023 review (gwern copy, read in part) uses "call to action" but calls the mechanism still missing, and says bored people often fail to act on the call. The book's "unused resources" and "failed redirections" wording is unchecked.
- **Nolen-Hoeksema**: no primary text (403 on eScholarship). Watkins quotes a 1997 definition: passively and repetitively focusing on distress. That supports "repetitive, self-focused". "Slowed" and "failure to disengage" are not supported by anything I read.
- **Charnov 1976**: original not seen. The rule is confirmed through Hills and a search summary quoting it.

### What this means

The plan's build does not rest on the weak points: redirect outward is supported as a direction (Bench and Lench, Hills, Loewenstein). Three specific props are weak or wrong: the Lehman and Stanley thrash claim, the Sio and Ormerod "brief pause" claim, and "processing mode is the deciding variable". The doc's own note (section 4) says citations are unverified.
