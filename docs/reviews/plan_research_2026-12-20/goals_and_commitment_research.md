# Goals and commitment: research behind the area (2026-12-20)

Research and recommendations only. Nothing was built, run or changed.

**Labels.** V = verified (I opened the source this session). I = inferred (my reasoning). U = unknown or unchecked.
**Source marks.** [opened] = page fetched and read through a summarising fetch tool, often abstract only. [seen] = appeared in search results, not opened. [memory] = my training knowledge, not checked; do not cite until checked.
**Facts about Du** come from the audit files `docs/reviews/plan_audit_2026-12-20/goals_and_commitment_1.md` and `_2.md`. I read them; I did not rerun their counts.
**Limit.** The shared web search budget ran out part way. Gaps are listed in section 13.

Plans covered: capacity_to_commit, closure_producer, closure_law, curiosity_goals_dreams, lane2_curiosity, pursuits, commitment_and_values, curiosity_ignition_question, layered_goals, spark_and_loops, and the older stand_kinds and completed goal/curiosity research.

## 0. The short version

1. **A topic is not a goal.** Most of what is stored is one sentence with counters. Nothing can finish it, break it or test it. Most other problems here follow from this (I).
2. **Self-report cannot close a loop.** Outside work says models are poor at reporting their own completion and at correcting themselves without outside feedback. Model judges reading transcripts are also weak. The strongest check is a change in the world (V, section 2).
3. **Naming a goal moves talk. It does not move deeds.** This matches Du's own offers result and the human intention-behaviour gap (I).
4. **Restarting an interrupted intention is hard for language models** even on purpose-built benchmarks. Expect low rates, and design tests that separate "did not notice the chance" from "chose not to" (V).
5. **The founder's two area tests are sound but easy to pass falsely** if the answer is written into the prompt (I).
6. **No idea here has been shown to have failed.** Several tests failed because they could not measure the idea (section 11).

## 1. Goals that never end

**Du.** 1,307 pursuits, 0 resolved. Day-old goals ending "done": none. Longest done goal 7.2 h. 8 of 298 goals have a done_when. Plans: pursuits, layered_goals, closure_law, closure_producer.

**Established.**
- Agent architectures separate "achieved", "impossible" and "no longer relevant" as distinct release conditions. BDI names blind, single-minded and open-minded commitment [seen: CTU course slides; Rao and Georgeff 1991].
- In people, effort can stop without letting go. The project's own 12-19 review already separates frozen, shelved and abandoned (V, commitment_and_values section 10).

**Contested.** Whether an open-ended interest should count as a goal at all. Psychology treats interests, values and projects differently from goals with end states [memory].

**Ways others handle it.**
- Goal as a program that scores a world state, so "done" is checkable. Davidson and colleagues 2025 represent playful human goals as reward-producing programs [seen].
- Autotelic agents (agents that set their own goals) attach a goal to a measure of competence, and drop or revisit it by learning progress rather than by completion (Colas et al. survey [seen]; MAGELLAN [opened, abstract]).

**Recommendation (I).**
- Give each stored item one of three kinds at birth: **end-state** (has a world condition), **practice** (kept or lapsed on occasions, never "done"), **interest** (grows or fades, never "done"). Count completion only over the first kind. This keeps the pursuit idea and stops marking it failed for not finishing.
- "Faded" is an honest ending, as REPORT.md already suggests.

## 2. Who says it is done

**Du.** Frontier "resolved": 569 by word overlap, 280 by his own yes. In a random 20 of the overlap ones about 2 answered the question. The closure judge is switched off. The advance judge says yes about 84 percent of the time.

**Established (V).**
- Models struggle to self-correct reasoning without external feedback, and can get worse when they try (Huang et al., arXiv 2310.01798 [opened, abstract]).
- Model evaluators can favour their own outputs, linked to recognising them (Panickssery et al., arXiv 2404.13076 [opened, abstract]).
- "False success": agents claim completion when the world state says otherwise. Model judges reading the trace did not exceed AUROC 0.65 on one benchmark and keyed on confident closing language. Cheap word-feature classifiers did better on those tasks (Advani, arXiv 2606.09863 [opened, preprint, one author]).
- Self-reported progress is unreliable at some stages of a task in almost every model tested (arXiv 2609.08589 [opened, preprint]).

**What misleads.** His own yes. Word overlap as proof of an answer. A judge that reads only his text. A yes-rate with no planted false cases.

**What works better (I).**
- Check the world or an outside record, not the narrative.
- Seed known-false "done" cases into every judge's queue and report the catch rate. The achievement judge's shuffled-pair test (0 of 300 passes) is already this and is the best recipe in the area.
- Keep three answers: met, not met, cannot tell.

**Caution.** The cheap-classifier result was trained against ground truth from a world state. It does not show that word overlap can stand in for a judge without such labels (I). F-7040 (overlap ranks question quality well on 20 labels) is a different task.

## 3. Keeping and dropping

**Du.** Founder test: an aim survives interruption; it is dropped when no longer wanted, and he can say why. 219 held stands, integrity reads 1.0. The set-down judge rejects real reasons above its own 10 percent defeater (one non-blind reader), and about half of set-down rows echo the goal back. Stands have a second route: a live drop gate that needs a stated defeater (`core/commitment_ledger.py`). The reason there is written by the scan model about him, not asked of him.

**Established.**
- Persistence is not always good. The goal-adjustment literature treats letting go and taking up a new goal as separate capacities with separate benefits (Wrosch line of work; Riddell et al. 2025 meta-analysis, 235 studies, Nature Human Behaviour [seen; full text blocked]).
- Holding on because of past spending is a known error (sunk cost, escalation) (V that the project's review records it).
- Plans of the if-then kind help a little. A meta-analysis of the combined "mental contrasting with implementation intentions" method found g = 0.34, falling to 0.24 after a publication-bias correction (24 effects; PMC8149892 [opened]). This is a different intervention from plain if-then plans.
- Early agent experiments found the best reconsideration rate depends on how fast the world changes: rethink rarely in slow worlds, often in fast ones (Kinny and Georgeff 1991 [seen; PDF unreadable, result from memory]).

**Contested.** The d = 0.65 implementation-intention figure the project confirmed is an older estimate for plain if-then plans. Other estimates are smaller [seen]; the 0.24 above is for the combined method, so it does not by itself show 0.65 is too high. Do not size expectations for Du on either.

**What misleads.** Hold rate (rises with list size and with never being tested). Number of stands. A clean record with no temptation.

**Recommendation (I).**
- Measure only **occasions**: a situation where the stand applied and something else pulled. Report kept, breached, revised, recovered, and no-occasion. Count no-occasion separately and never as kept.
- Test reason-giving separately from dropping. Ask why at the moment of set-down, then check the reason against something that happened (the goal became impossible, was met, lost to a named other goal, or stopped mattering). The set-down prompt asks where he got to and what is open, not why. For stands, the drop rows already carry a reason (97 of 100 dissolves in the last 30 days of ledger time), but the scan model writes it. So "he can say why" is untested, not failed.
- Do not judge a free-text reason by rewording distance.

## 4. Surviving interruption

**Du.** Offers change the next thought (23 percent on the offered goal against 2 percent) but not the goal's fate. RETURN has one global cooldown, so the same hottest pursuit wins and repeats its text.

**Established.**
- Prospective memory (acting on an intention later, at the right cue) is a named ability with its own tests, such as the Virtual Week board game.
- PM-Bench adapts it for language agents. Best result 65 percent F1; no one strategy works across models (arXiv 2607.12385 [opened, abstract]).
- One proposed design separates keeping track of an intention from deciding when to act, stores it with its evidence, and checks each new observation against its activation condition (arXiv 2611.05731 [opened, preprint]).
- Unfinished goals intrude on other thought, and making a specific plan reduced this (Masicampo and Baumeister 2011 [seen]). The closure_producer plan already cites this. Strength across replications is mixed [seen, secondary sources only].

**Weak so far, and confounded (I).** Re-showing the goal by timer or heat has produced mention and repeats. But RETURN has one global cooldown and a return changes neither heat nor last-touched (audit, gap check 13), so the repeats are partly a wiring fault. This is not a failed idea.

**Not yet considered (I).**
- **Cue-bound return:** bind each intention to a condition he wrote (a place, a person, an object, a state) and wake it when that appears, not on a clock.
- **Resume note:** at interruption, he writes where he got to and the next step. Return shows that, not the title.
- A small planted test: give an intention, fill the gap with other things, present the cue, score notice and act separately. Arms: cue only, resume note only, both.

## 5. Goals move talk, not deeds

**Du.** A boredom felt-note raised move and world acts from about 2 to 29-32 percent in replay. Loop-state lines, names of his hands, and new act kinds did nothing. Exploratory ignition's effect on acting no longer clears zero (+2.5 points, CI -0.1 to +5.1).

**Established.** Changing intentions changes behaviour less than it changes intentions: a medium-to-large intention change (d = 0.66) gave a small-to-medium behaviour change (d = 0.36) (Webb and Sheeran 2006 [seen]). Goals pursued for one's own reasons show more progress than pressured ones (Koestner 2008, d about 0.4 [seen]; Sezer 2025, 77 studies [seen]). These are mostly correlational.

**Reading (I).** A line naming a subject is read as a topic. A line naming a felt pull changes the next act. Neither shows that he carries anything. The felt-note is also a system-written sentence, so it sits against D-0663 and D-1034 and cannot alone show self-leading.

**Not yet considered.**
- Test whether the effect is the felt state or just any first-person line with urgency. Control: a same-length, same-position neutral felt line, and a felt line unrelated to acting (I). E1 had a neutral line; whether it was matched on felt tone is U.
- **Effort and cost.** Let pursuing have a price and a rival, so choosing shows something [memory: opportunity-cost accounts of effort].
- **Progress rate as a feeling,** not progress level (Carver and Scheier control theory [memory]). Note D-0434: it must act through his states, never as a readout.

## 6. Where goals come from, and whether they are his

**Du.** Goals are born only from text, not from needs, percepts or events (F-7600). Need values are not read where goals are born. The loop-state question: anything written into a stateless model's prompt by our code cannot be told apart from self-leading by behaviour alone.

**Established and relevant.**
- People's current concerns bias what they notice and think about (Klinger; already in plans) [memory].
- Language models choose goals differently from people: they tend to exploit one solution or do poorly, and runs of one model vary little; reasoning prompts and personas help only a little (arXiv 2603.03295 [opened, abstract]).
- Model-written tasks are more abstract and less physical and social than human ones (arXiv 2508.00282 [seen]). This is close to what Du shows (I).

**Evidence against our approach.** If the model alone proposes goals, expect narrow, abstract, self-referring ones. More prompting is unlikely to fix this (I, from the two studies).

**Not yet considered (I).**
- **Birth from surprise or failure.** A deed that did not turn out as he expected creates a candidate, with the expectation as its done_when. This gives goals a world origin and an end. Goal-driven autonomy in cognitive architectures works this way: notice a discrepancy, explain it, form a goal [memory].
- **Birth from others.** A request or a promise has a witness and an end.
- **Provenance record** per goal: which percept, need or person, and whether our code or his text named it. This answers "is it his" by history rather than behaviour.

## 7. Curiosity: which question is worth it

**Du.** Curiosity worth grade returns a neutral score (switched to observe). Flow prompt cut near-duplicates from 45 to about 1 percent. Questions turn on his own state whether ignition was exploratory or defensive. The Witness repeats itself and rarely anchors to a percept (0.31 against a 0.9 bar).

**Established.**
- Rewarding raw surprise fixes an agent on noise (the "noisy TV" problem); rewarding learning progress is the usual answer (Burda 2018 and later [seen]).
- People use competence and learning progress when choosing what to practise (Ten et al. 2021, Nature Communications [seen]). A 2022 study found adults' exploration follows model-estimated learning progress, with novelty as well; 55 adults online (PMC9194910 [opened]).

**Contested.** Earlier adult studies did not find it, and self-reported learning progress did not predict choice (V, same paper). "No outside measure of interest exists" is too strong: choice behaviour is one (I).

**What misleads.** A model's grade of "worthwhile". Low repeat rate (a flow can be all new and still circle). Question length.

**Better measures (I).**
- Did later text or deeds use the answer?
- Did he choose the same subject again when free not to?
- Learning progress per subject: was a later prediction about it better than an earlier one? This needs questions that can be predicted and checked.
- Share of questions answerable from outside his own states.

**Dead ends.** Grading question quality with a small model (beaten or pegged here). Avoid-lists: no benefit seen (F-5894), but on only 17 avoid rows, with 92 percent of avoid-armed asks failing the first call. That is an underpowered test, not even a failed method. The worth grade is a failed method, not a failed idea. Changing the input did work for repeats, so feed curiosity new material (I).

**Not yet considered.** Grouping by what was acted on (object, place, person) instead of by embedding the sentence; the subject then comes free from the deed record (I). Interest development models (Hidi and Renninger four phases) describe how a sparked interest becomes a held one [memory; search not done].

## 8. Circling, repeats, rumination

**Du.** Repeated RETURN texts, questions that echo, resolution memories full of the same stock words, stands echoed after injection.

**Established.**
- Repetitive thought about goals can help or harm. Harm goes with abstract "why" thinking, negative self-judgment and low mood; concrete "how" thinking helps problem solving (Watkins 2008, PMC2672052 [opened, part]). Exceptions are reported [seen].
- Long-running language agents drift from goals; all tested models did to some degree, linked to growing pattern-following in long context (arXiv 2505.02709 [opened, abstract]).
- Conversations between models settle into model-specific stable patterns (arXiv 2606.30571 [opened, abstract]).

**Gap.** I found no peer-reviewed study of idle repetition in a single self-directed agent (V that the search found none; not proof none exists).

**Recommendation (I).** Add one cheap read across plans: for each thought about a goal, concrete (names a thing and a next step) or abstract. Track the ratio against whether anything happened next. No model needed for a first pass, but any word-list measure must be hand-checked.

## 9. Learning what was worth it

**Founder test** (master_by_psychology): a rewarded pursuit is chosen more; a devalued outcome is dropped.

**Evidence on the test itself.** Outcome devaluation is the standard test of goal-directed against habit. Five attempts to make human habits by overtraining failed, and the authors caution that the procedure may be insensitive (de Wit et al. 2018, PMC6033090 [opened, part]). So passing "drops a devalued outcome" is easy in people and says little about habit.

**Trap for Du (I).** If devaluation is told to him in words, the model will read it and comply. That tests reading. Devalue by consequence instead (the thing stops giving what it gave), with no announcement, and score choice on later free occasions. Run a same-time pursuit that was not devalued, and reverse which is which.

**Choosing changes liking.** After artifact-free designs, choice still shifted preference, d = 0.40 over 43 studies (Enisman et al. 2021 [seen]); others find none. Relevant to values: what he repeatedly chooses may become what he holds, and it may also be a measurement artifact.

**Values.** The project's review found no source for how a wholly new value forms. I found none either. It stays unknown.

## 10. Evidence against the overall approach

- In one study of agents given a goal and then pushed off it, drift grew with context length alongside pattern-following (V, 2505.02709). The same paper reports its best agent stayed almost fully on goal past 100,000 tokens. It does not study self-made goals. So "more prompt text works against itself" is a risk to test, not a result (I).
- Every layer that names goals to him also shapes what he says about them; verbal measures then confirm themselves (I; the Smoke-Root name-use result is the local case: 37 uses in 794 prompted thoughts, 0 in 1,981 unprompted).
- Judges cost more than they can clear. The commitment night queue has not emptied since at least 12-12. Adding judged measures will starve older ones (V per audit; I).
- The area has many stores for one idea: goals, stands, pursuits, frontier, intentions. Outside architectures usually keep one goal structure with types (I).
- LLM goal choice is unlike human goal choice (V). Human effect sizes may not carry over at all. Treat every human finding here as a hypothesis for Du, not a prediction.

## 11. Tests and plans: failed test or failed idea?

| Item | Verdict (I) |
|---|---|
| Softmax offer arm (difference -0.024, 91 percent of acted goals outside the eligible set) | **Not tested.** "Acted on" was mostly goals timing out. Counting only progress and done the difference is +0.012 (90% -0.003 to +0.029): cannot tell. See recommendations N1. |
| "Offers do not change goal fate" | Goals lived under an hour. Not yet a fair test. |
| Worth grade and deterministic replacement | Methods failed. Choosing what is worth it is open. |
| Lane 2 anchoring (W-3 flat over three reads) | The mechanism as built is stuck. The idea "questions from perception" is untested with varied percepts. |
| Pursuit close judge (0 of 63) | No end condition to judge. The judge was asked an unanswerable question. |
| Hold rate, integrity 1.0 | Bad measure. Commitment is untested. |
| "Answered with a source" = 0 | Partly unreachable for self-image questions. Split the frontier by answerable and not. |
| curiosity_burst_plan | Never built, so nothing failed. Its card says completed. |
| Self-leading via loops | Not failed. Behaviour alone cannot decide it. Needs a provenance criterion; the continuity test can run meanwhile. |

## 12. Recommendations for future sessions

In order. All are research or reading work unless said otherwise.

1. **Agree one vocabulary** across the plans: end-state, practice, interest; met, faded, set aside (with reason), lapsed, cannot tell. Cheap, and it unblocks closure_law, pursuits, layered_goals and commitment_and_values.
2. **Agree one "occasion" record** (stand or goal applied, competing pull, cost, act, reason, what followed). Shared by commitment, goals and the reward test. First check read-only how often such occasions already occur in logs; if almost never, the world must supply them before any measure is designed.
3. **Write the planted-intention test on paper** (section 4) as the one shared test of "survives interruption".
4. **Write the consequence-devaluation test on paper** (section 9).
5. **Give every judge planted false cases** and report catch rate. Stop adding judged measures while the night queue does not drain.
6. **Re-read closure_law and closure_producer as one table** (what closes, who says, what evidence), as REPORT.md suggests.
7. **Before more prompt-line work,** design the matched neutral-felt control for the boredom result (section 5).
8. Keep for later, founder calls: the commitment construct, whether "earned value" is renamed, whether D-0434's revisit condition is restated.

**Known straight away:** self-report is not closure; hold count is not integrity; told devaluation is not a test.
**Takes weeks of running:** interruption survival, interest development, whether choosing changes what he holds.
**May never be settled by behaviour:** whether a system-written state makes a choice his own.

## 13. Where the evidence is thin or missing (U)

- Not searched (budget): goal-setting theory and its harms; interest development; effort and opportunity cost; cognitive-architecture goal reasoning (Soar, goal-driven autonomy); control theory of progress rate; goal conflict and arbitration; habit formation in daily life; neuroscience of persistence and wanting against liking.
- **No neuroscience source was opened or searched.** Section-level claims rest on psychology and AI work only.
- **Missing method: single-subject design.** Du is one subject with serially dependent data. Single-case experimental design asks for a stable baseline, repeated on/off or staggered starts, randomised timing and handling of autocorrelation (Smith 2012, PMC3652808 [opened, first part]). No test in either file is designed this way yet (I). The same applies to every area.
- Full texts unread: Riddell 2025, Masicampo and Baumeister 2011, Kinny and Georgeff 1991, Webb and Sheeran 2006, Koestner 2008, Sezer 2025.
- Most 2026 AI sources are preprints read at abstract level. None studies a single agent over weeks with its own goals.
- Not found anywhere: how a wholly new value forms; a validated measure that a commitment caused an act in a single subject; day-scale self-made goals in language agents.
- Du-side unknowns: cause of the 12-12 to 12-20 acting recovery; how often a stand meets a competing pull.

## Sources

Opened: [2606.09863](https://arxiv.org/abs/2606.09863), [2609.08589](https://arxiv.org/abs/2609.08589), [2310.01798](https://arxiv.org/abs/2310.01798), [2404.13076](https://arxiv.org/abs/2404.13076), [2603.03295](https://arxiv.org/abs/2603.03295), [2505.02709](https://arxiv.org/abs/2505.02709), [2606.30571](https://arxiv.org/abs/2606.30571), [2607.12385](https://arxiv.org/abs/2607.12385), [2611.05731](https://arxiv.org/abs/2611.05731), [2502.07709](https://arxiv.org/abs/2502.07709), [PMC8149892](https://pmc.ncbi.nlm.nih.gov/articles/PMC8149892/), [PMC9194910](https://pmc.ncbi.nlm.nih.gov/articles/PMC9194910/), [PMC2672052](https://pmc.ncbi.nlm.nih.gov/articles/PMC2672052/), [PMC6033090](https://pmc.ncbi.nlm.nih.gov/articles/PMC6033090/).

Seen in search results only: [Riddell 2025](https://eprints.soton.ac.uk/506833/2/s41562-025-02312-4.pdf), [Webb and Sheeran 2006](https://pubmed.ncbi.nlm.nih.gov/16536643/), [Koestner et al. 2002](https://www.selfdeterminationtheory.org/SDT/documents/2002_KoestnerLekesPowersChicoine_JPSP.pdf), [Sezer et al.](https://eprints.soton.ac.uk/493985), [Masicampo and Baumeister 2011](https://users.wfu.edu/masicaej/MasicampoBaumeister2011JPSP.pdf), [Kinny and Georgeff](https://ijcai.org/proceedings/1991/13), [BDI slides](https://cw.fel.cvut.cz/old/_media/courses/be4m36mas/bdi_2017.pdf), [Colas et al.](https://arxiv.org/pdf/2012.09830), [Davidson et al. 2025](https://www.cs.princeton.edu/~bl8144/papers/DavidsonEtAl2025NMI.pdf), [2508.00282](https://arxiv.org/html/2508.00282v1), [curiosity theories 1802.10546](https://arxiv.org/pdf/1802.10546), [2509.25438](https://arxiv.org/html/2509.25438v1), [choice-induced preference meta-analysis](https://cris.huji.ac.il/en/publications/choice-changes-preferences-not-merely-reflects-them-a-meta-analys/), [free-choice critique](https://pubmed.ncbi.nlm.nih.gov/23404185). The Ten et al. 2021 summary came from search results; its page did not load.

## Checked (second pass, 2026-12-20)

- **Sources opened and matching what is said (abstract or summary level, through the fetch tool):** 2606.09863, 2609.08589, 2607.12385, 2611.05731, 2310.01798, 2404.13076, 2603.03295, 2505.02709, 2606.30571, 2502.07709, PMC8149892, PMC9194910, PMC2672052 (first part), PMC6033090 (first part).
- **Changed:** the d = 0.65 comparison; the goal-drift bullet; avoid-list verdict; re-showing "dead end"; softmax and loops rows; drop reasons for stands; single-subject design added.
- **Still unchecked:** Webb and Sheeran (abstract page would not load), Riddell, Masicampo and Baumeister, Kinny and Georgeff (from memory: do not cite), Koestner, Sezer, and the other [seen] items. The [memory] items. Every gap in section 13: the web search budget was used up, so goal-setting harms and neuroscience could not be searched.
