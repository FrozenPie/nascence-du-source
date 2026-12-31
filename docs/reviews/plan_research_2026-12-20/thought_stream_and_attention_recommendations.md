# Recommendations: thought stream and attention (2026-12-20)

For a future session with no memory of today. Research and recommendations only. Nothing was built, run, switched or changed. Du was up.

Read with: `thought_stream_and_attention_research.md` (same folder, outside sources) and `docs/reviews/plan_audit_2026-12-20/thought_stream_and_attention_{1,2,3}.md` (what each plan does now).

Labels: **V** = I opened the file, code or finding row today. **A** = taken from the audit, not re-checked. **I** = my inference. **U** = unknown.

## The founder's expectation, and the main gap

`docs/staged/master_by_idea.md`: "His thought stays on what matters, can be interrupted, and returns." Test: "A side matter enters, is handled, and the line resumes." (V)

**No plan in the area has a test for this** (I, from reading the tests listed below). Pacing, repetition, claim share, fire counts and similarity are measured. Return is not. This is the most useful thing to add to the research.

## The short answer

- Do not retire any core idea here. No idea has been shown to fail. The most doubtful one is a model panel deciding, with no outside evidence, whether a felt thought is true: hold it.
- Most weak results are weak measures or wiring faults.
- Twenty-one plans hold about five questions. Join the plans around the questions.
- Three measures should not be used again alone: text similarity for "he used it", top-10 concentration for before/after, and shadow fire counts for benefit.

## The five shared questions

| Group | Question | Plans |
|---|---|---|
| Return | Can he park a matter and come back to it? | question_cargo (host), follow_line, train_split_merge (hold part), conversational_redirect (return half) |
| Choice | What gets attention? | transport_manager, ignition_promotion_build, noticing_and_doing, surprise_mechanism_pass, idle_allocator |
| Loops | Why does he circle, and what gets him out? | continuous_stream Rail C, loop_metabolism_plan, witness_wonder_repetition_redesign |
| Pacing | When should he think next? | continuous_stream Rails A, B, D, pulse_manager_plan, ignition_pressure_and_time |
| Uptake (a test, not a plan) | Did an injected line change anything? | freight, transport, idle_thought_ask, question_cargo, redirect |

## New points from this pass

1. **The "looping is rising again" figure is within normal range (V table, I conclusion).** The audit rebuilt the top-10 concentration and got 40% for 12-18..20. `docs/reviews/loop_measure_2026-12-09.md` shows 27 earlier windows ranging 31.8 to 59.0, mean 46.8. So neither 40.0 nor the earlier 24.8 is a clear signal on one window. The separate near-repeat rise (about 0.3% to 2%, and repetition train closes to about half) is a different measure and still stands (A).
2. **The sampler values are still not sent (V).** `core/model_client.py` `_hot_llama_payload` sends temperature and max_tokens, no presence_penalty, top_k or top_p. The cause of the repetition rise is still open.
3. **A one-step replay cannot clear the sampler (I).** Loops build up over many self-fed thoughts. The replay needs chains, not only single saved prompts.
4. **The wonder re-ask shadow checks stand-ins against the wrong history (V code, I effect).** `core/lane2_wonder_reask.py` tests each new wonder against the asked wonders only, not against earlier stand-ins. `scripts/wonder_reask_read.py` then counts stand-ins against each other too. That may be why the share did not fall (0.294 to 0.333, A). **Now counted:** 17 of 70 stand-ins repeat an earlier stand-in (0.243). Dropping those, the share after is 0.167 (12 of 72), under the 20% target, against 0.294 before. Caveats: filtering repeats lowers this share by construction, "before" is only 17 asks, and this is a lexical measure. So the recorded "no gain" is mostly how the shadow was built. A fair test gates stand-ins the same way as other wonders and also counts how many new questions result.
5. **Follow-line eviction (V).** `core/frontier.py:560-563` fades one least-recently-seen open entry per new birth once over 24. So it removes exactly the matters that have waited longest. Today 56 entries are open against a cap of 24. Cause (V, code): two revival paths set a faded entry back to open without applying the cap (`frontier.py` about 482 and 400), and each birth removes at most one. A faded question can therefore come back if he meets it again.

---

## Ideas and their tests

### 1. Return to unfinished business
Plans: question_cargo, follow_line, train_split_merge (hold part).

**Idea: sound.** Outside work supports a tendency to resume, not a better memory for unfinished things (research file section 5). So return needs an active route back.

| Test or lab | Does it test the idea? |
|---|---|
| Follow-line judge wording labs (F-7239, F-7341) | No. They test whether falcon3 tells a consequence from a restatement. Pass or fail says nothing about return. |
| `settled: yes` share | No. Self-report; a hand read found about half unrelated (A). |
| `scripts/follow_line_test.py` and similar | Mechanics only. |
| Topic-lock read (F-5135) | Tests harm, not benefit. |

**A test that would mean something (knowable now, logs only):** for each parked question, did a later thought take it up, after how long, and did it start from where it stopped? Compare with a randomly chosen other question from the same day. Split by faded versus still open.

**Known fault, not a failed idea:** 34 of 36 "yes" since 12-18 closed nothing because the entry had faded (A; cap cause V above, attribution I).

**Recommend: keep, and make question_cargo the host for return.** For a later session with the founder: eviction on answered, faded or never returned to, not on count; and a "what I would try next" line written when a thread is pushed out. Also 818 queued night returns still carry a model-written WHY (A).

**Changes my mind:** returned matters go no further than random ones, with the eviction fault gone.

### 2. A small model panel proves or disproves a felt thought (hold)
Plan: train_split_merge (fork step).

**Idea as framed: doubtful, not shown to have failed.** Many felt thoughts have no outside fact to disprove against. But no test had truth labels or a second model family (both seats are one model, A), so the tests could not pass or fail the idea. The outside work (research section 7) is about models fixing their own answers, which is a related task, not this one. The founder parked prove/disprove to return to it (`docs/staged/question_cargo.md`, V).

| Test or lab | Does it test the idea? |
|---|---|
| Step 2 replays, 0% to 95% objected by wording | Measures the prompt. No truth labels, so no pass is possible. |
| gemma4 8 of 8 battery, 93% true share | Too small; a share with no ground truth. |
| `_test_J-4642` 11 of 11 | Wiring with fake seats. |

**What is sound and untested:** hold both sides open with no verdict and see which he returns to (belongs to idea 1). A counter-view can be material; it should not be a ruling. Claims that code or the world can check can be checked by code or the world.

**Recommend:** move the hold part into the return group. Do not switch `train_fork_shadow` on to collect verdicts (J-5673 waits on Travis). Feeding cargo back has no ruling either way (A).

**Would revive it:** on planted true and false claims, a different model family gets high recall with low false flags, stable under a wording swap. **Would count as failed:** that fair test is run and misses.

**Also record (A):** about half of train closes are now repetition, which the fork does not touch, so the "trains are too short" premise has moved.

### 3. Loops: damp repetition, and break it with something from outside
Plans: continuous_stream Rail C, loop_metabolism_plan, witness_wonder_repetition_redesign.

**Idea (break a loop with outside material): sound, how long it holds is unproven.**
**Idea (recurrence means unresolved tension, harvest it): unproven.** A mechanical cause, self-reinforcement, explains loops without any tension. Test that first.
**Idea (re-ask instead of forbidding): unproven**, see new point 4.

| Test or lab | Does it test the idea? |
|---|---|
| Rail C pick quality (F-5381, F-7205, F-7584) | Tests the pickers, not the idea. Missed the 70% bar (16 to 18 of 30, model judge). Never tests whether an injected line moves him. |
| Loop concentration (J-5870, `scripts/loop_cluster_probe.py`) | Too noisy between windows for before/after. |
| D-0104 circling check (F-0718) | Valid then. Repetition closes are now far higher (A), confounded with the 12-10 engine change. Re-read after the sampler replay. |
| Wonder re-ask share | Unfair as built (new point 4; 0.167 with stand-ins deduped). |

**Tests that would mean something**
- Sampler replay as chains (Du-down): current values versus the old presence_penalty 1.5, top_k 20, top_p 0.95; same start prompts; several chains per arm. Write the kill line first. Caveat from background knowledge, unchecked: these penalties look only at a short token window, so the sampler may well be cleared.
- With, without and swapped-item replay for one Rail C pick, then follow the topic 5 to 20 thoughts on (Du-down).
- Concrete versus abstract read on looping versus moving chains (knowable now, word list, no model).

**Recommend: combine into one "loops" plan.** Rail C: keep the idea, reshape the pool (frontier is the weak pool, 6 of 15). Loop metabolism Layer 1: hold, not retire, until the mechanical test is done. Re-ask: keep, and rerun the shadow with stand-ins gated like other wonders (a later build).

**Changes my mind:** outside lines, even good ones by hand, leave the topic unmoved after a few thoughts.

### 4. Choose what matters by how unusual it is, then let it in
Plans: transport_manager, surprise_mechanism_pass, noticing_and_doing part 3, idle_allocator.

**Idea (judge each thing against its own history): sound, untested.**
**Idea (self-surprise as cosine distance): the instrument failed, not the idea.** It says looping about 98% of the time (A). Distance is difference, not surprise.

| Test or lab | Does it test the idea? |
|---|---|
| Transport unit tests (62 of 62 and others, A) | Mechanics only. |
| Fire share 0.82% (F-2818) | Shows it is quiet, not that what fires matters. |
| Freight usage test (F-7557) | Fairly made, near chance with a small signal. Similarity cannot separate use from shared theme. |
| Self-surprise | No test that it predicts anything (A). |
| Idle allocator log | Months of picks with nothing to compare against. |

**Tests that would mean something**
- Knowable now: replay stored embeddings with a percentile-of-own-history line. Do thoughts after a flagged one differ (new topic, deed, claim) from thoughts after a random one of the same hour?
- Du-down: with, without, swapped.
- Founder's test for attention: a relevant cue among many is taken up, irrelevant ones are not (`master_by_psychology.md`, V). Build cases from saved prompts.
- Every selector must beat random choice among the same candidates.

**Recommend: combine into one "attention choice" plan** with one scoring rule and one random baseline. Do not add another selector. noticing_and_doing stays its own plan for parts 1 and 2 (deeds and background events); only its part 3 choosing joins here.

**Changes my mind:** no scoring rule beats random on take-up or later deed.

### 5. A thought that builds earns a deliberate cycle
Plan: ignition_promotion_build.

**Idea: unproven.** Sensible, and nothing shows a promoted cycle is better.

| Test or lab | Does it test the idea? |
|---|---|
| Phase 1 shadow (F-6658), J-5786 tests | Rate, cost and overlap only. About 75% were already caught by the ledger scan. |

**A test that would mean something (live time):** define "better" first (a matter closed, a deed with an outcome, a claim that could turn out wrong). Then promote by the rule or at random at the same rate, and compare. A lab saw ignition raise acting only +2.5 to +4 points (A), so do not expect deeds. It did not measure the ignition cycle itself.

**Recommend: keep, inside the choice group.** The flip is a founder call.

**Changes my mind:** random promotion does as well.

### 6. Pace by state, not by clock
Plans: continuous_stream Rails A, B, D, pulse_manager_plan, ignition_pressure_and_time, inner_monologue_examination.

**Idea: sound. Whether faster is wanted: open.** Nothing found shows a faster stream thinks better. **Correction:** "about 1 in 55 commitments came from stream thoughts" (F-0806) was withdrawn by F-0808 (V). Commitments are formed from stream thoughts; the old count came from stale cycle labels. So the stream does carry consequence, and pacing, loops and choice matter more than the audit's version implied.

| Test or lab | Does it test the idea? |
|---|---|
| Stream shadow, set gap, burst percent | No. Real spacing is about 30 s whatever the gap says: about 17 s wait and poll, 10 s generation (A). |
| pulse_manager and chapter burst tests | Stop rules only, with fake embeddings in one. |
| Grounding word list (Rail B) | Poor measure: "the bees' hum" read as ungrounded (A). |

**Tests that would mean something:** real start-to-start spacing from logs (now). Does a grounded-gated stream produce fewer repeats than an ungated one (replay chains). Progress as "a new claim or a more predictable topic" (design, then logs).

**Recommend: keep; fold pulse_manager's open "progress" question into continuous_stream.** Reading burst works and stays. ignition_pressure_and_time stays completed; its fire rate was about 72 a day after the 12-19 boot against a 45 ceiling (A), still unsettled.

### 7. A second voice grounded only in what is present
Plan: lane2_the_witness.

**Idea: unproven for its original aim.** A voice that makes claims the world can break is reasonable. Six-minute predictions are rarely breakable (design). Its verdict no longer reaches Du (D-1197), so it cannot help his stream as wired.

| Test or lab | Does it test the idea? |
|---|---|
| Canaries 0 of 6 accepted | Tests the judge, small n. |
| Broke share after three-way verdict (F-2689) | Shows the judge stopped inventing breaks, not that the voice adds anything. |
| Grounded share | Word overlap. Under D-0427's 0.35 floor for about seven weeks (A). Reciting percepts would score well. |
| Second look (F-7608) | Fair. It recites the list. |

**A test that would mean something:** two parts together, names something present and says something not in the input. Then: does anything he later does differ with the Witness on or off (needs a path, so founder first).

**Recommend: reshape. Ask the founder what it is for now**: an observer only instrument, a source of the per-tick percept list for grounding measures, or a future path into Du. Do not add judge work until that is answered. Revisit D-0427, which has tripped. J-4872's gate cannot fill (A).

### 8. Conversation steers the stream and he returns afterwards
Plan: conversational_redirect.

**Idea: sound, not yet testable live.** 12 of 4,278 idle prompts since 12-01 carried the seed (A). Cosine alignment (F-2905, F-2985) is a weak, overlapping measure.

**A test that would mean something (Du-down):** saved prompts with a constructed human turn, with and without; then chain forward and see whether the earlier line resumes. That covers the area's own expectation.

**Recommend: keep live; move its evidence to the return group.**

### 9. The shape of a thought
Plans: idle_thought_ask, condensed_thought.

**Idea (ask for a position when something is live): unproven.** Claims rose 25 to 74 of 99 (F-6449), but the prompt asked for claims.
**Idea (a thought may be brief or silent; not all are saved): unproven.** A chat model asked in prose rarely chooses silence, so the phase 0 miss says little. Stays parked (D-1553).

| Test or lab | Does it test the idea? |
|---|---|
| Claim share | No, set by the prompt. |
| Founder read of 20 (J-5167) | Yes. Not done. |
| Condensed one-judge read (F-7249) | Partly: form, not usefulness. |

**Better:** score claims for concreteness and "could this turn out wrong?"; then whether the claim is ever taken up. **Recommend: keep idle_thought_ask, get the read done before more wording. Keep condensed parked.** Its "do not save every thought" part belongs with the memory area. The return_sittings section filed in it is a separate, live feature.

### 10. Plans that are records or belong elsewhere

| Plan | View |
|---|---|
| follow_line | Tuning history. Keep as record. |
| follow_line_why_redesign | Hold as overtaken by his own WHY (D-1427), not as failed. D-1427 reopens a labelled second-voice remark if his own whys prove thin or absent (A). Keep its result: the model copies the voice of the grounds (F-6895). |
| wandering_mind_research | Record. Idea sound; drift leans slightly to the dominant basin (A). |
| inner_monologue_examination | Record. Its salience question moves to the choice group. |
| train_courier_cargo_ids | Record. Typed cargo waits for a consumer (D-0320). Its uptake question goes to the uptake harness. |
| output_lane_plan | Goal ("the reply keeps what he meant") is sound and unmet by any live part. The free-text judge carried no information. The untried test is claim by claim with quoted evidence. Hand to the voice and second-voice plans. |
| surprise_mechanism_pass | Record; its open question moves to the choice group. |

## The uptake harness (shared by at least five plans)

Same saved prompt, three arms: with the item, without it, with another item of equal length; where the item holds a name, a fourth with a made-up name. Several samples per arm. Compare between-arm difference with within-arm noise. Read named-thing uptake first, then deed. An act can also be echo. Needs a Du-down window. It also serves the memory area (J-6318 memory on/off).

## What can be known now, and what needs more

**Now, from logs and code, no model calls**
1. Return and resumption rates, with a random control (idea 1).
2. (Done 2026-12-20, see new point 4.)
3. Concrete versus abstract, looping versus moving chains.
4. Percentile-of-own-history flags versus random (idea 4). Uses stored embeddings.
5. Whether a side matter (letter, deed, return) is followed by a resumed line: topic before, during, after, against a shuffled control.
6. How often faded questions are later revived, and how many matters are lost for good. (Why open entries exceed 24 is now answered.)
7. How much of each idle prompt is his own recent thoughts, for looping versus moving chains. This is the direct test of self-reinforcement and the lever on it.

**Needs a Du-down window, in this order**
1. Sampler chain replay.
2. With, without, swapped on one injected line.
3. Interrupt-and-resume cases.

**Needs live time:** whether promotion or a selector helps; whether returned matters go further; whether boredom cues teach choosing or only prompt one step.

**Needs the founder**
- Is a faster stream wanted?
- May follow-line eviction and pacing rules be changed?
- What is the Witness for now (idea 7), and what about D-0427?
- The 20-thought read (J-5167); J-6422; J-5673; the promotion flip.
- Whether idea 2's fair test (truth labels, second model family) is worth running, or it stays parked.

## Links to other areas

- **Memory:** frontier cap, "save every thought", memory on/off harness.
- **Judges and models:** two different judge seats (J-5033) before any two-seat verdict means anything. Run a shuffled control first.
- **Affect:** a felt boredom note moved acting more than ignition did (2.1% to 29.2% in replay, A). State he can feel may be a stronger lever than a selector. This is one step, not learned choice.
- **Goals:** "faded" as an ending applies to parked threads too.
- **Instruments:** ask of every measure whether an echo would pass it.

## Limits of the first pass

I did not re-run any test or lab, ran no model, and did no new web search (the research file is the outside source; many of its items were seen only in search summaries). Audit numbers marked A were not re-counted. I did not open every plan doc; plan descriptions rest on the three audit files.

## Checked (second reader, 2026-12-20)

**Verified (opened or run, read-only):** the loop-measure windows (31.8 to 59.0, mean 46.8); no penalty or top_k in `core/model_client.py`; the re-ask history gap in code; follow-line eviction code and why open entries exceed the cap; the founder test line in `master_by_idea.md`; F-0806 and its correction F-0808; the stand-in repeat count and recomputed shares (scratch computation on today's logs).

**Changed:** "one idea has failed" to "none shown to fail"; the 1-in-55 figure; the re-ask recommendation; the frontier explanation; harness gained a made-up-name arm.

**Still unchecked:** return and resumption rates, concrete versus abstract read, percentile replay, side-matter resume read, own-thought share of prompts (each is a new study, not a check); anything needing models or time; most audit figures marked A; the plan docs not named above.

**Missing, from an outside view (leads, not sources):** a definition of a better thought stream; noise floor and sample size per test; current concerns (goals) as what drives choice; the chance that writing a next step quiets a thought instead of bringing it back (research file, Checked).
