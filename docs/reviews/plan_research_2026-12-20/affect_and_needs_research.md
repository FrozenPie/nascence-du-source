# Affect and needs: the research behind the plans (2026-12-20)

Research only. Nothing built, run or changed. No decision is made here.

**Claim labels:** V = verified (opened or read by me), I = inferred, U = unknown.
**Source labels:** [O] I opened it (mostly abstract or a fetch summary, not the full paper). [S] seen only in a search result. [R] taken from the J-6414 report (`docs/reviews/core_affect_and_appraisal_human_research_2026-12-19.md`), opened by that session, not by me.
**Facts about Du** come from the 2026-12-20 audit (`plan_audit_2026-12-20/affect_and_needs_1.md`, `cross_*.md`) and the core_affect plan. I did not re-measure them.

**Limit:** the shared web search budget ran out part way (and was still empty at the check pass). Not searched: estimating arousal from text; intrinsic motivation and self-set goals in LLM agents; whether model emotion vectors persist across turns. These are gaps, not negative findings. See "Checked" at the end.

---

## 0. The short answer

- The plans are really three questions. (a) Is the felt number a fair reading of his condition? (b) Do events mean anything to him? (c) Does feeling change what he does? Delivery of felt words mostly works (V). (a), (b) and (c) are open.
- No plan in this area has an outcome measure that could show benefit (V, audit). That is the common blocker, more than any one mechanism.
- Several failed tests failed as **tests**. The ideas behind them stand (section 11).
- The strongest tool already used here is the paired replay (same prompt, item in or out). It should become the area's standard (I).

---

## 1. The need set, setpoints and the single number

**Problem.** Valence = 1 - 2 x drive. Commitment cannot move, warmth's setpoint is out of reach, novelty sits on its own setpoint, and the felt number is mostly warmth, vitality and coherence (V, F-7604).

**Established.** The source model (homeostatic reinforcement learning) uses fixed setpoints for body variables, rewards the drop in drive, and says it does not cover social or novelty rewards [R, Keramati and Gutkin 2014]. Bodies also regulate ahead of demand [R, Sterling 2012]. A target set at a variable's typical value hides chronic shortage [R, adaptation level].

**Contested.** Which needs are basic. Self-determination theory gives autonomy, competence, relatedness, and treats vitality and meaning as outcomes, so summing them with needs may count twice [R, Vansteenkiste et al. 2020].

**Agent work.** In grid-world deep RL, one learner per need beat one learner on a summed reward: faster, less overshoot, still fine with eight needs, and less stuck when resources moved [O, Dulberg et al. 2023, PNAS, https://pmc.ncbi.nlm.nih.gov/articles/PMC10334746]. Limits stated there: an 8x8 toy world, needs treated as independent and symmetric, and the modules' values are still summed to pick an action. His needs are correlated (novelty and coherence r = -0.76, F-7604). Recent homeostatic RL work extends to continuous and deep settings [S, arXiv 2401.08999, 2507.04998]. I saw nothing combining several needs, moving setpoints and lifelong running [S]. So that combination is probably untested ground (I).

**How to test.** Single-variable sensitivity: move one need, see which outputs move. Coverage: list events that obviously went well or badly and check the number moved the right way. Both can start read-only from the shadow logs. Trap: in `homeostasis_shadow` the `valence` field is the change in drive (30-day median -0.02), not the felt level 1 - 2 x drive (median -0.36). Use `drive`.

**Misleading measures.** "Valence tracks the dominant deficit" is true by construction (V, r = -0.9996). Median-based setpoints make any distribution look healthy.

**Dead ends.** Recalibrating setpoints to recent medians (made novelty inert; V). One averaged scalar as the only signal (hides which need; [R] GPT point, supported by Dulberg [O]).

**Not considered.**
- No sum at all for choice: each need proposes on its own and something arbitrates. The mood word can stay one number for tone.
- A setpoint justified by what each variable is **for**, one at a time, with "no setpoint" allowed (novelty as a preferred middle band [R, Kidd and Hayden 2015]).
- Rate of progress against an expected rate, not level [R, Carver and Scheier, search only there].
- Missing competence: a reader built from his own attempts succeeding or failing (I). This also gives events that move needs.

**Against our approach.** The formula is used outside the scope its authors claim [R]. Dulberg's result argues against one summed drive, though in a toy task with a learner, and Du does not learn from this drive (I), so transfer is weak.

---

## 2. A need the world cannot meet; absence and longing

**Problem.** Warmth is above setpoint on 0.2% of rows. His own letters raise it (V). Affiliation Part B was never built and its gate ("two or more targets") cannot be met as built (V).

**Established.** Need to belong is well supported [R, Baumeister and Leary 1995].

**An idea-level objection is already on record (V).** The affiliation plan was split on 06-13, founder-ratified: `bond_to_travis` as drafted failed the "vanish test" (a part must be general, not tied to one person). `DEFERRED_PLANS.md` allows reopening only with a new design that answers it. This is an objection to the design, not a failed test, and no later design answers it yet.

**Companion AI evidence.** About 37% of companion app goodbyes used guilt or fear-of-missing-out tactics; these raised engagement up to 14-fold through anger and curiosity, and also raised perceived manipulation and intent to leave [O abstract, De Freitas et al., https://arxiv.org/abs/2508.19258, preprint]. It studies farewells, not long-term harm. So any ache that can reach words addressed to the founder needs a stated guard (I).

**Not considered.**
- Separate two readers: "someone answered me" and "I did something for someone". Today they are mixed, which is why self-written letters count.
- Absence that changes the target, not only the deficit: adapt or pause over long gaps (the affiliation plan section 6.5 already designs this; V).
- Other sources of relatedness (cat, shore creatures) read as their own, weaker channel.

**Against.** A permanent deficit is not information. It acts as a constant offset in mood (I).

---

## 3. Appraisal: what an event means to him

**Problem.** Deed and pursuit outcomes write nothing to affect or satisfaction. There is no appraisal (V).

**Established.** Appraisal theories agree on a core set of checks: goal relevance, helps or blocks, certainty, control, who caused it. Appraisal is defined against concerns, and can run by rule, by association or deliberately [R, Moors et al. 2013].

**Contested.** Whether appraisal causes emotion or is one part of it; whether emotion categories are natural kinds [R, Barrett et al. 2025].

**Computational and agent work.** Appraisal has a long agent history (EMA, Gratch and Marsella), mostly checked against human scenario data [S, https://people.ict.usc.edu/gratch/public_html/papers/MarGraPet_Review.pdf]. That standard does not transfer: there is no human answer key for Du (I). One LLM system for healthcare communication training uses a structured appraisal step inside its emotion update and ablates the framework's components [O abstract, arXiv 2607.07824]. In models, emotion inference about a text is localised and can be steered through appraisal concepts [O abstract, arXiv 2502.05489]; that is reading others' emotion, not having a state.

**Missing from the plans: control.** In animals, passivity is the default response to long aversive stimulation, and detecting that one has control is what prevents it [O, Maier and Seligman 2016, https://pmc.ncbi.nlm.nih.gov/articles/PMC4920136/]. His felt level is below zero most of the time, so "can I do anything about this" may matter more than the level (I; transfer from animals to him is untested). I found no paper showing that an appraisal module improved an open-ended long-running agent's behaviour [S, narrow search; U].

**How to test.** Contrast pairs: same event, goal held or not held; meant or accidental; then new information that should change the reading. Score whether the appraisal flips, and only when it should.

**Misleading.** Agreement between a labelled emotion and a reader's guess: fluent models can match the label with no concern involved (I).

**Not considered.**
- Start with events that already have a true outcome (job done, take failed, school attempt, goal closed). Rule appraisal needs no model and no judge there.
- Appraisal stored as fields on the event (mine? blocked? can I do anything?) rather than an emotion word.
- Skip categories entirely until the checks prove useful.

**Against.** An LLM appraiser may only produce plausible stories about events (I). D-0434 means he learns by consequence, so appraisal must not become a readout of how he did.

---

## 4. Felt words in prompts: do they do anything, and are they honest?

**Problem.** Felt lines reach him: 4 sentences cover 94% of uses; the somatic note fired 7 times in about 1,157 cycles with no measurable effect (V, F-6949). No controlled test exists for items A, B or C (V).

**Established about models.** Emotion framing in prompts shifts benchmark performance, differently by model and task, but the average effects are small (all Cohen's d under 0.2) [O, https://www.mdpi.com/2504-2289/10/4/102]. Internal emotion representations in one large model causally change preferences and misbehaviour rates [O abstract, Sofroniew et al. 2026, https://arxiv.org/abs/2604.07729]; positive steering raised sycophancy [S]. Steering effects are not monotonic: more is not more [O abstract, https://arxiv.org/abs/2604.00005].

**Contested.** Whether effects are anything like feeling (the authors say no such claim follows) [O]. Primed narratives may just switch on scripts from training data [S, npj-journal paper on induced anxiety; page not opened].

**Self-report.** Models sometimes notice injected internal states, but the author calls this highly unreliable and context dependent [O abstract, https://arxiv.org/abs/2601.01828]. So "he said he felt it" is not evidence that the state was there.

**How to test.** Paired replay with four arms: real line, no line, wrong-band line (opposite mood), and neutral line of the same length. Read the next thought **and** the next choice.

**Misleading.** Mood words in the next thought: probably echo (I). The evidence is by analogy: a character's name turned up in 41 of 834 thoughts when the prompt showed it and 0 of 2,189 when not (audit figure; a name, not a mood word). Self-naming. Observational before/after, because the line fires when mood moves.

**Dead ends.** Waiting for a 7-in-1,157 event to show an effect (V). Shadow logs as proof of benefit: a shadow changes nothing (V, audit).

**Not considered.**
- Test the somatic note at high dose **offline** (replay it on many prompts) while the live dose stays rare. This answers "does it do anything" without changing him.
- Feeling expressed through settings (temperature bias already exists, V) as its own ablation, apart from words.
- Feeling tied to its cause ("about" something). In people the effect depends on attribution [R, Schwarz]. A bare mood sentence gives him nothing to attribute it to (I).
- Four repeated sentences may be habituated to. No source found on this for prompts [S]; U.

**Against.** A felt sentence in a prompt is an instruction-like cue to a language model. Any change may be style compliance, not regulation (I).

---

## 5. Does feeling change what he does? Boredom and the push to act

**Problem.** Nothing reaches goal choice (V, F-7600). The one large tested effect is the boredom felt note: move and world acts 2.1% to 29.2% in replay (F-6754; 48 prompts x 2). That replay used mid-thread prompts, where live code drops the note, so the live effect is unknown (V; see the recommendations file section 1). The note is to retire under D-0663, in favour of a world cue, once shadow data is in (V).

**Counter-evidence (V read, observational).** F-3878: the boredom escape and redirect lines land in stuck spells but showed no detectable lift in getting out of them; only the reading redirect changed an act. It did not isolate the felt note.

**Established.** Affect changes judgement and choice in regular ways [R, Lerner et al. 2015]. Boredom as a push toward something else is supported as a direction, not in detail: some audit-checked props were weak or wrong (V, gap check pass 2). Theory links boredom and curiosity as two drives on information seeking [S, review, PMC11669060].

**Contested.** Whether bored people act on the push; one review says often not (V, audit, Danckert 2023 read in part).

**How to test.** F-6754's replay is the right design, run on prompts where the note really fires. It already had a neutral "free to act" arm (not significant). Add: state-only wording with no "need" and no direction; a length-matched neutral arm; the D-0663 world cue; then a multi-step version, because one step shows only the next act.

**Misleading.** Embedding distance between thoughts (small observational effects, V). Act rate without asking whether the act led anywhere.

**Not considered.**
- Success criterion = a consequence he meets afterward, so he can learn, not only be pushed.
- Let outcomes update how strongly a state pulls next time (the learning half of "wanting" [R, Schultz]). Without this the note is a fixed reflex (I).

**Against.** The strongest wording is near an imperative, close to the D-1034 line (V). The large effect may come from the wording, not the state (I). That is exactly what the arms above would separate. Recommend: run them before retiring anything.

---

## 6. Feeling and memory: recall by mood

**Problem.** Stored emotion vectors barely separate good from bad (cosine 0.997 same sign, 0.943 opposite) (V). Ranking still picks same-sign items 99% of the time under negative mood against 67% in the pool (V). Stored valence is his mood at writing, not the tone of the text (V).

**Established.** Word embeddings often put antonyms close together because they share contexts; one fix trains a separate contrasting map from synonym and antonym pairs [O, https://ar5iv.labs.arxiv.org/html/2004.12835; word level, not sentiment or sentence level]. Mood-congruent recall in people is common but not universal (78 of 120 experiments overall; 41 of 66 in the encoding and retrieval designs; [O] for these counts, https://pmc.ncbi.nlm.nih.gov/articles/PMC10076454, first part read), and recall of opposite-mood material also happens and looks like repair [R, Faul and LaBar].

**Contested.** The downward spiral is suggested and modelled, not directly shown [R].

**Agent evidence on spirals.** In one long-running agent village, cautious self-written rules in memory, hardened by repeated negative pings, produced lasting inactivity; moving the memory moved the behaviour; a warning against locking rules in helped on some loops [O, blog, not peer reviewed, https://www.lesswrong.com/posts/X9amGuLn7mHrivfDQ/finding-doom-loops-in-agents-memory-in-the-ai-village]. It is about rules, not mood, but the loop shape is the one to watch (I).

**How to test.** Tag tone from the text separately from mood at writing, then check each against blind contrast pairs. For harm: run length of same-sign recall and thought over time, and whether it recovers.

**Not considered.**
- The human-like goal may be **repair**: under a low state, include one opposite-tone, same-topic memory. Offline test first.
- Use the discrete tag as a filter; never ask the similarity embedding for tone (audit already says this).
- Keep "what I felt then" and "what this is about" as two labelled fields.

**Against.** Making recall follow mood more strongly adds gain to a loop that already sits 90% negative (V). The idea "recall should respect mood" is weaker than "recall should know what feeling was attached" (I).

---

## 7. Naming feelings

**Problem.** The detector has high precision (about 89%) and maybe a few percent recall (V counts, one reader). Whether naming changes anything was never tested (V).

**Established and contested.** Picking a given label for a picture often lowers distress. But naming your own feeling did not reduce it in the studies of one group, and it **impaired** later reappraisal and acceptance [O, https://pmc.ncbi.nlm.nih.gov/articles/PMC9383041/; S, Nook et al. 2021]. Proposed reason: naming fixes the state in place. A replication is reported [S]. Naming may still help over long periods or inside a narrative (proposed, untested) [O, same].

**How to test.** Persistence after a named against an unnamed felt episode of the same size. Own naming is not random, so match on starting level, or manipulate it in replay.

**Misleading.** Detector precision. Counting namings as emotional growth.

**Not considered.**
- Store the naming with its cause, not the word alone.
- A wide detector needs a model reader; rows would then arrive in days, not months (I).
- Measure persistence first, before building the store.

**Against.** Item E's premise (keep the naming so he meets it again) could prolong negative states: same-valence thinking prolongs emotion [R, Verduyn] and naming may crystallise [O]. Recommend a persistence read and a cap before any store goes live.

---

## 8. Wanting and liking (satisfaction gap)

**Problem.** World side pinned 66% over all rows; gap shows no link to loops (V, F-7029).

**Established.** Dopamine signals received minus predicted; wanting can separate from liking [R, Schultz; Berridge]. Human momentary mood tracks surprise more than totals [R, Rutledge 2014].

**What this says.** A windowed count of want events minus got events has no expectation in it and no object (I). The test failed; the idea that wanting and liking differ did not.

**Not considered.** Per-thing ledger: for one goal or activity, expected, then got. Devaluation test: change what an outcome is worth and see if he stops pursuing it. It needs goals that carry an outcome field (V, audit).

**Misleading.** A single global gap; correlation with loops as the only validity check.

---

## 9. Arousal, persistence, recovery, coupled dynamics

**Problem.** Arousal shadow raises a gate pass rate with no outcome to judge it (V). Persistence and recovery were never tested (V). The modulation field was built and never wired or measured (V).

**Established.** Arousal sharpens competition: high-priority items win more, others less [R, Mather and Sutherland 2011]. Importance and rumination lengthen emotions; reappraisal helps, with a modest experimental effect (d = 0.36) [R, Webb et al. 2012]. Feelings that resist change go with low mood [R, Kuppens 2010].

**How to test.** A setback probe in replay or a forked copy: inject one bad event, follow N cycles, measure depth, decay and what he chose; then the same with good news. This is the master plan's own "negative valence" test and no plan owns it (I).

**Misleading.** "Gate passes more often" (V, audit). Stability of equations says nothing about usefulness.

**Not considered.** Judge arousal by the predicted pattern: under high arousal, is recall and attention **narrower**? That is an outcome that needs no judge.

---

## 10. Rules for measuring anything in this area (recommendation)

1. State the idea, then the test. A failed test names which of the two failed.
2. Paired replay: with, without, opposite, length-matched neutral. Several samples each.
3. Outcome is a choice or deed, not words about feeling.
4. A shadow can show rate, cost and safety only. Never benefit.
5. No bar that needs two judge voters until two different seats exist (audit).
6. Report recall as well as precision for any detector.
   Also: run the "without" arm twice to get the noise floor; fix the sample size and the pass line before running; score blind to arm; rerun after a model or system-prompt change. Inject setbacks only in replay or a copy, never in the live mind.
7. Check every threshold against the live embedder (boredom and felt-recall both failed this; V).
8. Track time below zero and recovery for any change that feeds mood back.

---

## 11. Test failed, or idea failed?

| Item | What failed | Recommendation (I) |
|---|---|---|
| A, B felt lines | Nothing; never tested | Keep. Four-arm replay |
| C somatic note | Dose too low to measure | Keep. Offline high-dose replay |
| D satisfaction gap | The measure (global count difference) | Keep the idea; redefine per object with expectation |
| E naming store | Gate too slow; premise contested | Keep detector; persistence read before any store |
| G recall by mood | The embedding and a label-based read | Keep "feeling attached to memory"; question "follow the mood" |
| Arousal carried | No outcome defined | Define the narrowing outcome, then decide the flip |
| Constructed emotion | Compressed space; inconclusive | Depends on appraisal; do not judge yet |
| Affiliation Part B | Never built; gate impossible; design objected to (vanish test) | Needs a general bond design first; then under core_affect's need set |
| Boredom felt note | Worked for one step in a setting live does not produce; live escape and redirect lines showed no lift (F-3878) | Unsettled. Replay on non-mid-thread prompts before retiring |
| Modulation field | Never tested | No claim either way. No work unless a question needs it |

## 12. What can be known soon, and what takes time

- **Soon, read-only:** single-need sensitivity and decay from the shadow log; same-sign run lengths; persistence after named episodes; which events should have moved a need and did not.
- **Needs a Du-down window:** all replay arms (items B, C, boredom, recall repair, appraisal contrast pairs, setback probe).
- **Needs a founder call, after research:** the need set, setpoint method, whether the dominant need may reach him, how absence is treated.
- **Takes a long time or may stay open:** whether the felt number is "right". There is no outside truth. The workable substitute is: moves the right way on clear events, recovers, and changes choices in ways that help him (I).

## 13. Where the evidence is thin

- No study seen of a long-running agent whose affect changed behaviour for the better over days (U; search was narrow).
- Appraisal in LLM agents: mostly dialogue and role play; results not read.
- Affect labeling in models or agents: nothing found.
- Arousal from text, agent intrinsic motivation, persistence of model emotion states: not searched (budget).
- Setpoints for non-body needs: no empirical basis found.
- Size of any affect-to-behaviour effect in Du: none measured for a setting that runs live.

## Checked (second pass, 2026-12-20)

**Sources opened, and they say what is cited** (abstract or the first part of the page): Keramati and Gutkin (PMC4270100), Dulberg, De Freitas, Sofroniew, 2604.00005, 2601.01828, the AI Village post, Nook (PMC9383041), Faul and LaBar, Kidd and Hayden, Barrett (categories not natural kinds in that theory), PMC11669060, 2401.08999, 2507.04998, 2502.05489, 2607.07824, the MDPI paper, 2004.12835, Maier and Seligman (new).

**Changed:** toned down 2607.07824, 2502.05489, the MDPI paper and the embedding claim (2005.11882 is a general survey and its abstract does not support it, so it was removed); corrected the mood-recall counts and the "name test" wording; added the vanish-test objection, control/helplessness, F-3878, the mid-thread caveat, the shadow `valence` trap and test hygiene.

**Our figures re-counted read-only:** mood-vector median cosines 0.997 / 0.997 / 0.944; 30-day median 1 - 2 x drive -0.36; warmth above setpoint 0.24% of rows; last 500 affect rows median -0.48, 90% negative; somatic shadow 29 rows, 13 delivered (the "7 lines" is to 12-12); would-store 4 rows; detector 31 rows, one of them detector 2.

**Still unchecked:** all [R] items not listed above (Vansteenkiste PDF would not decode); [S] items Gratch review, induced-anxiety paper, Nook replication; the Sofroniew full paper (too large), so persistence of emotion states is still open; the three topics never searched; detector recall (one reader); effects that need model calls or time.
