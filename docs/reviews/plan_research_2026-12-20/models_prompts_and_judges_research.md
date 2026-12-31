# Research behind the area: models, prompts and judges (2026-12-20)

Research only. Nothing built, run or changed. Project facts come from the audit files in `docs/reviews/plan_audit_2026-12-20/`; The first draft did not re-check them; see "Checked" at the end.

**Labels.** verified = I opened the source or the audit marks it verified. inferred = reasoned. unknown = not found. **[opened]** = I fetched the page and read a summary of it (not the whole paper). **[search]** = seen only in search results, so weaker. **[memory]** = my background knowledge, not checked today.

The web search budget ran out part way. Not searched: provenance labels in prompts, activation steering, surprisal calibration, metacognition measures (meta-d'), judge yes-bias. Treat those as thin.

## The short answer

1. The ideas in this area have not failed. What has failed is the **measuring**: leaked and broken banks, one voter counted as two, and before/after reads with several changes at once.
2. Outside work agrees with what the labs found: prompted models are poor at judging open questions without outside facts, agreement is not correctness, and output format buys parsing, not judgement.
3. The most useful next work is shared by many plans: **one way of proving a judge or an arm can be trusted**, used by all of them.

## Founder expectation for the area

"His models are tools inside him; prompts carry his own voice, whole." Test: swap a seat or prompt and behaviour holds; judges are checked against blind samples (`docs/staged/master_by_idea.md`). **inferred:** today neither half of the test can be run. There is no noise floor to say what "behaviour holds" means, and no blind sample set with trusted labels for most prompts.

---

## Problem 1. Can a local model judge open questions ("genuine", "true", "met")?

Plans: followline_structured_judge, du_prompt_model_benchmark, moe_seat_benchmark, record_built_prompts. Also second_voice_judge, judge_seat_reliability, t4 and self-interrogation plans in other areas.

**Ours.** T4 judge: yes to real days 54%, unrelated days 39%. Tension judge 37% false. Critic seats miss most planted faults (qwen 6/40, Gemma 10/40). Where it works: real against shuffled pairs (46/60 against 3/60, easy negatives), when code supplies the key fact (falcon false flags 73/98 to 2/98, recall then 14/20; Gemma 7/98 and 40/40, F-7241), and a two-question genuine grader on Gemma (specific 23/25, hollow 1/17; falcon3 fails it, F-7264).

**Established.**
- LLM judges carry position, length and self-preference biases ([survey](https://arxiv.org/html/2411.15594v3), [position bias study](https://aclanthology.org/2025.ijcnlp-long.18/)) [search].
- Self-correction from a prompted model's own feedback has not been shown to work in general tasks; it works with reliable outside feedback ([Kamoi et al.](https://arxiv.org/abs/2406.01297)) [opened]. Intrinsic self-correction of reasoning often fails or makes it worse ([Huang et al.](https://arxiv.org/abs/2310.01798)) [opened].
- Judges miss fine errors: one cultural-error benchmark reports recall at most 0.48 ([JuICE](https://arxiv.org/html/2605.26955)) [search].
- Human raters also disagree a lot on argument quality ([study](https://arxiv.org/html/2404.09696)) [search]. Some of our questions may have no single right answer.

**Contested.** Whether checklists of yes/no questions fix it. They raise agreement ([CheckEval](https://arxiv.org/html/2403.18771v2), [TICK](https://arxiv.org/html/2410.03608v1)) [search], but agreement is consistency, not proof of being right. Also whether newer large models can self-correct; the surveys above predate much of that.

**Measures that work.** Balanced accuracy; hit rate and false-alarm rate separately; planted faults; shuffled or off-subject pairs.
**Measures that mislead.** Raw accuracy on one-sided sets (our constant "no" scores 19/20); agreement between seats; parse rate; a judge's own confidence.

**Weak routes (not shown, not dead).** Asking the same model to check itself with its own feedback (outside work). Asking it a different question can still add something (F-7264). Adding output structure to improve a verdict: no gain seen on our small sets (F-6975, F-7132).

**Against our approach.** For the Critic and genuineness seats, a gate that waits for a trusted small-model verdict may wait forever. That is the plan assumption to question, not the model list.

**Not yet considered.**
- Split every judge question into (a) facts code can check, (b) a narrow comparison, (c) a remainder that stays observer-only.
- Ask "which of these two" instead of "is this good", with order swapped (tried once, F-7568: 37/60 and 3/60 on easy negatives). [memory: pairwise is usually steadier than absolute rating, but has order bias]
- A published test for whether a model may replace human annotators: the [alternative annotator test](https://arxiv.org/pdf/2501.10970) [opened, first 100k characters]: at least three human annotators and about 50 to 100 instances (30 minimum). So it cannot be met with Claude labels alone.

## Problem 2. One voter counted as two

Plans: every panel plan; J-5033.

**Ours.** Both judge seats are one falcon3 server, so "both agree" is self-agreement (audit, verified).

**Established.** Different models still share errors. Nine judges from seven families behaved like about two independent votes; prompts, temperature and reasoning did not remove it ([Nine Judges, Two Effective Votes](https://arxiv.org/abs/2605.29800)) [opened; three language-inference datasets, frontier models]. A majority can trail the best single judge, and votes without labels cannot tell you which case you are in ([2612.11523](https://arxiv.org/abs/2612.11523)) [opened].

**Contested.** The earlier "panel of diverse small judges beats one big judge" result ([Verga et al.](https://arxiv.org/pdf/2404.18796)) [search] against the two above.

**Against our approach.** J-5033 (two different families) fixes the honesty of the word "two". It should not be expected to make verdicts much better. **inferred**

**Recommendation.** Judge J-5033 by error overlap on a labelled set (when one is wrong, is the other?), not by family name. Where only one seat is good, use one and say so.

## Problem 3. Benchmarks that can be believed

Plans: du_prompt_model_benchmark, prompt_seat_routing, moe_seat_benchmark, tiny_bonsai.

**Ours.** `gold_class` leaked into 14 fixtures; the Critic bank has no human message and never defines "veto"; banks are 9 to 48 cases; labels are mostly Claude's.

**Established.**
- With 0 failures in n cases, the true failure rate can still be about 3/n at 95% [memory, standard rule]. 14 of 14 still allows roughly 1 in 5 wrong.
- A judge's error can be measured on a small labelled set and the big-set result corrected, with an interval ([Lee et al.](https://arxiv.org/html/2511.21140v4)) [opened, first 100k characters]. Also [prediction-powered inference](https://arxiv.org/html/2606.05308v1) [search]. Both assume the human labels are truth and the judge behaves the same on both sets. One worked example needed about 200 labels for an interval under 0.1.
- The correction only works if the judge is better than chance. **inferred:** if the T4 figures are its hit and false-alarm rates, hit + correct-rejection is 1.15 (chance is 1.0). The correction is still defined, but its variance is very large, so it is not practical at our label counts.

**Measures that mislead.** Ranking models on a bank that no baseline was run against. Scoring a bank that changed wording since the live prompt changed.

**Recommendation: a bank entry rule** (a written rule, not code, to start):
1. Run a constant answer and a no-input or field-removed control. If either scores well, the bank is void.
2. Both classes present.
3. The fixture is the live prompt's current form.
4. Planted faults and shuffled pairs included.
5. Report counts and an interval, not a bare fraction.
6. Say who labelled. Claude labelling is allowed (12-16 practice) but is one more model, so agreement with Claude is not truth for a model-judge question. Keep a small founder or second-rater slice to measure that, only if Travis wants to.

## Problem 4. Which model for which prompt

Plans: prompt_seat_routing, moe_seat_benchmark, du_prompt_model_benchmark.

**Ours.** Resolver built, switch off, zero shadow rows: shadow evidence needs the switch on, and the plan text reads as if a ruling is needed first. Candidate moves rest on void banks. One hot model; CPU threads already full.

**Established and contested.** Routing and cascades can save cost, but simple nearest-neighbour routers compete with elaborate ones ([LLMRouterBench](https://arxiv.org/html/2601.07206v1)) [search], and published savings are often favourable cases with cost measured in API money, not local latency ([self-hosted routing](https://arxiv.org/pdf/2606.27457)) [search]. I found nothing on per-prompt seating for many small local prompts. **unknown**

**Against our approach.** 104 sites with about 3 banks: a seat table cannot be filled by evidence at this rate. Grouping prompts by task type (the benchmark plan's own aim) assumes a model good on one prompt in a group is good on the others. That is untested.

**Not yet considered.** Start from failures, not from models: list the few prompts that visibly fail live (parse errors, timeouts, over-budget, known bad verdicts) and seat only those. Latency and parse can be measured now without any gold. Test the group assumption on two prompts that both have banks.

**Note.** The shadow calls bypass the lane scheduler and go to the judge and dreamer servers, so turning shadow on changes what it measures (audit, verified by reading).

## Problem 5. Should judges return structured, per-item readings?

Plans: followline_structured_judge, record_built_prompts.

**Ours.** Parses 260/260; no better or worse than prose on 35 labels (30/30, 27/29 by arm); pair lookup skips all 130 repeat calls; Follow Line structured reading right on 13 of 17 disagreements, both readers Claude.

**Established.** Format restrictions can hurt reasoning ([Let Me Speak Freely](https://arxiv.org/abs/2408.02442)) [search]; the cost is larger for models near their limit, grows with schema complexity, and "think freely, format after" recovers most of it ([Capacity, Not Format](https://arxiv.org/abs/2606.09410)) [opened; single-author preprint]. Also [The Format Tax](https://arxiv.org/html/2604.03616) [search].

**Against our approach.** Our seats are small, so they are the at-risk group. Our test showed no harm on 35 labels, which is too few to rule out a moderate one. **inferred**

**Verdict on the idea.** Alive, but for a different reason than first hoped: its value is bookkeeping (what bore, from which source, no repeat calls). Judge it on that. The 80% different-family agreement gate on "bears" measures consistency only, and cannot be run with one family.

**Not yet considered.** Free text first, then a second small formatting step. Ask one item per call rather than one large record. A held-out set of items that plainly do not bear, to check it can say no (22 of our 35 hand labels are "does not bear").

## Problem 6. Wording changes move behaviour (first person)

Plans: idle_prompt_first_person, prompt_manager.

**Ours.** After first person: causal words about 7.6% to 1.4%, near-repeats up (double repeat 0.8% to 11%); since 12-18 causal 2.4%, repeats 9.6%. **The engine also changed on 12-10** (ollama to llama-server, presence_penalty 1.5 to 0, top_k 20 to 40, min_p added) on the same boot (REPORT section 5, verified).

**Established.**
- Small format or wording edits can move results a lot ([single character](https://arxiv.org/pdf/2510.05152), [token-level instability](https://arxiv.org/html/2506.10095)) [search].
- Persona framing does not improve factual accuracy and its effects look largely random ([Zheng et al.](https://aclanthology.org/2024.findings-emnlp.888/)) [opened]. I found no controlled "I" against "you" comparison on identical tasks. **unknown**
- Engine defaults differ, especially repeat and presence penalties and min_p ([sampler guide](https://smcleod.net/2025/04/llm-sampling-parameters-guide/)) [search, secondary; sources disagree on exact defaults].
- Loops in self-feeding and agent systems are a known failure ([DeLoop](https://arxiv.org/pdf/2610.19376), [repetition locking](https://arxiv.org/pdf/2610.24715)) [search].
- Human research: talking to oneself in the second or third person helps emotion regulation compared with "I" ([replication](https://pubmed.ncbi.nlm.nih.gov/35568270/); original Kross et al. 2014) [search].

**Against our approach.** The human work says "I" is not automatically the healthier inner voice; it is the more immersed one. It does not show anything about a language model. The founder's rule is about ownership of the voice, which is a design value, not a performance claim. Keep them apart: the idea should not be retired on the repeat numbers, and should not be expected to improve anything by itself.

**Measures that mislead.** Causal-word rate as a stand-in for reasoning. It counts words. Before/after across a boot with other changes.

**Recommendations.**
- Treat the sampler change as the first suspect for repeats. A replay of the same captured prompts, four cells (old/new wording x old/new sampler), separates them. Needs a Du-down window.
- First run the same arm twice (A/A) to get the noise floor. This also gives "behaviour holds" its meaning.
- Any prompt-change read should record engine and sampler values. Call provenance stores model, lane, num_ctx, temperature and max_tokens, not engine, penalties, top_k or min_p (verified).

## Problem 7. Knowing what was sent, and whether a change helped

Plans: prompt_manager, prompt_registry, p0 provenance coverage, prompt_flow_map (history).

**Ours.** Registry green. Provenance covers 73 to 83% of live stations, stores hashes not text, rotates weekly, nothing reads it; deed vote left no row (a fix is in the working tree today, not yet running). The hand map of leaks went stale in days. 162 "PROMPT OVER BUDGET" lines have no owning plan.

**Established / unknown.** [memory] Good practice is versioned prompts tied to a fixed regression set; a log without a comparison shows cause of nothing. A single-author technical report gives a rough guideline of 400 to 600 cases per condition to detect a 5-point pass-rate change ([2601.22025](https://arxiv.org/pdf/2601.22025)) [opened, pages 1-10 and 20]. That is for unpaired sets; scoring the same cases in both arms needs fewer. **inferred:** our banks can only detect large changes.

**Against our approach.** "Change wording only on evidence" cannot be met for most of 170+ sites. Either most wording is a design choice and labelled so, or a few high-traffic prompts get real tests.

**Recommendations.** Rank sites by firings and consequence; give tests to the top handful only. Keep idle-prompt text captures for them. An uptake claim counts only against the same prompt with the item removed (our Smoke-Root result: 41/834 shown, 0/2,189 not shown). State the reader of the provenance log or call it an archive.

**Labels in prompts.** "Every line says where it came from" is a sound goal for records. Whether our small models act differently on a source or confidence label is **unknown** and testable: same prompt, label present or absent or swapped.

## Problem 8. A model that writes or picks the prompt

Plan: prompt_writer_llm (designed, no real run).

**Established.** Model-driven prompt optimising beats hand prompts on scored benchmarks: [OPRO](https://arxiv.org/abs/2309.03409) up to 8% on GSM8K and up to 50% on harder tasks, [APO](https://arxiv.org/abs/2305.03495) up to 31% over the starting prompt [both opened]. Both need a trustworthy score.

**Against our approach.** Idle thought has no gold, so the optimiser would be steered by a judge from Problem 1 and would learn that judge's biases. **inferred** An optimised prompt may also stop sounding like him, against the founder rule.

**Status of the idea.** Not failed; blocked. Parts that need no judge (does a picker repeat less, cover more of what is live, stay in budget) can be measured. The frozen control arm predates first person, the new ask and noticings, so it must be refrozen before any run.

## Problem 9. Tiny model plus tricks

Plan: tiny_bonsai_tricks_benchmark.

**Ours.** Control vectors give a gentler affect steer, no task skill; curvature walks reach more, answer no better; surprisal prior AUC 0.58 (95% 0.46 to 0.71, 104 pairs) against 0.862 offline; the 13/14 Defeater claim is void.

**Outside work.** Checked later: steering did well on traits and poorly on knowledge-dependent targets ([2511.18284](https://arxiv.org/html/2511.18284v1)) [opened]; feature steering on Llama cost accuracy and coherence ([2602.04903](https://arxiv.org/html/2602.04903)) [opened; not control vectors]. [memory] offline-to-live drops in calibration are common.

**Verdict.** The "tricks give task skill" hope has not been validly tested here: the control-vector nulls (F-7231) used the leaked Defeater bank and the old Critic prompt (verified). The "cheap affect steer" and "surprise signal" ideas are separate and still open; do not close them with the first. Bonsai has no score on the clean Defeater bank. J-5587 wants about 200 pairs; decide what AUC would be useful before reading it.

## Smaller items

- **p0042 rewrite draft:** did its job. The later DOUBT_SEED question cannot move while the judge is off (audit).
- **currency_reform_spec:** really a memory plan. Idea (importance from consequences) is not disproven; it lacks a definition of "consequence". Its card saying "completed" is wrong. Hand to the memory area.

## One test answering another

| Result | Use it for | Label |
|---|---|---|
| Code-computed fact cut false flags 73 to 2 | Follow Line, Critic, coherence-like judges; check the recall cost each time | inferred |
| Shuffled pairs separate | Entry test for every judge seat | inferred |
| Format parses, does not improve | Followline, record_built, prompt_writer, Bonsai schema failures | inferred (Bonsai untested) |
| Constant "no" scores 19/20 | All banks and J-5033 | verified |
| Item-removed control (Smoke-Root) | Any "he used it" claim from a prompt change | verified result, inferred carry-over |
| 12-10 sampler change | First person, repetition, train length reads | suspect, not proven |

## What is knowable now, and what takes time

**Now, no model calls:** void-bank marks; which live prompts fail on parse, timeout or budget; sampler values per period; whether seat shadow needs a ruling before the switch (it does not by D-0876, per audit, **inferred**).

**Du-down or model-call window:** A/A noise floor; the four-cell wording and sampler replay; clean-bank runs; J-5033 judged on error overlap; label-present/absent test.

**Weeks of data:** surprisal prior pairs; natural failures to build a live-form Critic bank; human-turn rows for J-6241.

**Founder calls:** whether any founder-labelled slice is wanted; whether most prompt wording is accepted as design choice without a test; whether genuineness verdicts stay observer-only.

## Questions for future sessions

1. For each judge seat: what outside fact or consequence could ever show it wrong? If none, should it gate anything?
2. Should the judge plans share one "judge entry test" document (constant baseline, shuffled, planted, interval, labeller)?
3. What size of behaviour change counts, given the A/A floor?
4. Which five prompts matter most?

## Thin evidence

- "I" against "you" in prompts for language models: none found.
- Per-prompt seating of small local models: none found.
- Self-feeding loops over weeks in one agent: agent-loop work only, no direct study found.
- Source and confidence labels, activation steering, surprisal calibration, metacognition measures: not searched.
- Most cited papers are recent preprints, several seen only in search results.
- Missing from the first draft: a human ceiling for each judge question, a held-out set, live base rates and the cost of each kind of error (inferred).

## Checked (2026-12-20, second pass)

**Opened and matching:** 2605.29800, 2612.11523, 2606.09410, 2406.01297, 2310.01798, 2511.21140 (first 100k), 2408.02442, 2411.15594, 2404.18796, 2309.03409, 2305.03495, Zheng et al. (ACL Anthology), JuICE (first 100k), 2501.10970, 2511.18284, 2602.04903, 2601.22025 (pages 1-10, 20). Abstract pages were read through a summarising fetch.

**Not opened:** the position-bias study, 2404.09696, CheckEval, TICK, the routing papers, the wording-instability, sampler-guide and loop papers, Format Tax, prediction-powered inference. The self-talk replication page (PubMed) would not load. The web search allowance was used up, so no new searches: provenance labels, surprisal calibration and meta-d' remain unsearched.

**Our side:** findings and label files re-read as listed in the recommendations file. **Changed:** judge results that work (F-7241, F-7264), "dead ends" softened, the alt-test requirement, the correction claim, the 400-600 figure, sampler logging, deed vote, steering, and the Bonsai verdict.

**Still unchecked:** everything needing a model run; [memory] items.
