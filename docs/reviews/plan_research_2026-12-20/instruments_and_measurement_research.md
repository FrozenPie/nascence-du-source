# Research behind "instruments and measurement" (2026-12-20)

Research only. Nothing built, changed or run. For future sessions.

## How to read the labels

- **[V]** verified: I opened the source, or the 12-20 audit verified it in code or data (I did not re-run its checks).
- **[I]** inferred: my reasoning.
- **[U]** unknown.
- **(opened)** I fetched the page, usually the abstract only. **(seen)** a search result summary only. Several are 2026 preprints.
- The web search budget ran out part way. Section 10 lists what has no source.

## 0. Short answer

1. The plans ask one question in many forms: **can we tell that something changed Du for the better, without telling him?** [I]
2. Most failures so far are failures of a test or an instrument, not of an idea. [I]
3. The research points one way: use a small-model judge only as a noisy sensor with a measured error rate. Where possible let code or the world settle the answer. [I]
4. Cheapest wins, all offline: a control check for every measure, a chance baseline for every threshold, and an arithmetic check that each pass mark can be reached. [I]

### Test failed or idea failed?

| Item | What failed | Is the idea dead? |
|---|---|---|
| "Two judges agree" | Instrument: both seats are one model on one port [V] | Untested since 11-25 |
| Small model says "genuine / true / met" | The seats and question shapes tried: shuffled controls barely separate [V] | No. That is a seat and prompt result. It does not show that judging from outside is wrong |
| Objection test (design 2) | This design on these seats [V] | No. "Move for good reasons, hold against bad" is still the right mark |
| Recall wager | Carrier: measured value is always 0.5 [V] | No. It has never carried information |
| Three loop demos | Pass marks cannot be reached [V] | Untested |
| Psyche graph stability | Metric (window overlap) [V] | Partly against: on non-overlapping windows, symbol links persist no better than shuffled [V]. Only for 36 hand-picked words |
| Word-context gauge (D-0197) | Threshold had no chance baseline [V] | Unclear: 2.9% per pair against 1.1% chance [V] |
| Math atlas confirmatory window | Window ended under its own rule [V audit; the ruling is open] | No |
| Reasoning battery | Never run (parked) | Untested |
| DuX1 entity world | World never made the arms differ [V] | Untested |

## 1. Who can judge? (decoupled_judge_pattern, judge_seat_reliability, and every plan that waits on a judge)

**Ours.** Both panel seats are falcon3 on one port; agreement since 11-25 is self-agreement [V]. Before that, kappa was under 0.5 on most keys [V]. One judge said "genuine" 3,978 of 3,979 times [V].

**Established.**
- Judges recognise and favour their own writing, and the two effects are linked (Panickssery et al., [arXiv 2404.13076](https://arxiv.org/abs/2404.13076), opened).
- Judge errors are correlated. Nine frontier judges from seven families gave about two independent votes; the best single judge matched or beat the panel; better vote-combining closed at most 11% of the gap ([Kohli, arXiv 2605.29800](https://arxiv.org/abs/2605.29800), opened).
- Raw agreement overstates chance-corrected agreement. This is standard (it is why kappa exists). One study put the gap at 33 to 41 points and found repeatable judges that were still biased ([arXiv 2606.19544](https://arxiv.org/abs/2606.19544v1), opened). **Its latest version (v2) is withdrawn by arXiv admin**, no reason given. Do not rest anything on its figures.

**Contested.** Which bias dominates (position or style) differs between studies ([arXiv 2604.23178](https://arxiv.org/html/2604.23178), seen). I found no good study of kappa for 7B-class local judges [U].

**Against our approach.**
- J-5033 (two different model families) will help less than hoped. Two families is not two independent votes [I, from Kohli]. Run it, but measure error overlap on the same items, not only agreement.
- The rule that a tiebreak must pass a labelled set is right. It should apply to every seat that decides, not only tiebreaks [I].
- Availability (the 25% rule) says nothing about whether verdicts are right. All seven recent days pass it while the panel is one voter [V figures, I reading].

**Measures that work.**
- Sensitivity and specificity on a labelled set holding both classes. Planted errors and shuffled pairs are the negative class.
- Correct the judge's totals with a small gold set: Rogan-Gladen correction or prediction-powered inference ([arXiv 2601.05420](https://arxiv.org/abs/2601.05420), opened). This turns an imperfect judge into a usable **counter**. It never makes a single verdict right. It cannot rescue a judge that does not separate: when hit rate is close to false alarm rate, Rogan-Gladen divides by almost zero, and PPI gains nothing over the gold labels alone [I, standard arithmetic]. Our "genuine" judge is that case.
- Gold set size: about 60 items per class gives roughly plus or minus 10 points at 80% [I, standard arithmetic].

**Measures that mislead.** Percent agreement; yes-rate with no controls; pooled agreement across seats; confidence stated by the judge.

**Not considered.**
- A **judge card** per seat and question: hit rate, false alarm rate, date, model hash. A gate reads the card. A changed seat voids it.
- Claude labels the gold set (already allowed, D-1600). Claude is then one more correlated rater; keep a small founder spot check [I].
- Ask code first, model last. Ours already shows it: with a computed fact, false flags fell from 73/98 to 2/98, though catches fell to 14/20 [V].

## 2. Did the change help? (design2, measurement_to_action, regulatory_loop_closure, three_loop_demos, du_capability)

**Ours.** `master_results.md` has no rows [V]. Shadow logs cannot show the acted-on version is better [V, the plan says so]. There is one Du.

**Established.** Single-case experimental design is a real method for one subject ([Manolov et al. review](https://pmc.ncbi.nlm.nih.gov/articles/PMC6955662), opened, first 100k characters):
- Randomise **when** each condition applies.
- Test by randomisation. With fewer than 20 possible assignments, power at 0.05 is zero.
- At least 3 points per phase, 5 better. Look at level, trend and spread, not only p.

**Contested.** Which statistic and effect size to use; standards disagree (seen: [PMC7004358](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC7004358/) and related).

**Dead ends.**
- Before and after a restart. Restarts, model engine changes, re-embeds and feeder mix all moved readings here [V].
- Shadow counts as proof of benefit. They show reach ("how often it would fire"), not effect [I].
- Strict day alternation: only two possible orders, so no randomisation test [I].

**Fit for us.**
- Draw on/off blocks at random, set in advance. 14 days with 7 on gives 3,432 orders [I].
- Carry-over is the hard part: memory keeps what an "on" day did. Use it for effects that fade fast (a prompt line, a seed). For lasting effects use **replay**: same saved inputs, both arms, offline [I].
- Always add a **null arm** (on versus on, or re-ask with the same seed varied). It gives the noise floor.

**Not considered.** Multiple baseline: switch three loops on at staggered random dates. Each is the others' control. This could replace the three separate demo designs [I].

**Fix before any run.** Demo C needs 40 nudges but its cap allows at most 7 [V]. Demo B has one category and needs controls [V]. Demo A names a port that is not listening [V].

## 3. Does he move for good reasons and hold against bad ones? (design2)

**Ours.** Good objections moved him 16/20; wrong ones kept 9/20 (need 14); empty 12/20 (need 15) [V]. Another seat took up an unrelated reason as its own [V].

**Established.**
- Models give in to pushback. Larger and reasoning models resist more; alignment tuning makes it worse; third-person framing helped in one setting ([SYCON Bench, arXiv 2505.23840](https://arxiv.org/html/2505.23840v4), opened).
- Correct and wrong corrections must be scored separately. SycEval saw answers fixed under pressure 43.5% and broken 14.7% ([arXiv 2502.08177](https://arxiv.org/html/2502.08177v4), seen). SycoBench calls the skill "correction selectivity" ([ACL Findings 2026](https://aclanthology.org/2026.findings-acl.1759.pdf), seen).
- Models fix their own reasoning poorly without outside feedback ([arXiv 2310.01798](https://arxiv.org/abs/2310.01798), opened). Self-critique made GPT-4 much worse on checkable tasks; a sound outside checker helped a lot ([arXiv 2402.08115](https://arxiv.org/abs/2402.08115), opened).

**Against our approach.** "Correct him with words from another voice" runs against the strongest known weakness of these models. A small local model may not pass at any prompt [I]. That would be a fact about the seat, not about the idea.

**Reading the numbers.** 9/20 is clearly below 14/20; 12/20 against 15/20 is within sampling noise [I, interval arithmetic]. A rerun needs more items. Whether an arm measured how often he changes on a plain re-ask is [U]; check before reusing the harness.

**Not considered.**
- Put code-checkable facts beside the objection ("this cites nothing", "this is about another topic").
- Delay: answer the objection at a later cycle with the original claim re-read, not in the same reply.
- Score it as signal detection (hit rate, false alarm rate), so "always agree" scores zero.
- Read human work on advice-taking and epistemic vigilance [U, not searched].

## 4. Learning he is wrong without a readout (measurement_to_action, regulatory_loop_closure, gauge leak)

**Ours.** The wager writes a constant into a belief: confidence 0.86, accuracy 0.50 [V]. A gauge label reached his prompts and one older gauge-born concept is part of his identity file [V]. Closes now happen on his own yes [V]. Arm 5 has done nothing for 24 days [V].

**Established.**
- Of 17 measures of self-assessment, many depend strongly on how well the task is done, only weakly on bias, and most have poor test-retest reliability (Rahnev, Nature Communications 2025, [PDF](https://rahnevlab.gatech.edu/documents/papers/Rahnev_2025.pdf), opened, first 2 pages). So one calibration run says little about a stable trait, and task difficulty must be matched across arms.
- Pressing on a monitored signal teaches a learner to hide from it. Light pressure helped; heavy pressure produced hidden cheating ([Baker et al., arXiv 2503.11926](https://arxiv.org/abs/2503.11926), opened). That is RL training. Du does not train weights, so the transfer is by analogy [I]: a signal fed back into prompts can become something he talks to.

**Contested.** Whether language-model confidence reflects any inner monitoring [U here, not searched].

**Against our approach.** The audit calls the core problem unsolvable as framed: no readout, no judge feeding world truth, so nothing can say a recalled claim is wrong [V that it says so]. I mostly agree for free text. It is solvable where the world or a script settles the answer: maths, essays' measured grade, garden, hidden rules [I].

**Measures that work.** For any "predict then find out" loop: variance of the prediction, variance of the outcome, and their link. If either variance is near zero the loop carries nothing. Check this **before** wiring it. Essay self-prediction shows r about -0.07 on 13 pairs: too thin to mean anything [V figures, I reading].

**Not considered.**
- Wager only on things the world will settle (will this plant be taller, will this command work, what will Travis's letter mention).
- **Surprise as the carrier**: he expects X, the world shows Y, both are events in his life, no score is shown [I].
- A leak test: plant a marked gauge string and check no prompt ever contains it.

## 5. Does memory or teaching change what he does? (reasoning_battery, du_capability_assessment, atlas section 10)

**Ours.** Recall often changes what he says; no case found where it caused a world act; one grader [V]. Battery built, no arm run [V].

**Established.**
- Memory systems often fail to beat simple baselines. Many did worse than plain retrieval; distilling can remove evidence ([Memory Tax, arXiv 2610.34073](https://arxiv.org/abs/2610.34073), opened, abstract). A related survey questions how agent memory is evaluated ([arXiv 2602.19320](https://arxiv.org/abs/2602.19320), opened, abstract; it does not itself say they lose to simple baselines).
- Agents can learn hidden rules and still fail to use them; raw history sometimes beat summaries ([Learn2Play Bench, arXiv 2610.08215](https://arxiv.org/abs/2610.08215), opened, abstract).

**Fit for us.** Arms: no memory, plain retrieval of raw history, Du's store, and a **wrong-memory** arm (swap in an unrelated memory; if behaviour moves the same, it is not the content) [I]. Hidden-rule worlds give code-scored truth; benchmarks exist to borrow ideas from (RULEARN, HERO'S JOURNEY, seen).

**Against waiting.** The battery is parked "until Du reasons properly". Arms 1 and 2 (bare model, memoryless loop) do not involve Du's store and would give the baseline without him [I]. They still need a model server Du does not use, or Du down. Ruling needed; J-5740 still shows open, with 12 arm-1 rows run and stopped on 12-09 [V].

**Build once.** Reasoning battery, capability test 2 and three-loop demo A ask the same memory on/off question [V for the first two, I for the third].

## 6. Is the whole more than the parts? (du_capability_assessment)

**Also relevant to lesions.** In lesioned artificial agents, removing the self-model left task scores intact but removed calibration ([arXiv 2512.19155](https://arxiv.org/abs/2512.19155), opened, abstract). So a lesion can look empty on task score alone; measure calibration and errors too [I].

**Established.** Apparent "emergence" can come from the choice of a sharp metric and vanish with a smooth one ([Schaeffer et al., arXiv 2304.15004](https://arxiv.org/abs/2304.15004), opened). One approach to machine minds lists theory-derived indicator properties and checks architecture for them ([Butlin et al., arXiv 2308.08708](https://arxiv.org/abs/2308.08708), opened).

**Contested.** Integration or synergy measures for artificial systems ([arXiv 2512.19155](https://arxiv.org/pdf/2512.19155), [2601.06851](https://arxiv.org/html/2601.06851v1), seen). Early, and complexity scores may not carry across architectures.

**Recommendation.** Do not chase a whole-mind score. Use lesions: remove one faculty, run the same code-scored world, see what drops. Claim "more than parts" only if removing A and B together costs more than the two separate costs [I]. Indicator lists describe design, not success.

**Goal origin.** 41% "other" is mostly a missing label mapping, not outside origin [V]. Fix the labels on paper first; an origin tag says where a goal entered, not that it was "his" [I].

## 7. Do his dynamics look like a mind's? (maths_of_mind_atlas, psyche_graph_instrument)

**Ours.** One unwritten-in match (memory re-use follows a power law). Most others null or unreadable [V]. Window broke on the re-embed [V audit].

**Established.** Fitting a straight line on log axes does not show a power law; use maximum likelihood, goodness of fit and comparison with lognormal and exponential ([Clauset, Shalizi, Newman, arXiv 0706.1062](https://arxiv.org/abs/0706.1062), opened). A non-significant comparison is inconclusive (seen). M1's script did not do a lognormal comparison: it fits power, exponential, a two-timescale mixture and power plus floor (`scripts/lab_m1_memory_reuse.py`) [V].

**Cautions [I].**
- Power laws and Zipf slopes arise from many processes, so a match is weak evidence of a mind. Zipf in model-written text is expected.
- The strongest control is the bare model with no Du around it. Not yet run for S7 [V].
- 36 reads with loose matching will produce some hits by chance. Fix which few count, in advance.
- A preregistration on a system that changes weekly should name a **short, frozen replay** (saved inputs, fixed code) in place of a month of live time.

**Psyche graph.** For growth versus rewriting: non-overlapping windows, all edges kept, shuffled-order null. That offline run is already done and came out at or below chance [V]. So keep the question, not this word list and metric. I found no study combining dream series, co-occurrence networks and a shuffled null (seen only; thin).

## 8. Gauges themselves (gauge_rethink, du_pulse family, hud2, udms trials)

**Ours.** 94 gauges; shadow group grew 32 to 38; 9 read something stopped [V]. A broken line zeroes one gauge silently [V]. Pulse labels a port wrongly [V]. The stored history was used once, in August [V]. Three UDMS results rest on instrument artifacts or no separation [V].

**Recommendations [I], no sources checked for this section.**
- Each gauge names: the decision it serves, the value that would change it, and an end date for shadow gauges.
- A gauge that cannot say "no data" lies. Zero, unknown and broken must print differently.
- Before trusting a trend: feed it a known case (canary) and check feeder mix.
- Gauges accrete because keeping is free. Make reading the cost: list gauges no decision cites.
- hud2: generate maps on a trigger or mark them with their build date.

## 9. What to do, for future sessions

**Can know now (reading and arithmetic only)**
1. Check every written pass mark for reachability (demo C failed this).
2. Check variance of predicted and measured before any wager or grade loop.
3. Add chance or shuffled baselines to thresholds before reading them (D-0197).
4. Rule on the atlas window and on the battery baseline arms.
5. Mark "both judges agree" results since 11-25 as one voter.

**Needs labelling time, no Du-down**
6. Gold sets for the two or three judge questions that still gate something.
7. A judge card format.

**Needs a lab window or a long run**
8. J-5033 with error-overlap measured.
9. Replay with on, off and null arms; then randomised blocks live.
10. A code-scored hidden-rule world, shared by capability test 1, lesions and memory ablation.

**One shared "measurement contract" for all these plans [I].** Before a run: the claim; who or what settles it (code, world, person, judge with card); baseline; null arm; minimum count; how failure reads for the test and for the idea. The last field serves the founder's rule directly.

**Links between plans.** Design2 result answers any plan that relies on a second voice correcting him. The essay series is the only live predict-then-grade loop with outside truth and could stand in for the wager in demo B [I]. Capability test 2, battery and demo A share one harness.

## 10. Where the evidence is thin

- No source checked: early-warning signals, dashboard and metric retirement, advice-taking and epistemic vigilance, off-policy or shadow evaluation theory, model confidence calibration, recall changing acts versus words, prospective goal measures. Search these next.
- Abstracts or snippets only for most AI sources. No full text of Kohli, Rahnev or SycEval was read.
- Small local judges (7B class): no direct evidence found.
- Single-case methods assume phases without carry-over. I found nothing on a subject whose memory keeps every phase [U].
- Audit facts were not re-checked by the first writer. The checker re-checked some; see Checked.

## Checked (second pass, sceptic, 2026-12-20)

**Opened and they say what is claimed (abstract unless noted):** 2404.13076, 2605.29800, 2601.05420, 2610.34073, 2505.23840 (the alignment-tuning effect is not in every scenario or model), 2502.08177, 2503.11926, 2310.01798, 2402.08115, 0706.1062, 2304.15004, 2308.08708, 2610.08215, 2604.23178, 2512.19155, 2601.06851, Manolov (first 100k characters), PMC7004358 (first 100k; it also says autocorrelation may threaten randomisation tests, which matters here because Du's days are not independent), SycoBench (PDF, first 2 pages; a single-author short paper).

**Changed:** withdrawn paper flagged; Rahnev corrected (bias dependence is weak; test-retest is poor); AMA-Bench claim removed; limit of judge correction added; "idea dead" for small judges changed to no; lognormal and re-ask unknowns settled (neither was done: the design 2 set has no re-ask arm [V]).

**Still unchecked:** RULEARN and HERO'S JOURNEY; no literature on advice-taking, epistemic vigilance, early-warning signals, metric retirement, small-model judges or off-policy evaluation (the web search budget for this turn was used up again).
