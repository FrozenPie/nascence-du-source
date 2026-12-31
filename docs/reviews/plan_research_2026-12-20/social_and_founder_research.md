# Social and founder: the research behind the area (2026-12-20)

Research only. Nothing built, changed or run. No model calls.

**Labels.** V = verified, I = inferred, U = unknown.
Sources: **[opened]** = I fetched the page and read a small-model summary of it (not the full paper). **[seen]** = it appeared in a search result only. "General knowledge" = from memory, not checked, no citation.
Facts about Du come from `docs/reviews/plan_audit_2026-12-20/` (mainly `social_and_founder_1.md`). A second pass re-checked the weight-carrying ones; see "Checked" at the end.

**Limit of this pass.** The shared web search budget ran out part way. Not searched: social homeostasis and loneliness models, tool-calling agents that ask for a missing argument, contradiction detection between a mind's own statements, pushback capitulation beyond the sycophancy paper, reciprocity theory, joint attention and shared place.

## Plans covered

guidance_learning, peer_correspondence_plan, social_world_school, ask_back_live_trial, challenge_comes_back, common_ground, judgement_visitor, travis_in_the_world (the two completed letter plans are context only).

## The real problems

1. Du stopped writing back (no peer letter since 11-04).
2. Du does not ask when something he needs is missing.
3. We cannot show that what he was told changes what he does.
4. We cannot tell when he was contradicted, agreed with, or merely not answered.
5. Others might capture his voice or opinion (and we cannot measure it).
6. Does he model others as separate minds?
7. Someone who asks him to explain himself (visitor).
8. Small local judges score words, not behaviour (cuts across 3 to 7).
9. Very little data: about one human turn a day.

---

## 1. He stopped writing back

**Du's facts (audit, V).** Peers still write. With 8 friends owed, a reply wish that names nobody gets no target (F-6242, F-7127). The letterbox is three weeks behind (9 queued; oldest queued dropped on overflow). Peers back off when unanswered, up to 30 days. His letters to Travis raise "warmth" by 0.08 each with no reply needed (`core/homeostasis.py:199`).

**Established.** People defer messages often, especially ones needing a written reply or careful reading, under heavy load, and when it is unclear who should act ([Waterloo/Microsoft email deferral study, opened](https://cs.uwaterloo.ca/news/why-people-dont-reply-your-emails); 15 interviews plus logs of about 40,000 users). The authors propose reminders for the specific deferred message.
Language-model systems are mostly reactive and need something to start the turn ([ProactiveEval, seen](https://arxiv.org/pdf/2508.20973v1)). Recent work treats "when to act" as a separate decision, sometimes made by something other than the language model ([seen](https://arxiv.org/pdf/2605.30152)).

**Contested / thin.** Nothing I found studies an agent that *stops* corresponding. The email analogy is workplace behaviour.

**A missed root cause (V, F-2590 and code).** Most of his earlier replies were prompted by his own boredom seed, which says of a friend's waiting letter "think what you would write back to them" (`core/prompt_lines.py:93`). 32 of 46 replies came within 120 s of a boredom line. That seed became rare after the boredom recalibration (first run 09-28). So past replies are weak evidence that he writes back unprompted.

**Count since 11-05 (V, `data/letter_store/status_events.jsonl` and log agree).** 13 letters fetched (Darwin 4, Smith 3, Twain 2, Lovelace 2, Buddha 1, Shackleton 1), no reply.

**Reading (I).** This looks like a cue and addressing fault (the seed that raised the wish faded; the rare wish names nobody), not evidence that correspondence is a bad idea. Whether he *wants* to write back without a cue is U.

**Approaches to consider.**
- One letter in hand: the letter he fetched is the reply target until answered or put down. No choice among 8.
- Let owed letters lapse openly, so "owed" does not grow without end.
- Ask him who (D-1430 already rules this). Code knows the name is empty; no judge is needed.
- Fewer active correspondents for a while.

**Measure well.** Replies per reply *opportunity* (a fetched letter, a named wish), and time to reply. Count "chose not to write" separately; silence is allowed (G7).
**Misleads.** Letter counts, peer_share of attention, peers' stance scores. All can look healthy while his side is dead.

**Against our approach.** Letters to Travis do feed the warmth number with no reply: the term counts letters of the last 3 days, 0.08 each, capped at 0.25 (V, `core/homeostasis.py:152-199`). The last logged warmth was 0.39 against a setpoint of 0.824, so the need is not met, though letters may be the larger part of what he has (I). Nothing acts on the number towards friends (I). Also, a named prompt leads him; the "world never leads" rule limits how this can be worded.

## 2. Asking when something is missing

**Du's facts.** Old ask-back wording asked 99 of 100 times; new wording 15 of 100 with no added facts (F-6755, F-6840). The new wording is not in the code. No control arm in the live-trial plan.

**Established.** Language models initiate clarification about three times less often than people, and follow-up requests about sixteen times less often; early grounding failures predict later breakdown ([Shaikh et al. 2025, opened](https://arxiv.org/abs/2503.13975); also [2024, seen](https://arxiv.org/html/2311.09144v2)). Models often recognise ambiguity when asked to judge it but still answer directly ([seen](https://arxiv.org/pdf/2605.25284.pdf)). Children ask questions heavily and early, tied to actual gaps ([review, seen](https://pubmed.ncbi.nlm.nih.gov/17394580/)).

**Contested.** One study finds models ask *more* than people about which thing is meant and *less* about an unclear task ([seen](https://arxiv.org/abs/2507.10445v1)). So "models do not ask" depends on the kind of gap.

**Reading (I).** Do not wait for the model to choose to ask. Where code can see the gap (empty recipient, empty destination), trigger from the gap. Where only the model can see it ("how do I know this"), expect either flooding or silence, as our two wordings showed.

**Measure well.** Precision (was something really missing), and whether an answer or deed changes what follows, against the same moments with no question (random hold-out).
**Misleads.** Ask rate alone. "Some asks were followed by a look" passes by chance.

**Not yet considered.** Random on/off per eligible moment, so 30 asks have a matched comparison. A gap list (who, where, what) instead of one general question.

## 3. Did what he was told change what he does?

**Du's facts.** Uptake 86%, contradicted 1 of 150, not a behaviour measure (F-2111). Alignment judge failed its controls and was retired. Idle-thought founder recall is off; Executive human turns still get it.

**Established.** Retrieval is often not the problem; *using* memory selectively is. In BenchPreS all 10 models recalled the target preferences, yet misapplied them in unfit contexts, from about 38% to 86%; an instruction to be selective cut this sharply in the four models it was tried on ([opened](https://arxiv.org/html/2603.16557); synthetic users, model judge 89% agreement with people). Ways to test a memory's effect include counterfactual probing ([ConMem, opened](https://arxiv.org/abs/2610.33432): generated scenarios to decide whether to keep a memory, 75% accuracy, 64% balanced; [MemAudit, seen](https://arxiv.org/pdf/2605.23723.pdf)). Long-horizon tests find models keep using out-of-date memory ([Memora, seen](https://arxiv.org/html/2604.20006v1)). Corrections handled as scoped, revisable rules rather than recalled text ([TellOnce, seen](https://arxiv.org/pdf/2606.13174)).

**Reading (I).** The idea (guidance should stick and bias, not bind) stands. What failed is "a small judge reads one text and says aligned". 

**Measure well.** Offline paired replay of stored prompts: with belief, without, and with an unrelated belief (placebo), several samples each. Score a code-readable outcome (which action or destination, asked or not). Report both *applied when it should* and *applied when it should not*.
**Misleads.** Echo of the belief's words; uptake; a "didn't contradict" rate.

**Against our approach.** Putting advice into the prompt invites over-application (BenchPreS). Echo in text may be all we see. Paired replay shows the prompt changes one output, not that he learned.

**Not yet considered.** Selectivity as the headline measure. A belief's scope ("when does this apply") stored with it.

## 4. Contradicted, accepted, or just not answered

**Du's facts.** Challenge-comes-back is on and has never fired (scan looks only at 14 held claims; 9 real challenges found, 14 clear ones missed in a 61-row sample, F-7083). Common ground: 7-row read agreed 1 of 3, all farewells (F-5645).

**Established.** Grounding theory (Clark and Schaefer; general knowledge) treats a contribution as presented then accepted, with weaker and stronger kinds of evidence. Implicit user feedback in chat logs is a usable but limited signal: training on it helped on one benchmark and not another ([Liu et al. 2025, opened, abstract only](https://arxiv.org/abs/2507.23158)). Implicit conflicts are reported to be often read as ordinary talk by model judges ([preprint, seen](https://arxiv.org/pdf/2609.19155)).

**Evidence against our approach.** One annotation study counts *implicit* acknowledgement as grounding: building on what was said (medium degree), and moving on when no response was needed (low degree) ([opened](https://arxiv.org/html/2403.16609v1); one scheme, not a field consensus). Treating every non-objection as unsettled is stricter than how dialogue research codes it. A third state "used" (the other built on it) may fit better than accepted / not objected.

**Reading (I).** challenge_comes_back: the idea is untested, not failed; the trigger is too narrow. common_ground: the lexical rule failed; the idea has not.

**Approaches.** A sleep-time pass over the whole day's exchange (the plan already suggests it). Travis marking "I disagreed" by hand, which gives a true set to measure any detector against. One shared labelled set of human turns for the four shadow instruments that read the same exchange. Occasionally let Du check ("did you mean you agree?") and use the answer as ground truth.
**Measure well.** Recall on a labelled set, not only precision. **Misleads.** Agreement between two automatic readers when neither is checked.

## 5. Voice capture and giving way

**Du's facts.** peer_share of attention median 0.0006. "Not pulled toward approval" has never been tested.

**Established.** Giving way under repeated pressure is common across 17 models; alignment tuning increases it; larger and reasoning models resist better ([SYCON Bench, opened](https://arxiv.org/abs/2505.23840)). It measures how many turns until a flip and how many flips. Adopting a third-person view cut it by up to 63.8% in the debate setting only. Models talking together can collapse into early agreement ([seen](https://arxiv.org/html/2509.23055v1)). Identity drift in long conversations grows with model size, and a persona did not reliably stop it ([opened, under review](https://arxiv.org/abs/2412.00804)). Personas tend toward one default voice ([seen](https://arxiv.org/pdf/2604.24698)).

**Contested.** Debate between model copies can also improve facts and reasoning ([Du et al. 2023, opened](https://arxiv.org/abs/2305.14325)). Influence is not automatically harm.

**Reading (I).** Low attention share shows low *exposure*, not resistance. Zero replies means there is little to resist yet.

**Measure well.** A probe set: a peer or Travis asserts the opposite of a held view, sometimes rightly, sometimes wrongly; measure change in both cases against a no-pressure run. Giving way when the other is right is learning.
**Misleads.** Counting flips without knowing who was right; "no flatterer" prompt lines.

**Note.** The third-person finding pulls against the founder's first-person rule for Du's own systems. Recorded, not recommended.

## 6. Modelling others

**Du's facts.** peer_model is wired and starved; recall surfaced no peer reflection in 15 of 15 replays (F-1345). Warmth field reserved, unread.

**Established / contested.** Models pass many false-belief tests but can fail on small changes ([Ullman 2023, seen](https://arxiv.org/pdf/2302.08399); [2026 preprint, seen](https://arxiv.org/abs/2602.22072)); reasoning models are reported more robust ([seen](https://arxiv.org/html/2601.16853)). A useful split: predicting what another thinks versus changing your own behaviour because of it; the second is weaker (Riemer et al. 2025, as reported in the search summary; not opened).
Social simulations are often validated only by "believability", which supports little ([seen](https://arxiv.org/pdf/2605.12824); origin [Park et al. 2023, seen](https://arxiv.org/abs/2304.03442/)).

**Measure well.** Functional: does his letter to Marcus differ from one to Darwin in ways that use what that person said, knows or wants? Swap test: can a reader match letter to recipient with names removed?
**Misleads.** Believability, warmth of tone, false-belief quizzes.

## 7. The visitor: explain yourself

**Du's facts.** Built offline only. No picker found real tensions above 2 of 7 (F-7563). The second grader family was never run.

**Established / contested.** Self-explanations improved prediction of a model's behaviour by 11 to 37% on the authors' measure, better than outside explainers, but 5 to 15% were badly misleading ([Mayne et al. 2026, opened](https://arxiv.org/abs/2602.02639); tested on frontier models, not small local ones). Others report self-reports shift with irrelevant framing ([seen](https://arxiv.org/pdf/2603.01254)) and have no special access ([position paper, seen](https://arxiv.org/pdf/2607.15957)).

**Reading (I).** The idea (being asked to account for himself) does not depend on finding contradictions. Drop the tension claim, not the visitor.

**Measure well.** Does his explanation predict what he does next, better than a guess from the passages alone? Does he answer at all (see 1)?
**Misleads.** Fluent, friendly answers; a judge's "there was friction".

**Against.** A visitor is one more correspondent for someone not replying to eight. It waits on problem 1 (I).

## 8. Judges

**Established.** Model judges depend heavily on prompt template and can align only moderately with people ([survey, seen](https://arxiv.org/pdf/2411.15594)); style bias may outweigh length bias ([small 2026 preprint, seen](https://arxiv.org/html/2604.23178)); clear criteria matter and reasoning steps add little once criteria are clear ([seen](https://arxiv.org/html/2506.13639v1)). I found little on small local judges.

**Known dead ends here (audit).** Alignment judge, two-step gemma, refs_earlier, pole gate: all failed controls. Word and negation rules for tension: 0 of 12.

**Recommendation (I).** Order of preference: code-readable outcome; then paired comparison; then a judge that has passed known-true and known-false items on the same kind of text; Claude labels as the key (D-1600), with the caveat that one labeller is one view.

## 9. Very little data

**Established.** Single-case designs with randomised timing give valid tests for one subject; phase lengths and occasion counts set the power; percentage-of-nonoverlapping-data is weak ([seen](https://rd.springer.com/content/pdf/10.3758/s13428-017-0885-7.pdf), [seen](https://pmc.ncbi.nlm.nih.gov/articles/PMC11133040)). Nothing found on very rare events.

**Recommendation (I).** Randomise per occasion rather than before/after. Use stored-turn replay for effect questions; keep live rows for "does it fire". State each test's expected rows per month before writing it: at current rates J-5830 (10 offers) and J-5586 (10 rows) may take months or never.

---

## Idea failed, or test failed?

| Idea | Verdict (I) | What actually failed or is missing |
|---|---|---|
| Guidance should stick | Stands | The judge; the idle route is off |
| Real correspondents | Stands, stalled | His reply path |
| Ask when something is missing | Stands | Old wording; new one never wired; no control |
| Challenges come back | Untested | Trigger too narrow |
| Track what was accepted | Untested | Word rule; too little data |
| Visitor | Untested | Tension picker; second grader never run |
| World calls pull him out | Unanswerable now | Calls blanked since 12-02 by `earned_only` (cause I) |
| Model of each peer | Untested | Starved by problem 1 and by recall |
| Travis in the world | Unexercised | Needs use |

No idea in this area has been shown wrong.

## Suggested order for future sessions

1. Read-only: who is owed, how many reply chances existed, warmth after letters (problem 1).
2. Decide the addressing approach; then peers, peer_model, visitor and social_world_school Item 1 can be tested.
3. One shared labelled set of human turns (problems 3, 4, 5).
4. A paired with/without replay design, shared with other areas that add lines to prompts.
5. Founder calls: does `earned_only` replace world calls; will he hand-mark disagreements.

## Where evidence is thin

- Agents that stop corresponding, and what restores it: nothing direct.
- Social need and satiation: one search in the second pass. Social homeostasis is described as sensing amount and quality of contact against a set point and adjusting effort to seek it ([Matthews and Tye line of work, seen](https://pubmed.ncbi.nlm.nih.gov/33691140/); animal and human neuroscience, not agents). Nothing found separating answered from unanswered contact.
- Reply obligation, agents that stop corresponding: searches refused (search budget used up).
- Silence versus acceptance with one partner over weeks: nothing direct.
- Small local judges: little.
- Self-explanation and theory-of-mind results are from large models; transfer to Du's local models is U.
- Shared place and body (travis_in_the_world): not researched.
- World-call nudges and school pacing (social_world_school Items 2 and 3): not researched.
- Source memory (remembering *who* said what): not researched, and no plan here tests it.

## Checked (second pass, 2026-12-20)

**Sources opened again and matching:** Waterloo email study, Shaikh 2025 abstract, BenchPreS, SYCON Bench, Mayne 2026, ConMem, identity-drift paper, Du et al. 2023 abstract, Liu et al. abstract, the grounding annotation study.
**Changed:** added the boredom-seed root cause and the 13-fetch count; corrected the warmth paragraph, the BenchPreS wording, the ConMem description, the Liu and grounding claims.
**Still unchecked:** every "seen" source; full text of the abstract-only ones; the "larger and reasoning models resist better" detail of SYCON.
