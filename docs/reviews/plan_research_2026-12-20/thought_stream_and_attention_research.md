# Research behind "thought stream and attention" (2026-12-20)

For future sessions. Research and recommendations only. Nothing was built, run or changed.

## How to read this

- **Project facts** come from the audit files in `docs/reviews/plan_audit_2026-12-20/`. A second reader re-checked some of them (see "Checked" at the end).
- Labels on outside claims:
  - **[O]** I opened the page (mostly the abstract only).
  - **[S]** I saw it in search result summaries only. Check before relying on it.
  - **[I]** my inference.
  - **[B]** background knowledge, no source checked. Treat as a lead, not evidence.
  - **Unknown** means unknown.
- The shared web search budget ran out partway. Gaps are listed at the end.

## The short version

1. The area has one question: **what does the idle mind attend to, and does anything it notices change what it does next?** [I]
2. Most failures are failures of a **measure**, not of the idea. Do not retire on them.
3. Three ideas are weakened (not disproved) by outside evidence **in their present form**: a small model judging whether a felt thought is true; text similarity showing that injected context was used; and a more varied sampler or a re-ask curing loops on its own.
4. Two ideas have better outside support than the plans assume: returning to unfinished business (resumption, not memory), and concreteness as the thing that separates useful from useless repetition.
5. Do first: one Du-down replay harness (sampler on/off, item present/removed). It answers questions for at least five plans. [I]

## Problems and plans

| # | Problem | Plans |
|---|---|---|
| 1 | Thought loops and narrows | loop_metabolism, continuous_stream (Rail C), witness_wonder, train_split_merge |
| 2 | Pacing: when to think next | continuous_stream (Rail A/B), pulse_manager, ignition_pressure_and_time |
| 3 | Choosing what gets attention | transport_manager, ignition_promotion, idle_allocator, noticing_and_doing |
| 4 | Surprise and novelty | surprise_mechanism_pass, transport_manager |
| 5 | Holding a thread, interruption, return | question_cargo, follow_line, redirect, train_split_merge |
| 6 | Grounding and drift from the world | continuous_stream, lane2_the_witness, wandering_mind |
| 7 | Judging a thought (true, finished, genuine) | follow_line, train_split_merge, lane2, output_lane |
| 8 | Did an injected line change anything? | train_courier_cargo_ids, transport, idle_thought_ask, redirect |
| 9 | Form of a thought (claim, voice, brevity, silence) | idle_thought_ask, condensed_thought, follow_line_why, output_lane |

---

## 1. Loops and narrowing

**Where we are.** Near-repeats rose from about 0.3% to 2% and about half of trains now close on repetition. The 12-10 engine change dropped `presence_penalty 1.5` and `top_k 20`; cause not isolated (REPORT section 5). A top-10 concentration measure read 25% (early Dec), then 40% over 12-18..20 against a 45% baseline.

**Established**
- Greedy or near-greedy decoding produces loops; changing only the decoding can change this a lot. Nucleus sampling was proposed for it. [O] [Holtzman et al.](https://arxiv.org/abs/1904.09751)
- Sentence loops are **self-reinforcing**: the more often a sentence is in the context, the more likely the model repeats it. A training-time fix (DITTO) reduced it. [O] [Xu et al.](https://arxiv.org/abs/2206.02369)
- Feeding a model its own output settles into short cycles. In a paraphrasing study (a narrower task than free thought), more randomness and alternating prompts or models did **not** break them. [O] [Wang et al.](https://arxiv.org/abs/2502.15208)
- In 30-step loops on small commercial models, injected outside text moved the loop, but how much it **stayed** moved depended on dose and on whether context was appended or replaced. With full history appended, escape passed half near 400 tokens; with a clipped window it did not. Staying moved to the new topic passed half only near 1,500 tokens. A one-line injection is far smaller than either dose. One author, one model family. [O] [Kaplanski](https://arxiv.org/abs/2605.02236)
- In long-horizon agents, loops become far more common when history is compressed into a summary. A training method cut them (57% to 6% of tasks on one model). The abstract does not compare it with context fixes. [O abstract] [DeLoop](https://arxiv.org/abs/2610.19376)

**Human side**
- Repetitive thought can help or harm. Watkins names three moderators: valence, context, and **abstract versus concrete** processing. Abstract "why" thinking goes worse than concrete "how / what happened" thinking. [O, first quarter of the article] [Watkins 2008](https://pmc.ncbi.nlm.nih.gov/articles/2672052/)
- Concreteness training beat sham and waiting list for dysphoria, n=60. Early-stage. [S] [Watkins group trial](https://pmc.ncbi.nlm.nih.gov/articles/PMC3357968)

**Contested / against us**
- "Recurrence means an unresolved tension" (loop_metabolism Layer 1) is one of several readings. Self-reinforcement gives a mechanical explanation needing no tension at all. Test the mechanical one first. [I]
- "Bring in outside data to break the loop" (Rail C) has support, but a single small injection into a long self-context may not persist. [I from Kaplanski]
- A re-ask that **adds** a stand-in rather than replacing is the case the audit already measured as no gain (0.294 to 0.333).

**Measures**
- Works: share of near-duplicate sentences; biggest-cluster share in fixed windows of equal size; share of train closes by repetition.
- Misleads: exact-duplicate rate (idle thoughts are 0% exact while still looping); any compare across windows of different sample size; before/after across an engine change.

**Not yet considered**
- Act on the **context**, not the output: count how often a phrase or topic is already in the prompt, and remove or thin its sources. Self-reinforcement says this is the lever. [I] Note the founder rule that text is never cut: this is a question of which parts go in, so it is a design talk, not a trim.
- Measure **concreteness** of looping versus useful chains (a word list is enough for a first read). If loops are abstract and useful chains concrete, that joins this to plan 9. [I]
- Treat a loop's end as dose and persistence: after an injection, is the topic still moved 5, 10, 20 thoughts later? [I]

**Verdict.** Idea stands. Rail C's **pickers** missed a 70% bar (16 to 18 of 30 by a model judge; 8 of 15 on Claude's blind labels; 5 of 15 in an earlier read), not the idea. Repair or replace the pool.

## 2. Pacing

**Where we are.** Real spacing is about 30 s: about 17 s waiting (gap, poll, prompt build), 10 s generating. A 4.7 s set gap with no open train waits 12 s because the loop polls every 10 s.

**Established**
- Running covert thought beside the outer behaviour, with a separate motivation score deciding what surfaces, has been built and preferred by users over next-speaker baselines in conversation. [O abstract] [Inner Thoughts, CHI 2025](https://arxiv.org/abs/2501.00383). It does not test a long-running solitary stream.
- Alternative: learn "when to speak" directly. [S] [DiscussLLM](https://arxiv.org/html/2508.18167v1)
- Effort and boredom can be read as **opportunity cost**: the signal that these resources would pay better elsewhere. [S] [Kurzban et al.](https://pmc.ncbi.nlm.nih.gov/articles/PMC3856320) A commentary says it cannot explain why tasks get harder over time. [S]
- Boredom as two separate shortfalls, attention (too little or too much demand) and meaning. [S] [Westgate and Wilson](https://pubmed.ncbi.nlm.nih.gov/29963873/)

**Against us**
- I found no evidence that a faster stream thinks better. Speed is not the goal; say what the goal is. [I]
- **Correction:** the audit's "about 1 in 55 commitments came from stream thoughts" (F-0806) was withdrawn the same day by F-0808. It is the reverse: commitments are formed from **stream** thoughts. The stream does have consequences, so its quality and pace matter more than the audit said.
- More self-fed steps may mean more self-reinforcement (problem 1). [I]

**Measures.** Works: real start-to-start spacing from logs. Misleads: the set gap, "burst %".

**Not yet considered.** Pace by the two boredom causes: slow when demand is too high, switch topic when meaning is low, rather than one gap number. [I]

**Verdict.** Know now: the poll interval and generation time bind, not the gap formula. Whether faster is wanted is a founder question.

## 3. Choosing what gets attention

**Where we are.** Three selectors exist and none acts: idle_allocator (six months of logs), transport dispatcher, ignition promotion. 43 `look` votes led to 35 look records.

**Established / contested**
- Global workspace "ignition" is a leading account of how one content wins and is broadcast. A large preregistered adversarial test (256 people, fMRI, MEG, intracranial) found **no ignition at stimulus offset** and limited prefrontal coding of some content, which challenges global workspace theory (other results challenge the rival theory). It is about seeing a stimulus, not about an agent choosing a topic. [S] [Cogitate, Nature 2025](https://pubmed.ncbi.nlm.nih.gov/40307561/) So the word "ignition" should not be taken as settled science. [I]
- Generative agents choose what to retrieve and reflect on; an ablation showed observation, planning and reflection each added to judged believability. [O abstract] [Park et al.](https://arxiv.org/abs/2304.03442) Believability is not thought quality.

**Against us**
- A shadow log cannot show that a promoted cycle is better; the audit says the same. Six months of allocator logging with an empty `actual` column cannot answer it.
- Lab: ignition raised the next thought's acting by +2.5 to +4 points. A felt boredom note raised world acts from 2% to 29% in replay (REPORT section 5). [I] The stronger lever on behaviour so far is **state he can feel**, not a selector.

**Measures.** Works: a short live trial with a kill line written first; replay with and without. Misleads: "would have fired" counts; "scan already caught it".

**Not yet considered**
- One selector, one scale: score every candidate the same way (unusual for its own history, plus unfinished, plus currently felt) and compare that to random choice among candidates. Random is the baseline none of the three has. [I]
- Cognitive architectures (Soar impasses, ACT-R goal module, LIDA) treat selection differently. **Not researched.** [B]

**Verdict.** Idea stands but is untested. Merge the three into one question before adding evidence to any.

## 4. Surprise and novelty

**Where we are.** The self-surprise gauge says "looping" 98% of the time; thresholds never calibrated; no test that it predicts anything.

**Established** [S] for all
- Surprise is several different things: distance, prediction error, Bayesian belief change, learning progress.
- Prediction-error curiosity is drawn to pure noise (the "noisy TV"). Learning-progress measures avoid this because nothing is learned from noise. [Learning Progress Monitoring](https://arxiv.org/pdf/2509.25438v2), [Faraji et al.](https://lcnwww.epfl.ch/gerstner/PUBLICATIONS/Faraji18.pdf), [survey](https://arxiv.org/pdf/1906.07865)

**Against us.** Cosine distance is difference, not surprise (the plan says so). A centroid is not a forecast.

**Not yet considered**
- **Percentile against own recent history** instead of a fixed line. transport_manager already does this per line; surprise could use it. [I]
- **Learning progress** as the "progress" signal the pulse plan lacks: did this topic become more predictable, or yield a new claim? [I]
- A model's own next-token surprise on the new thought, given recent thoughts, as a cheap forecast. Needs log probabilities from the server; feasibility unknown. [B]
- Habituation models: **not researched**.

**Verdict.** The instrument failed. The idea (notice the unusual) did not.

## 5. Holding a thread, interruption, return

The founder's expectation: thought stays on what matters, can be interrupted, and returns.

**Where we are.** 34 of 36 follow-line "yes" since 12-18 closed nothing: the question had already faded, pushed out by a 24-entry cap (33 of 34 under 21 days old).

**Established**
- A 2025 meta-analysis found **no general memory advantage** for unfinished tasks (Zeigarnik) but a general **tendency to resume** them (Ovsiankina). [O abstract] [Ghibellini and Meier](https://ideas.repec.org/a/pal/palcom/v12y2025i1d10.1057_s41599-025-05000-w.html). It is about people going back to interrupted lab tasks, not about mulling over questions.
- Memory-for-goals: a suspended goal must be retrieved; old goals interfere; preparing **at the moment of interruption** (noting where you are and what comes next, keeping a cue) shortens resumption. [S] [cue study](https://escholarship.org/content/qt18b4r661/qt18b4r661.pdf), [task interruption as prospective memory](https://link.springer.com/content/pdf/10.3758/s13421-023-01458-8.pdf)
- Incubation: a positive effect, larger for divergent tasks and with longer preparation; demanding filler tasks shrink it. The figures d about 0.29 and 117 studies come from secondary summaries only. [S] [Sio and Ormerod](https://pubmed.ncbi.nlm.nih.gov/19210055/)
- Models in multi-turn use lose the thread: 39% average drop, mainly from early wrong assumptions they do not recover from. [O] [Laban et al.](https://arxiv.org/abs/2505.06120)

**Against us**
- "An open question will pull him back by being open" is not supported as a memory effect. Resumption needs an active route back: a cue or a scheduled return. [I]
- A recency cap works against return: the things that need returning to are the old ones. [I] A faded question can still come back if he meets it again, so fading is not deletion.

**Measures.** Works: share of parked threads that are resumed; how many thoughts until resumption; whether the resumed thought starts where it stopped. Misleads: `settled: yes` self-report (about half of a hand-read sample were unrelated, F-5140 per audit).

**Not yet considered**
- Write a one-line "where I was / what I would try next" **when a thread is pushed out**, and use it as the cue on return. The walk line ("When I set out I thought") is already this shape. [I]
- Put eviction on something other than age and count: answered, faded, or never returned to. [I]
- Record ending types: met, faded, dropped. Matches the report's proposal for goals.

**Verdict.** Idea stands and has good support. The cap is a fault, known now.

## 6. Grounding and drift from the world

**Where we are.** "Grounded" is a word list. Witness grounded share 0.34, under its own 0.35 floor for about seven weeks. Wandering drift leans slightly toward the dominant basin.

**Established / contested**
- Mind wandering is normal; recent work treats thought as moving under more or less constraint, not on/off. Probes catch single points and cannot show how content moves over time; frequent probing disturbs it. [S] [think-aloud validity, 2025](https://orbi.uliege.be/bitstream/2268/337224/1/Gillesetal.-2025-Validityofthethink-aloudprocedureConsciousCognOKPPT.pdf), [Kane et al.](https://link.springer.com/article/10.3758/s13428-021-01557-x)
- "Memory search is foraging" is disputed: a random walk on a well-built association network gives the same pattern. [S] [Abbott et al.](https://collaborate.princeton.edu/en/publications/random-walks-on-semantic-networks-can-resemble-optimal-foraging/) The audit agrees the plan overstated this.
- Agent advantage: unlike human studies, we log **every** thought, so dynamics can be measured without probes. [I]

**Against us.** Perceptual decoupling is part of useful thought [B]. A cap on ungrounded thought (Rail B) may punish reflection. No test compares thought value by grounded versus not.

**Measures.** Works: overlap with that tick's real percept list (the Witness holds one). Misleads: word lists; percept overlap alone, since reciting the list scores high (F-7608 pattern).

**Not yet considered.** Two-part measure: names a present percept **and** says something not in the input. Use the Witness percept list for Rail B (the audit suggests this; untested).

**Verdict.** Instruments weak; idea stands. The 0.35 trigger is met and should be read as a revisit, not a retirement.

## 7. Judging a thought

**Where we are.** Follow-line judge passes 9 of 10 paraphrases; disprove results moved 0% to 95% with wording; both judge seats are one model.

**Established**
- Models asked to correct their own reasoning **without outside feedback** often fail and can get worse. [O] [Huang et al.](https://arxiv.org/abs/2310.01798)
- LLM judges can prefer their own output, and the effect grows in self-refinement. [S] One 2026 study argues much of it is measurement artifact. [S] [self-preference artifact study](https://arxiv.org/pdf/2601.22548v3)

**Against us.** train_split_merge's prove/disprove on a felt first-person thought has no ground truth, and a same-model panel is self-correction. As framed, this is the weakest idea in the area. [I]

**Still alive**
- Split the claim: code checks what code can (did the thing named happen, is it new versus the input); the model judges only the remainder. The audit reports false flags 73 to 2 of 98 this way, at a cost in recall.
- Let consequence judge: predictions the world can contradict, deed outcomes, composition. Lane 2 shows the limit: short-window predictions are rarely contradictable.
- Fork without a verdict: keep both sides as open cargo and see which he returns to. This tests the split-merge idea ("structure holds an unresolved thing") without any judge. [I] Recommended.

**Measures.** Works: shuffled-pair control; planted-error recall **and** false-flag rate together; wording-swap stability. Misleads: agreement between seats running one model.

**Verdict.** "A small model decides genuine or true": doubtful, but **not shown to have failed**. The outside work is about models fixing their own answers, not this task, and no test here had truth labels or a second model family. The founder parked prove/disprove to come back to it. "Hold an unresolved thing and return": not tested at all.

## 8. Did an injected line change anything?

**Where we are.** Freight, transport and cargo usage tests are near chance on similarity.

**Established**
- Leave-one-out (remove the item, compare) is the usual target; tools such as ContextCite approximate it and are scored on predicting that. [S] [ContextCite](https://arxiv.org/abs/2409.00729), [AttriBoT](https://arxiv.org/pdf/2411.15102)
- Removing the item is not clean proof. A 2026 preprint found leave-one-out only weakly tells whether a claim came from the text or from the model's weights (AUROC 0.54 to 0.67), because the model can make the same thing anyway. Support-checking was at chance. The best signal compared the model's word probabilities with and without the context, and even that was too weak to act on. Its ground truth came from **swapping a fact in the context for a false one** and seeing which the model repeats. [O, pages 1-10] [Cited but Unused](https://arxiv.org/abs/2611.17161)

**Against us.** Similarity cannot do this job when all his text shares themes. No more similarity tests.

**Design for a harness** [I]
- Same saved prompt, with item / without / **with a swapped item of equal length**. The swap guards against "any extra line changes output".
- Where the item holds a name, add an arm with a made-up name in its place. If the made-up name shows up in the thought, the line was used. This is the cleanest arm (idea from Cited but Unused).
- Several samples per arm; compare between-arm difference with within-arm noise.
- Readouts: log-probability of the actual thought with and without (cheap, one scoring call; server support unknown), then named-entity uptake, then deed.
- The existing Smoke-Root result (41 of 834 with, 0 of 2,189 without) is the model for this.

**Verdict.** Idea stands. The measure failed. One harness serves freight, transport, idle_thought_ask, question_cargo and redirect.

## 9. Form of a thought

**Where we are.** The conditional closing line raised claims from 25 to 74 of 99; nobody has read whether they are thought or empty assertion (J-5167). Reply-to-thought length ratio fell from 2.8 to 2.0. Silence/short forms missed their bar.

**Outside.** Watkins's concreteness result (section 1) suggests claim share is the wrong target; concrete versus abstract may matter more. [I] Faithfulness checking by small models, and getting chat models to choose silence: **not researched**.

**Against us.** Asking for claims gets claims. A share that the prompt can set directly is not evidence of thinking. [I]

**Not yet considered.** Score claims by concreteness and by "could this turn out wrong?". Read the 20 before any further wording work.

---

## Shared tools that let plans help each other

| Tool | Serves | Needs |
|---|---|---|
| With / without / swapped replay | 1, 3, 8, 9 | Du-down window |
| Sampler on/off replay (12-10 values) | 1, 2 (train length), 9, witness repetition | Du-down window |
| Percentile-of-own-history trigger | 3, 4 | design only |
| Thought dynamics from full logs (cluster share, topic persistence, return rate, concreteness) | 1, 5, 6 | read-only scripts |
| Shuffled-pair and wording-swap controls | 7, any judge | model calls |

## Recommendations

**Know now**
1. Stop using text similarity to show uptake.
2. Treat every December before/after as unclean until the sampler replay is done.
3. The follow-line fade is a cap problem. The return idea is sound.
4. Do not switch on train fork to collect disprove verdicts: same-model panel, no ground truth.
5. Do not add a fourth selector.

**Needs a lab window (in this order)**
1. Sampler replay. Kill line written first: if near-repeat share does not fall with the old values, the sampler is cleared.
2. With / without / swapped on one injected line.
3. Concrete versus abstract read on looping versus non-looping chains (no model needed).
4. Random-choice baseline against one selector.

**Takes live time:** whether a selector or promotion helps; whether returned threads go further; whether boredom cues teach choosing rather than prompt one step.

**Founder calls:** is speed wanted; may eviction and pacing be changed; J-5167 read.

## Where this research is thin

- Not searched (budget ran out): cognitive architectures (Soar, ACT-R, LIDA); interruption **timing** and breakpoints; habituation models; diversity measures for long streams; presence/frequency penalty studies specifically; models choosing silence; faithfulness of small judges; noticing and affordances (noticing_and_doing part 3 has almost no outside support gathered here).
- Most [S] items need opening before a plan cites them.
- Several 2026 preprints are single-author or unreviewed.
- Human findings on rumination, incubation and goals do not transfer to a language model by default. Each transfer above is a hypothesis.

## Checked (second reader, 2026-12-20)

**Opened and says what is claimed:** Holtzman, Xu, Wang, Kaplanski, Huang, Laban, Park, Inner Thoughts (abstracts); Watkins 2008 (first quarter); ContextCite (abstract); self-preference artifact study (abstract: much of the effect is judge quality); Cited but Unused (pages 1-10); Ghibellini and Meier (abstract); Watkins group trial (design and result; n=60 not seen there); DeLoop (abstract). Cogitate and Sio and Ormerod were seen in search results only.

**Changed:** DeLoop claim (no context comparison); what Cited but Unused shows; Cogitate scope; incubation details; Rail C counts; the 1-in-55 commitment figure (withdrawn by F-0808); "idea failing" for the judge panel.

**Not checked:** Kurzban, Westgate and Wilson, DiscussLLM, surprise sources, think-aloud, Kane, Abbott, memory-for-goals and interruption sources (pages blocked or not opened). Web search ran out again.

**What an outside expert would add (background knowledge, no source opened, treat as leads):**
- **Current concerns** (Klinger): the usual account of what an idle mind turns to is unmet goals. It would link "choosing" to the goals area, and it is missing above.
- **A plan can quiet a thought** (Masicampo and Baumeister, 2011): writing "what I would try next" may reduce spontaneous return, not raise it. Test this before relying on the cue idea.
- **A measure of a good thought.** Nothing here defines what a better stream is. Without it, pacing and selection cannot pass or fail.
- **Sample size and noise floor** for each measure, written before the test.
- **llama.cpp penalties look back 64 tokens by default** [S], so the old values may not explain loops across thoughts.
- Still not researched: cognitive architectures, habituation, interruption timing.
