# Sleep and dream: research behind the area (2026-12-20)

Research only. Nothing here changes a plan, job or flag.

## How to read this

- Plans covered: sleep_dream_redesign, arrival_hook, dream_overhaul, dream_redesign_collision, sleep_as_a_mode, sleep_dream_plan (completed).
- Founder expectation (master_by_idea.md): "Sleep changes what he carries into the next day."
- Facts about Du come from `docs/reviews/plan_audit_2026-12-20/sleep_and_dream_1.md`. The second pass re-checked part of them (see "Checked" at the end).
- Source marks: **[O]** I opened the page (I saw a fetch tool's summary, usually of the abstract, not the full paper). **[S]** seen in search results only. Full list at the end.
- Claim marks: **verified** (checked today, by me or the audit), **inferred**, **unknown**.
- The shared web-search budget ran out part way. Gaps are listed in the last section.

## The problems in one view

| # | Problem | Plans | Idea failed, or test/build short? (inferred) |
|---|---|---|---|
| 1 | No way to tell if a sleep leaves him better off | redesign, plan, mode | Test missing. Idea untested. |
| 2 | Little of the night reaches waking Du | all | Way back is missing. Idea untested. |
| 3 | What should the night pick, from 30k hypotheses (about 98% faded) | arrival_hook, mode | Cosine-as-connection failed (sample of 100 pairs). Surfacing old questions has not. |
| 4 | Dream as recombination that combines or resolves tensions | collision, overhaul | "Resolves" has weak support in the literature too. "Makes new candidates" is untested. |
| 5 | No trusted grader | all | Self-grading is unvalidated (two judges disagree, no ground truth). Outcome grading not tried. |
| 6 | Night thought repeats itself | mode | The rewordings tried did not meet the gate. A night thought with a job has not been tried live. |
| 7 | Night writing mistaken for fact; consolidation damaging memory | redesign, overhaul, arrival | Live risk, not yet measured. |
| 8 | Sleep length growing, slow wake | mode, redesign | Engineering. |
| 9 | Identity revision live without its gates | sleep_dream_plan | Safety gap. |

---

## 1. Does sleep leave him better off?

**Established in humans**
- Sleep helps memory on average. Replay during slow-wave sleep is the leading account (active systems consolidation) [S1][S2].
- Cueing chosen memories during sleep (targeted memory reactivation, TMR) gives a small to moderate benefit: 91 experiments, N=2,004; NREM yes, REM and wake no [S3].

**Contested**
- Whether sleep picks out what will matter later. A 2021 online study found sleep helped memory but telling people of a coming test added nothing [O10]; an earlier study reported the opposite [S26]. This weakens any claim that a night selects by future use on its own.
- Rival account: sleep mainly weakens synapses and prunes (synaptic homeostasis). The direction of change in sleep is still argued; the two may both be true [S1][S2].
- Size of the sleep benefit. One analysis argues publication bias inflates it for motor learning [S4].
- Whether sleep beats quiet wake for problem solving (problem 4).

**How others test it**
- Compare the same material after sleep and after an equal wake interval.
- Within one night: cue half the items, leave half. Each night is its own control. This is the strongest design and the easiest to copy.
- AI agents: run over several days and measure held gains and transfer to new tasks. One 2026 preprint reports both for weight training in an idle period; the abstract gives no numbers [O7].

**Measures that mislead**
- Counts of what the night did (links written, arcs, thoughts). They show activity only.
- Any before/after with no matched control. Sleep length, date and code all moved together here.

**Not yet considered**
- A held-out split inside each night: of the items the night would process, process half at random and leave half. Then compare over 7 days which half gets used, answered or acted on. Arrivals are skipped on naps (verified, `night_arrivals.run`); about 7 night sleeps a week at 10 items each gives roughly 35 items per half per week (inferred). Small effects will need months.
- A within-night hold-out tests being picked for the night, not the night itself. The founder's "with and without the night" needs a second design: switch the night step off on randomly chosen nights and compare the days that follow (single-subject crossover; from training, not checked). Pick one primary measure before starting, and expect treated and held-out items to interfere.
- Score consolidation by whether it helps a later task, not by whether it ran.

## 2. The way from night to day

Audit (verified from code): what reaches waking Du is the dormant waking seed, the dream tail, the carried arc and two closure fragments. Arrival links are read only by off or shadow modules.

**Research**
- Recall of an unsolved matter seems to depend on meeting a fitting cue. A 2025 meta-analysis, as reported on an encyclopedia page, found no memory advantage for unfinished tasks but a general tendency to resume them [S5, opened in the second pass; secondary]. So "unfinished things are remembered better" is a weak base; "offered again, they get picked up" is a better one.
- Making a concrete plan for an unfinished goal reduced its intrusion in 2011 work (from training, not checked; the page cited before does not mention it).
- Generative Agents writes reflections back into the same memory stream that planning retrieves from; removing reflection lowered rated believability [O5]. The measure is believability, not better decisions.

**How to measure carry-over, and the trap**
- If a night item is put in a prompt, he will echo it. Echo is not uptake (inferred).
- Control: inject an equally old, randomly chosen item at the same place and rate. Count only the difference.
- Count a consequence: a question moved by outside evidence, a different choice, an act taken.
- The waking seed (F-4760, 107/107 canaries) proves the pipe works. It does not prove anything changed.

**Recommendation (inferred):** treat "one defined way back, with one defined effect" as a shared requirement for all four dream and sleep plans, not four separate ones. The obvious effect to choose: a surfaced open question gets a next step it did not have.

## 3. What should the night pick?

Audit (verified): 289,744 links in 15 nights; about half of linked pairs do not bear (F-6904); top slots mostly pair a book claim with its own source.

**Established**
- Similarity finds, it does not judge. In human analogy work, surface likeness best predicts what comes to mind and shared structure best predicts what is judged sound; the MAC/FAC model uses a cheap filter then a structural check [S6]. In one study sentence embedding models and chat models both did very badly at spotting analogies between stories [S7].
- Cosine can give arbitrary values depending on regularisation. This is shown for linear models; for deep models the authors only warn of it [O3].
- Literature-based discovery has the same problem as Du: far more candidate links than can be read; ranking is the hard part and evaluation is weak [S8][O8].

**Theory worth borrowing**
- Replay ordered by usefulness: priority = **need** (how likely this comes up again) x **gain** (would the update change what he does) [S9]. It is a model that explains rodent replay data, not a tested recipe for text agents.

**Approaches not considered**
- Rank by need x gain. Need: how often the question's subject has recurred in his days, whether a live goal touches it. Gain: is there a choice or claim whose confidence would move. Both can be computed without a model.
- Exclude a link whose passage is the claim's own source (the audit found this is most of the top slots). Require the match to add something.
- Indirect links (A to B, B to C, so A to C), the classic literature-based discovery move [S8], in place of nearest neighbour.
- Ask what an answer would look like, then search for that, in place of searching for text like the question (from training, not checked).
- Match against what Travis told Du. The audit says guidance beliefs are not a source.
- Show fewer. Ten slots by cosine may be worse than one slot that passed a bears check.

**Test:** blind read of 50 top items from each ranking, plus a random baseline, on "bears / adds something / would change anything". D-1600 lets Claude label; whether "would I want Du to see this" is Travis's call.

## 4. Dreaming: recombination and resolving tension

**What is established**
- Incubation helps a little (effect about 0.36 over 117 studies, strongest for creative problems) [S10].

**Contested**
- Whether sleep adds more than a waking break. Positive: a night's sleep against a day awake, 62% vs 24% solved, though cueing during sleep added nothing over cueing awake [O11]; cueing unsolved puzzles overnight, 32% vs 21% solved, no difference by puzzle type, 57 people [O12]; sleep-onset work [S12][S13]. Negative: a 2018 study (77 people, able to see only medium or large effects) found no gain from sleep or incubation [O13].
- Sleep-onset (N1) creativity results: I saw no independent replication (not a full search).
- Whether dreams have a function at all. Candidates: consolidation, threat rehearsal, guarding against overfitting [S16][S17]. None is settled.
- "Sleep takes the sting out of emotional memories": mixed to weak [S18].

**Evidence against our approach**
- An LLM agent test of the overfitting idea: corrupting the material it learned from nightly never helped; recall fell 76% to 60% at 40% corruption, and wrong details were stored as fact [O1]. The author says the test is unfair to the idea (the model can spot fake text). Single preprint, single setup. It bears on feeding distorted dream material into memory, not on collision scenes kept apart from memory.
- Incubation in humans works on a **stated problem with a checkable solution**. A tension ("I want X, I fear Y") has no solution to check. So the incubation literature supports problem-directed night work more than tension resolution (inferred).
- Audit: poles met 4 true, 26 false, 23 not judged. On 32 lab verdicts the live judge passed 3 and the 26B (the dreamer's own model) 15 (F-7351); only 77 of 159 tensions had two poles. Half the input is not the design. **The idea has not had its test.**

**Approaches not considered**
- Give the dream an open question with a criterion, not only a mood tension. Then "did it help" can be scored.
- Treat the dream as a candidate maker: extract at most one proposal, test it awake, count how many survive. This is how recombination can be judged without judging the dream.
- A same-input control: the same tensions and loose thoughts given to a plain waking prompt with no scene. If the plain arm does as well, the dream form adds nothing to resolution (it may still be wanted as inner life, which is a different claim and should be written as one).
- Replay-like rehearsal of his own failed or surprising deeds (the "gain" term above), a function with better support than symbol play (inferred).

**Recommendation (inferred):** split dream_overhaul and collision into two claims with separate tests: (a) the dream reaches material the day did not; (b) the dream changes a tension. (a) has at most a small positive (dormant contact by cosine: 57% of seeded arcs clear 0.30, but so do 43% of unseeded ones; judge 0/20; F-1826). (b) is unmeasured.

## 5. Grading

- Judges from a language model can agree well with humans on some tasks (GPT-4 over 80% on chat preference) but it varies widely by task and needs checking per task [S19][S20].
- Self-preference and length bias are reported; sizes disagree between studies [S21][S22].
- Models asked to correct their own reasoning with no outside signal often do not improve and can get worse [O4].
- In Du (audit): cosine and arrival similarity overstated. The dreamer's model grades poles-met far more often than the live judge; which is right is unknown. Both met-judge seats are one model, so one voter.

**Use:** behaviour and outside-world signals first; a different model second; hand or Claude labels to check the judge on 30-50 items before trusting it; never the dreamer on its own dream. Report agreement with chance correction, not raw percent. Do not let any grade reach Du as a readout.

## 6. The night thought repeats itself

Audit (verified): 62 of 72 night thoughts open "The"; quiet/silence/dust 40%.

- Repeated model-on-model text settles into short cycles; raising temperature, changing model or varying the prompt did not break it, in a paraphrasing setup [S23]. Free-running generation may differ.
- In people, repetitive thought helps or harms depending mainly on valence, context, and whether it is abstract-evaluative or concrete [O6]. Concrete, about a particular thing, tends to be the helpful kind.
- Inferred: a thought with no object will drift to the model's default. Banning words moves the rut (F-7234 shows a new template after the old one went).

**Recommendation:** keep the idea of night thought (two rewordings plus a control is too few to close prompt work, F-6898); drop word-rate tuning as the main line. Give each night thought a specific object (the pair read of sleep_as_a_mode 3.8) and measure whether the output says something that depends on that object (swap the pair: does the text change in the right way?). The opening-word and topic rates stay as alarms only.

## 7. Night writing taken as fact, and consolidation damage

- People confuse real dreams with events more than made-up ones; memories carry no source tag, origin is inferred [S24, secondary].
- Agents: repeated model rewriting of memory can drop performance below no memory; keeping raw episodes did better [O2]. An append-only store the agent writes to and reads from can lock into a wrong value [O9]. One survey lists injected content being taken as the agent's own experience, as a failure of source tracking [S25]. All recent preprints.
- In Du (verified by audit): `_ground_symbols` sends dream symbols into the frontier as questions, 75 rows plus 438 archived, reading like "how does a possums work". Collision rows carry a misleading `day_residue` tag. The frontier is also the pool night arrivals match against, so dream products feed the next night (inferred loop).

**Good sign:** the raw store is kept and pruning is retired, which matches [O2].

**Recommend checking:** share of frontier and arrival items whose source is dream; whether any waking claim cites dream text with no dream mark; keep night products labelled with source and low confidence (already the project rule).

## 8. Sleep length and wake latency

- Median sleep 27 to 97 minutes by week; 5 of 7 wake delays over 120 s (audit). No plan tracks length; no per-step timer exists.
- No psychology question here (inferred). It is scheduling: time each step, make long steps checkpoint and yield, set a night budget, and let need x gain choose what fits. A longer night is only worth it if problem 1 shows a gain.
- For Travis: the D-0407 delay test now fails on the data.

## 9. Identity revision and its gates

- Audit (verified): the loop is live since 06-22; none of the three planned gates is in force as written; no waiver found. Activity is low (7 revisions).
- [O2] and [O9] are reasons an automatic rewrite of a self-description from the agent's own text needs an outside check and a way back. Neither studies identity directly.
- I found no research on gating identity change (search budget gone). **Thin.**
- Recommend: put it to Travis as its own question (build gates, waive them, or pause the flip). It is not a sleep question.

---

## Across plans (inferred)

- One shared experiment serves problems 1, 2, 3: random hold-out of night items, with a random-item control at delivery, scored on consequences over 7 days.
- The pair reader (bears / does not bear) is the check stage for arrival_hook and the object for sleep_as_a_mode's night thought. It cannot say "against", which limits both.
- F-4760's canary method can show delivery for dreams; it cannot show effect.
- Order: decide the one effect the night should have (Travis); then the way back; then ranking; then dream form. Tuning dream form first has nothing to be scored against.

**Know now:** cosine is not connection; a self-grade alone is not enough; the way back is missing; echo is not uptake.
**Needs time:** whether sleep, dream or surfaced questions change anything. Weeks to months of paired data.

## Where the evidence is thin, and not searched

- LLM agent "sleep" and memory work: recent preprints, mostly unreplicated; I saw abstracts only.
- Human dream function: theory-heavy; I found no meta-analysis on dreaming and performance.
- Identity or self-model change gates: not searched.
- Not searched (budget): idea-generation evaluation in LLMs, single-subject trial design, embedding hubness, forgetting policies. Some pages refused the fetch (listed under Checked).
- Human results come from brains with synapses; carrying them to Du is analogy.

## Sources

Opened [O]
- O1 https://arxiv.org/abs/2611.21648 (LLM agent, overfitted brain test)
- O2 https://arxiv.org/abs/2605.12978 (memories become faulty when rewritten)
- O3 https://arxiv.org/abs/2403.05440 (cosine similarity)
- O4 https://arxiv.org/abs/2310.01798 (self-correction)
- O5 https://arxiv.org/abs/2304.03442 (Generative Agents)
- O6 https://pmc.ncbi.nlm.nih.gov/articles/PMC2672052/ (Watkins, repetitive thought; first quarter read)
- O7 https://arxiv.org/abs/2611.39784 (Sleep-Time Training)
- O8 https://pmc.ncbi.nlm.nih.gov/articles/PMC7924697/ (literature-based discovery review)
- O9 https://arxiv.org/abs/2609.25052 (error in a self-written store)
- O10 https://pmc.ncbi.nlm.nih.gov/articles/PMC8568116/ (Ashton and Cairney 2021, future relevance)
- O11 https://pmc.ncbi.nlm.nih.gov/articles/PMC7965947/ (Beijamini et al. 2021; was S11)
- O12 https://psychology.northwestern.edu/people/faculty/core/profiles/sanders-supplement.pdf (Sanders et al. 2019 article; was S15)
- O13 https://www.frontiersin.org/journals/human-neuroscience/articles/10.3389/fnhum.2018.00072/full (Schonauer et al. 2018; was S14)

Seen in search results only [S]
- S1 https://pmc.ncbi.nlm.nih.gov/articles/PMC3921176/
- S2 https://www.cell.com/neuron/fulltext/S0896-6273(23)00201-5
- S3 https://www.psychology.hku.hk/scnlab/files/publications/2020/Hu%20et%20al.,%202020,%20Psychological%20Bulletin.pdf
- S4 https://sc-pan.github.io/pdf/RPG_2021.pdf
- S5 https://en.wikipedia.org/wiki/Zeigarnik_effect (opened in the second pass)
- S6 https://groups.psych.northwestern.edu/gentner/papers/GentnerRattForbus93.pdf
- S7 https://arxiv.org/pdf/2310.12874
- S8 https://en.wikipedia.org/wiki/Literature-based_discovery
- S9 https://www.princeton.edu/~ndaw/md18.pdf
- S10 https://gwern.net/doc/psychology/writing/2009-sio.pdf
- S12 https://www.science.org/doi/10.1126/sciadv.abj5866
- S13 https://www.nature.com/articles/s41598-023-31361-w
- S16 https://www.cell.com/patterns/fulltext/S2666-3899(21)00064-7
- S17 https://www.ncbi.nlm.nih.gov/pmc/articles/PMC9939895/
- S18 https://www.ncbi.nlm.nih.gov/pmc/articles/PMC9869104/
- S19 https://arxiv.org/pdf/2306.05685
- S20 https://arxiv.org/pdf/2510.09738
- S21 https://arxiv.org/html/2508.06709v1
- S22 https://arxiv.org/pdf/2310.10076
- S23 https://aclanthology.org/2025.acl-long.624/
- S24 https://link.springer.com/content/pdf/10.3758/BF03213481.pdf
- S25 https://arxiv.org/html/2604.16548v2
- S26 https://www.ncbi.nlm.nih.gov/pmc/articles/PMC3420871/

## Checked (second pass, 2026-12-20)

**Opened and found to say what is claimed:** O1, O2, O3 (narrowed above), O4, O5 (abstract only), O6 (first part), O7, O8 (first half), O9 (abstract), S3 (91 experiments, N=2,004, effect 0.29, NREM yes, REM and wake no), S4 (abstract; it goes further: no absolute gain after sleep on that task), S7 (abstract), S9 (opening; a model tested in simulation), S10 (117 studies; 0.36 unweighted, 0.29 weighted), S19, S20, S21, S22, S23, S25. S6 opened; its abstract separates what is recalled from what is judged sound.

**Changed:** the 62% vs 24% result was described as a cueing study (it is sleep against wake); the Sanders study was described as a task-type result with no sleep gain (it reports the opposite); the 0.99 ratio and the 2011 finding were not on the cited page; O3, S7 and S25 were stated too broadly; weekly pair count corrected; "self-grading failed" and "prompt tuning failed" softened; added future-relevance evidence and the night-level test design.

**Still unchecked:** S1, S2, S18 (pages showed a browser check, not passed); S12, S16 (refused); S13, S24 (login redirect); S8, S17, S26 (not opened; S26 seen by title only); Gentner's MAC/FAC details beyond the abstract. No new web searches succeeded after one: the shared budget was spent.
